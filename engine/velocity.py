"""Velocity (Trial, 2026-12-17; the owner: "put an option also for this velocity ... like a tick ... we can test it, me and
you"): a free save service with no account, https://vty.dev by InertiaUX (open source, MIT; not GarlicSaves, not Sony).
Its API hands each job to a "worker" (a PS5 that Velocity enrolled) and gives the result back. This module is our own
client of that public API, written from the calls of its open-source Desktop app (github.com/InertiaUX/velocity-desktop,
src-tauri/src/core/pairing_api.rs and save_jobs.rs, read 2026-12-17); none of its code is copied here.

The three jobs the editor needs, with the same calls and results as GarlicSaves' (engine/garlic.py), so app.py can use
either one:
  derive(client_hex, server_hex)   the PS5 transfer key (operation pairing-keys): 40 bytes, key 16, key 16, nonce 4, nonce 4
  decrypt_many(images, out_dir)    unlock (operation decrypt), one job per save image, a few at once: its save-tree.zip,
                                   unpacked to out_dir/<image name>. The files Velocity needs to lock that save again
                                   (SIDECARS: the original image, its geometry chives.json, ...) go to <folder>/.velocity,
                                   never beside the save's own files: app.py copies a save folder without it (NO_SIDE).
  encrypt(workspace_zip, account, out_path, sidecars=<folder>/.velocity)
                                   lock (operation encrypt): the edited files with the sidecars, as a stored zip (no
                                   compression, the files at its root, as Velocity's Desktop packs one) -> one save image.
                                   A save unlocked by GarlicSaves has no sidecars: then nothing is sent (RELOCK).
A job: POST /v1/jobs (JSON) -> job_id and read_token; POST /v1/artifacts (the file's bytes; Bearer read_token,
X-Velocity-Job, X-Velocity-Name); GET /v1/jobs/<id>/result about once a second until completed | failed | cancelled;
GET /v1/jobs/<id>/outputs/<name>; POST /v1/jobs/<id>/cancel when nobody waits for it any more.
Every failure is a VelocityError, a garlic.GarlicError, so app.py's handling of a failed save job stays as it is.
What is sent: the save image (or the edited files), the account id it is locked for, and for a transfer key the two
values of the PS5's handshake with the PS5's address and host id; nothing else of this PC.
NOT PROVEN: Velocity itself is a few days old and says its console runs are not recorded yet; the owner tests it on his PS5."""
import json
import os
import re
import shutil
import threading
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from garlic import GarlicError

BASE = 'https://api.vty.dev'
AGENT = 'GTA6SaveEditor-AstraXO'
SIDE_DIR = '.velocity'                                     # in an unlocked save folder: what Velocity needs to lock it again
SIDECARS = ('PS5IMAGE', 'PS5KEY', 'PS5PARAM_SIZE', 'chives.json')
NEEDED = ('PS5IMAGE', 'chives.json')                       # without these two Velocity's worker refuses to lock (its encrypt plan)
DERIVE_TIMEOUT = 170                                       # the transfer side waits 180 s for its key
JOB_TIMEOUT = 20 * 60                                      # one save job, its wait for a free worker included
POLL = 1.0                                                 # a save job's result, asked about once a second (as Velocity's app)
POLL_KEY = 0.4                                             # a transfer key: sooner, the PS5 waits
MAX_BYTES = 512 << 20                                      # Velocity's own limit for one file (its Desktop: MAX_BYTES)
MAX_FILES = 256                                            # its limit for the files of one save it locks
TREE_MAX_BYTES = 2 << 30                                   # an unlocked save, unpacked
TREE_MAX_FILES = 4096
AT_ONCE = 3                                                # save images unlocked at the same time
PROBE_EVERY = 3600                                         # saves_open() asks Velocity again after this many seconds
RELOCK = ('This save was unlocked by GarlicSaves, so Velocity cannot lock it again. With Velocity on, download it again '
          '(Velocity unlocks it then), make the changes, and prepare it again. Nothing was sent.')


class VelocityError(GarlicError):
    pass


class VelocityClosed(VelocityError):
    """Velocity did not take a save file: on 2026-12-17 its API attached save files only for its own operators ("submit token
    required" when a file came first, "save file could not be attached" to a job made by an app). Transfer keys (no file)
    it makes for every app. app.py then lets GarlicSaves unlock and lock the saves, as before (saves_closed)."""


def _artifact_name(name):
    n = re.sub(r'[^A-Za-z0-9._-]', '_', os.path.basename(str(name)))[:120].strip('.')
    return n or 'save.bin'


def account_hex(account):
    """The account id as Velocity takes it, or None. app.py has it as GarlicSaves takes it: the 8 bytes of param.sfo's
    ACCOUNT_ID in the file's order (app.sfo_fields '_account'). Velocity reads its 16 hex characters as a number and writes
    that little-endian (its worker's sfo.c decode_account_le), so it gets the same 8 bytes the other way round: the save
    then holds exactly the bytes it had (test_velocity F, and the round trip on a real save)."""
    a = str(account or '').strip().lower()
    if a.startswith('0x'):
        a = a[2:]
    return bytes.fromhex(a)[::-1].hex() if re.fullmatch(r'[0-9a-f]{16}', a) else None


def _safe_member(n):
    n = n.replace('\\', '/')
    parts = [p for p in n.split('/') if p not in ('', '.')]
    if n.startswith('/') or not parts or '..' in parts or any(':' in p for p in parts):
        return None
    return parts


class Velocity:
    def __init__(self, base=BASE, proxy=None):
        self.base = base.rstrip('/')
        self.proxy = proxy or None
        self.key = 'velocity'                    # no account, no key: need_key() never refuses
        self.server_down = False
        self.address = None                      # app.py: a function giving (PS5 address, host id) for a transfer key
        self.key_log = None                      # app.py: keys.log, one line per transfer key
        self.unlock_log = None                   # app.py: unlocks.log, one line per save job
        self.note = None
        self.saves_closed = False                # True after Velocity refused a save file (VelocityClosed): app.py lets GarlicSaves do it
        self.saves_ok = False                    # True after Velocity unlocked a save: app.need_key lets a download go without GarlicSaves
        self._probe = None                       # (when, answer) of the last saves_open()
        handlers = [urllib.request.ProxyHandler({'http': self.proxy, 'https': self.proxy})] if self.proxy else []
        self._open = urllib.request.build_opener(*handlers).open

    # ---- HTTP ----------------------------------------------------------------------------------------------------------
    def _call(self, method, path, body=None, token=None, headers=None, timeout=30, binary=False):
        """(HTTP status, bytes). A network error or a reply that never came: VelocityError."""
        h = {'User-Agent': AGENT, 'Accept': 'application/json'}
        if token:
            h['Authorization'] = 'Bearer ' + token
        data = None
        if body is not None:
            if binary:
                data = body
                h['Content-Type'] = 'application/octet-stream'
            else:
                data = json.dumps(body).encode('utf-8')
                h['Content-Type'] = 'application/json'
        h.update(headers or {})
        req = urllib.request.Request(self.base + path, data=data, headers=h, method=method)
        try:
            with self._open(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            try:
                return e.code, e.read()
            except OSError:
                return e.code, b''
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise VelocityError('Velocity could not be reached (%s). Check the internet connection and try again.'
                                % (getattr(e, 'reason', None) or type(e).__name__))

    @staticmethod
    def _json(raw):
        try:
            v = json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, ValueError):
            return None
        return v if isinstance(v, dict) else None

    @staticmethod
    def _said(v, fallback):
        """Velocity's own words for a refusal or a failed job (its error.message, error.detail), short."""
        e = (v or {}).get('error') if isinstance(v, dict) else None
        e = e if isinstance(e, dict) else (v if isinstance(v, dict) else {})
        msg = ' '.join(str(e.get(k) or '') for k in ('message', 'detail')).strip()
        return (msg or fallback)[:300]

    def reachable(self):
        """True when Velocity's API answers at all (any HTTP status; its /v1/status says 404 in JSON)."""
        try:
            self._call('GET', '/v1/status', timeout=15)
            self.server_down = False
            return True
        except VelocityError:
            return False

    def need_key(self):
        """Velocity has no accounts: nothing to refuse."""
        return None

    def saves_open(self):
        """Whether Velocity takes save files from apps now (2.1.1 safety, the owner's test on 2026-12-17: four saves went out
        and were refused). Asked with a 5-byte file and no job, so nothing of a save leaves this PC: False when Velocity says a
        submit token is required (as on 2026-12-17) or cannot be reached; then app.py lets GarlicSaves unlock and lock, and no
        save is sent to Velocity. The answer counts for PROBE_EVERY s."""
        now = time.monotonic()
        if self._probe is not None and now - self._probe[0] < PROBE_EVERY:
            return self._probe[1]
        try:
            code, raw = self._call('POST', '/v1/artifacts', b'probe', binary=True, headers={'X-Velocity-Name': 'probe.bin'}, timeout=15)
            said = self._said(self._json(raw), '')
            ok = not (code in (401, 403) or re.search(r'submit token|token required|not allowed', said, re.I))
        except VelocityError:
            ok = False
        self._probe = (now, ok)
        if not ok:
            self.saves_closed = True
        return ok

    # ---- one job -------------------------------------------------------------------------------------------------------
    def _submit(self, body):
        """POST /v1/jobs -> (job id, read token). Tried twice (a refusal of the moment, a network blip)."""
        why = 'Velocity did not take the job.'
        for attempt in range(2):
            if attempt:
                time.sleep(1.5)
            try:
                code, raw = self._call('POST', '/v1/jobs', body, timeout=30)
            except VelocityError as e:
                why = str(e)
                continue
            v = self._json(raw)
            if 200 <= code < 300 and v and v.get('job_id') and v.get('read_token'):
                return str(v['job_id']), str(v['read_token'])
            why = 'Velocity did not take the job (%s): %s' % (code, self._said(v, 'no reason given'))
            if code == 429:
                why = 'Velocity is busy (too many requests just now). Wait a few minutes, then try again.'
            if code not in (429, 500, 502, 503, 504):
                break
        raise VelocityError(why)

    def _cancel(self, jid, token):
        try:
            self._call('POST', '/v1/jobs/%s/cancel' % jid, {}, token=token, timeout=10)
        except VelocityError:
            pass

    def _upload(self, jid, token, name, data):
        code, raw = self._call('POST', '/v1/artifacts', data, token=token, binary=True, timeout=max(60, 60 + len(data) // (100 << 10)),
                               headers={'X-Velocity-Job': jid, 'X-Velocity-Name': _artifact_name(name)})
        if not 200 <= code < 300:
            self._cancel(jid, token)
            said = self._said(self._json(raw), 'no reason given')
            if code in (400, 401, 403) and re.search(r'attach|submit token|token required|not allowed', said, re.I):
                self.saves_closed, self.saves_ok = True, False
                self._probe = (time.monotonic(), False)
                raise VelocityClosed('Velocity does not take save files from apps (%s: %s)' % (code, said))
            raise VelocityError('Velocity did not take the file (%s): %s' % (code, said))

    def _result(self, jid, token, end, step=POLL, abort=None, on_phase=None):
        """The job's result object once it is completed; VelocityError when it failed, was cancelled, or `end` came
        (then it is cancelled: nobody waits for it any more). Requests that go wrong on the way are asked again."""
        misses, phase = 0, None
        while True:
            if abort is not None and abort():
                self._cancel(jid, token)
                raise VelocityError('nobody waits for this Velocity job any more')
            if time.monotonic() >= end:
                self._cancel(jid, token)
                raise VelocityError('Velocity did not finish the job in time (no free worker, or it is slow). Try again later.')
            try:
                code, raw = self._call('GET', '/v1/jobs/%s/result' % jid, token=token, timeout=20)
            except VelocityError:
                code, raw = 0, b''
            v = self._json(raw) if 200 <= code < 300 else None
            if v is None:
                misses += 1
                if misses >= 30:                                         # about half a minute of no good answer
                    self._cancel(jid, token)
                    raise VelocityError('Velocity stopped answering about the job (%s).' % (code or 'no reply'))
            else:
                misses = 0
                state = str(v.get('state') or '')
                res = v.get('result') if isinstance(v.get('result'), dict) else v
                if state == 'completed':
                    return res
                if state in ('failed', 'cancelled'):
                    raise VelocityError('Velocity could not do it: %s' % self._said(res, 'the worker gave no reason'))
                now = {'queued': 'queued', 'holding': 'queued', 'claimed': 'work', 'running': 'work',
                       'validating': 'work'}.get(state, state)
                if now != phase and on_phase:
                    on_phase(now)
                phase = now
            time.sleep(step)

    def _output(self, jid, token, res, name):
        ids = [o.get('id') for o in (res.get('outputs') or []) if isinstance(o, dict)]
        if ids and name not in ids:
            raise VelocityError('Velocity sent back no %s (it sent: %s)' % (name, ', '.join(map(str, ids))[:120] or 'nothing'))
        last = None
        for attempt in range(3):
            if attempt:
                time.sleep(1)
            try:
                code, raw = self._call('GET', '/v1/jobs/%s/outputs/%s' % (jid, name), token=token, timeout=300)
            except VelocityError as e:
                last = str(e)
                continue
            if 200 <= code < 300 and raw:
                return raw
            last = 'HTTP %s' % code
        raise VelocityError('Velocity\'s %s did not download (%s)' % (name, last))

    def _job(self, op, name, data, options=None, on_status=None, timeout=JOB_TIMEOUT):
        """One save job: made, its file sent, waited for -> (job id, read token, result)."""
        if len(data) > MAX_BYTES:
            raise VelocityError('the file is bigger than Velocity takes (%d MB)' % (MAX_BYTES >> 20))
        body = {'platform': 'ps5', 'operation': op, 'inputs': [{'id': 'save', 'artifact_id': 'pending'}]}
        if options:
            body['options'] = options
        say = on_status or (lambda m: None)
        say('sending to Velocity')
        jid, token = self._submit(body)
        self._upload(jid, token, name, data)
        words = {'queued': 'waiting for a free Velocity worker', 'work': 'a Velocity worker is on it'}
        res = self._result(jid, token, time.monotonic() + timeout, on_phase=lambda p: say(words.get(p, 'Velocity: ' + p)))
        say('getting the result from Velocity')
        return jid, token, res

    def _line(self, text):
        if self.unlock_log:
            try:
                self.unlock_log('velocity: ' + text)
            except Exception:
                pass

    # ---- the PS5 transfer key ------------------------------------------------------------------------------------------
    def derive(self, client_hex, server_hex, timeout=None, abort=None):
        """The PS5 transfer key for one connection (as garlic.Garlic.derive): 40 bytes, or a VelocityError within
        `timeout` s. abort(): True when the transfer side hung up; then the job is cancelled at once."""
        if not (re.fullmatch(r'[0-9a-fA-F]{32}', client_hex or '') and re.fullmatch(r'[0-9a-fA-F]{32}', server_hex or '')):
            raise VelocityError('a handshake value is not 16 bytes')
        t0 = time.monotonic()
        end = t0 + (DERIVE_TIMEOUT if timeout is None else timeout)
        body = {'platform': 'ps5', 'operation': 'pairing-keys', 'client_value': client_hex.lower(), 'server_value': server_hex.lower()}
        try:
            addr, host = (self.address() if callable(self.address) else None) or (None, None)
        except Exception:
            addr, host = None, None
        if addr:
            body['address'] = str(addr)
        if host:
            body['host_id'] = str(host)
        how = 'failed'
        try:
            jid, token = self._submit(body)
            res = self._result(jid, token, end, step=POLL_KEY, abort=abort)
            keys = str(res.get('keys') or '')
            try:
                key = bytes.fromhex(keys)
            except ValueError:
                key = b''
            if len(key) != 40:
                raise VelocityError('Velocity\'s transfer key is not 40 bytes')
            how = 'ok'
            return key
        except VelocityError as e:
            how = 'failed: %s' % str(e)[:160]
            raise
        finally:
            if self.key_log:
                try:
                    self.key_log('velocity: key %s in %.1fs' % (how, time.monotonic() - t0))
                except Exception:
                    pass

    # ---- unlock ----------------------------------------------------------------------------------------------------------
    def _unpack(self, raw, folder):
        """The save-tree zip into `folder`: the save's files there, the sidecars in folder/.velocity. VelocityError for an
        archive that is not a zip, too big, or with a path that would leave the folder."""
        tmp = folder.parent / (folder.name + '.vpart')
        shutil.rmtree(tmp, ignore_errors=True)
        zpath = folder.parent / (folder.name + '.vzip')
        try:
            if raw[:4] != b'PK\x03\x04':
                raise VelocityError('Velocity sent back no unlocked files')
            zpath.write_bytes(raw)
            with zipfile.ZipFile(zpath) as zf:
                infos = [i for i in zf.infolist() if not i.is_dir()]
                if not infos or len(infos) > TREE_MAX_FILES or sum(i.file_size for i in infos) > TREE_MAX_BYTES:
                    raise VelocityError('Velocity sent back an unlocked save that is empty or too big')
                for i in infos:
                    parts = _safe_member(i.filename)
                    if not parts:
                        raise VelocityError('Velocity sent back an unsafe archive')
                    dst = tmp.joinpath(*parts)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(i) as src, open(dst, 'wb') as out:
                        shutil.copyfileobj(src, out)
            root = tmp
            if not (root / 'sce_sys').is_dir():                         # one folder around the save: its own folder is the save
                subs = [p for p in root.iterdir() if p.is_dir()]
                if len(subs) == 1 and (subs[0] / 'sce_sys').is_dir():
                    root = subs[0]
            if not (root / 'sce_sys' / 'param.sfo').is_file():
                raise VelocityError('Velocity sent back no unlocked save (no sce_sys/param.sfo)')
            side = root / SIDE_DIR
            for n in SIDECARS:
                if (root / n).is_file():
                    side.mkdir(exist_ok=True)
                    os.replace(root / n, side / n)
            shutil.rmtree(folder, ignore_errors=True)
            os.replace(root, folder)
        except (zipfile.BadZipFile, OSError, RuntimeError) as e:
            raise VelocityError('Velocity\'s unlocked files could not be unpacked (%s)' % type(e).__name__)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            try:
                zpath.unlink()
            except OSError:
                pass

    def _decrypt_one(self, path, out_dir, on_status):
        name = os.path.basename(str(path))
        t0 = time.monotonic()
        with open(path, 'rb') as f:
            data = f.read()
        try:
            jid, token, res = self._job('decrypt', name, data, on_status=on_status)
            raw = self._output(jid, token, res, 'save-tree')
            folder = Path(out_dir) / name
            self._unpack(raw, folder)
            self.saves_ok, self.saves_closed = True, False
            self._line('unlock ok, %.1f MB, %.0fs' % (len(data) / 1e6, time.monotonic() - t0))
            return str(folder)
        except VelocityError as e:
            self._line('unlock failed after %.0fs: %s' % (time.monotonic() - t0, str(e)[:160]))
            raise

    def decrypt_many(self, image_paths, out_dir, on_status=None, on_log=None):
        """Unlock save images (as garlic.Garlic.decrypt_many): {file name: unlocked folder} for those that came back.
        One Velocity job per image, AT_ONCE at a time. With one image its failure is raised; with several, the ones that
        failed are left out (app.py tries those again on their own), and when none came back the first failure is raised."""
        os.makedirs(out_dir, exist_ok=True)
        paths = [str(p) for p in image_paths]
        say = on_status or (lambda m: None)
        lock = threading.Lock()

        def one(p):
            n = os.path.basename(p)
            def status(m):
                with lock:
                    say('%s: %s' % (n, m) if len(paths) > 1 else m)
            return n, self._decrypt_one(p, out_dir, status)

        if len(paths) == 1:
            n, folder = one(paths[0])
            return {n: folder}
        out, errors = {}, []
        with ThreadPoolExecutor(max_workers=min(AT_ONCE, len(paths))) as pool:
            for fut in [pool.submit(one, p) for p in paths]:
                try:
                    n, folder = fut.result()
                    out[n] = folder
                except VelocityError as e:
                    errors.append(e)
                    say('one save did not come back: %s' % str(e)[:160])
        if not out and errors:
            closed = [e for e in errors if isinstance(e, VelocityClosed)]
            raise (closed or errors)[0]
        return out

    # ---- lock ------------------------------------------------------------------------------------------------------------
    def _pack(self, workspace_zip, sidecars, dest):
        """The stored zip Velocity locks: the workspace's files without its top folder (and never a .velocity folder),
        and the sidecars at its root."""
        names = set()
        with zipfile.ZipFile(workspace_zip) as src, zipfile.ZipFile(dest, 'w', zipfile.ZIP_STORED) as out:
            infos = [i for i in src.infolist() if not i.is_dir()]
            tops = {(_safe_member(i.filename) or [''])[0] for i in infos}
            strip = len(tops) == 1 and all(len(_safe_member(i.filename) or []) > 1 for i in infos)
            for i in infos:
                parts = _safe_member(i.filename)
                if not parts:
                    raise VelocityError('the prepared save has an unsafe path')
                if strip:
                    parts = parts[1:]
                if parts[0] == SIDE_DIR or (len(parts) == 1 and parts[0] in SIDECARS):
                    continue
                n = '/'.join(parts)
                out.writestr(zipfile.ZipInfo(n, date_time=(2026, 1, 1, 0, 0, 0)), src.read(i))
                names.add(n)
            for n in SIDECARS:
                p = os.path.join(str(sidecars), n)
                if os.path.isfile(p):
                    with open(p, 'rb') as f:
                        out.writestr(zipfile.ZipInfo(n, date_time=(2026, 1, 1, 0, 0, 0)), f.read())
                    names.add(n)
        if len(names) > MAX_FILES:
            raise VelocityError('the save has more files than Velocity locks (%d)' % MAX_FILES)
        return names

    def encrypt(self, workspace_zip, account_id_hex, out_path, on_status=None, sidecars=None):
        """Lock the edited save for one account into the save image out_path (as garlic.Garlic.encrypt). sidecars: the
        .velocity folder that came with the save when Velocity unlocked it; without PS5IMAGE and chives.json there,
        nothing is sent (RELOCK)."""
        acc = account_hex(account_id_hex)
        if not acc:
            raise VelocityError('the account id is not 16 hex characters')
        if not sidecars or not all(os.path.isfile(os.path.join(str(sidecars), n)) for n in NEEDED):
            raise VelocityError(RELOCK)
        t0 = time.monotonic()
        pack = str(out_path) + '.vstore.zip'
        try:
            self._pack(workspace_zip, sidecars, pack)
            with open(pack, 'rb') as f:
                data = f.read()
            jid, token, res = self._job('encrypt', 'save.zip', data, options={'account_id': acc}, on_status=on_status)
            image = self._output(jid, token, res, 'save-image')
            if len(image) < 0x1000 or image[:2] == b'PK':
                raise VelocityError('Velocity\'s locked save is not a save image')
            with open(out_path, 'wb') as f:
                f.write(image)
            self._line('lock ok, %.1f MB, %.0fs' % (len(image) / 1e6, time.monotonic() - t0))
            return out_path
        except VelocityError as e:
            self._line('lock failed after %.0fs: %s' % (time.monotonic() - t0, str(e)[:160]))
            raise
        except (zipfile.BadZipFile, OSError) as e:
            raise VelocityError('the prepared save could not be packed for Velocity (%s)' % type(e).__name__)
        finally:
            try:
                os.remove(pack)
            except OSError:
                pass
