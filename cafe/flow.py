"""Running Vivado jobs (or a mock of them) and reading their results."""
import hashlib
import os
import random
import shutil
import signal
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TCL_DIR = Path(__file__).resolve().parent / "tcl"


# ----------------------------------------------------------------------------- Tcl
def _braces_ok(s):
    """True if s can be written as {s}: braces nest properly and it does not
    end in an odd number of backslashes."""
    depth = 0
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0:
                return False
        i += 1
    tail = len(s) - len(s.rstrip("\\"))
    return depth == 0 and tail % 2 == 0 and "\\" not in s


def tcl(v):
    """Python value -> one Tcl list element (lists and dicts become braced lists).
    Strings that cannot be braced safely (e.g. '}{', 'a}b{c', a trailing
    backslash) are backslash-escaped, which is always a valid list element."""
    if isinstance(v, dict):
        return "{" + " ".join(f"{tcl(k)} {tcl(x)}" for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)):
        return "{" + " ".join(tcl(x) for x in v) + "}"
    if isinstance(v, bool):
        return "1" if v else "0"
    s = str(v)
    if s and all(c.isalnum() or c in "._-/:+=*@,%" for c in s):
        return s
    if _braces_ok(s):
        return "{" + s + "}"
    out = []
    for c in s:
        if c == "\n":
            out.append("\\n")
        elif c == "\t":
            out.append("\\t")
        elif c in "{}[]$\"\\; " or c.isspace():
            out.append("\\" + c)
        else:
            out.append(c)
    return "".join(out) or "{}"


def write_job(d, job, name="job.tcl"):
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text("set JOB " + tcl(job) + "\n")
    return d / name


def job_text(job):
    return "set JOB " + tcl(job) + "\n"


# ----------------------------------------------------------------------------- netlists
def netlist_digest(path):
    """Hash of a `write_verilog -mode funcsim` netlist that ignores what does not
    describe the function: comment lines (date, host, command), blank lines,
    white space and (* ... *) attributes. Two netlists with the same digest
    describe the same cells, connections and INIT values, i.e. the same
    function. Returns (digest, statement lines hashed) or (None, None) if the
    file is missing."""
    p = Path(path)
    if not p.is_file():
        return None, None
    h = hashlib.sha256()
    n = 0
    in_attr = False
    with open(p, errors="replace") as fh:
        for line in fh:
            t = line.strip()
            if not t or t.startswith("//"):
                continue
            # drop (* ... *) attributes, also when they span lines
            out = []
            i = 0
            while i < len(t):
                if in_attr:
                    j = t.find("*)", i)
                    if j < 0:
                        i = len(t)
                        break
                    in_attr = False
                    i = j + 2
                    continue
                j = t.find("(*", i)
                if j < 0:
                    out.append(t[i:])
                    break
                out.append(t[i:j])
                in_attr = True
                i = j + 2
            t = " ".join("".join(out).split())
            if not t:
                continue
            n += 1
            h.update(t.encode() + b"\n")
    return h.hexdigest()[:16], n


def read_kv(path):
    out = {}
    if Path(path).exists():
        for line in Path(path).read_text(errors="replace").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


def content_key(job, files=(), extra=()):
    """sha256 over a job description, the CONTENT of the given files and extra
    strings - the reuse key of a cached step (name/path checks alone let a
    changed RTL file or a different part reuse a stale synthesis, review B1)."""
    h = hashlib.sha256(tcl(job).encode())
    for f in files:
        p = Path(f)
        h.update(str(p).encode())
        if p.is_file():
            with open(p, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
        else:
            h.update(b"<missing>")
    for e in extra:
        h.update(str(e).encode())
    return h.hexdigest()


def vivado_identity(exe):
    """Resolved path and mtime of the Vivado executable (a version change moves both)."""
    w = shutil.which(exe) or exe
    try:
        p = Path(w).resolve()
        return f"{p}:{int(p.stat().st_mtime)}"
    except OSError:
        return str(w)


# ----------------------------------------------------------------------------- Vivado
class Vivado:
    def __init__(self, exe="vivado", timeout=None):
        self.exe = exe
        self.timeout = timeout

    def available(self):
        return shutil.which(self.exe) is not None or Path(self.exe).exists()

    def run(self, script, jobfile, log):
        d = Path(jobfile).parent
        for f in ("DONE", "FAILED"):
            (d / f).unlink(missing_ok=True)
        cmd = [self.exe, "-mode", "batch", "-nojournal", "-log", str(Path(log).name),
               "-source", str(TCL_DIR / script), "-tclargs", str(Path(jobfile).resolve())]
        t0 = time.time()
        with open(d / "stdout.txt", "w") as out:
            # own process group: the `vivado` launcher is a shell script, a plain
            # kill on timeout or Ctrl-C would leave the real Vivado running (Q4)
            p = subprocess.Popen(cmd, cwd=d, stdout=out, stderr=subprocess.STDOUT,
                                 start_new_session=(os.name == "posix"))
            try:
                p.wait(timeout=self.timeout)
            except subprocess.TimeoutExpired:
                kill_tree(p)
                (d / "FAILED").write_text(f"timeout after {self.timeout} s\n")
            except BaseException:
                kill_tree(p)
                raise
        return (d / "DONE").exists(), time.time() - t0


def kill_tree(p):
    """Terminate a job and everything it started."""
    try:
        if os.name == "posix":
            os.killpg(p.pid, signal.SIGTERM)
        else:
            p.terminate()
        p.wait(timeout=20)
    except Exception:
        try:
            if os.name == "posix":
                os.killpg(p.pid, signal.SIGKILL)
            else:
                p.kill()
        except Exception:
            pass


# ----------------------------------------------------------------------------- mock
class Mock:
    """Stands in for Vivado in offline tests. Compressed size follows the
    measured model (floor + per-(column, CR) cost, 3 % noise); a free placement
    spreads over a random 40-90 % of the device; timing degrades with fill."""

    def __init__(self, dev, demand, seed=1, full_bytes=3_825_788, clock_slack=1.0):
        self.dev, self.demand = dev, demand
        self.seed = seed
        self.full = full_bytes
        self.slack = clock_slack
        self.pairs = len({(s.tile_col, s.cr) for s in dev.slices + dev.hard})

    def _draw(self, cand, jobdir):
        # one generator per (seed, job): results do not depend on thread scheduling (B13)
        r = random.Random(f"{self.seed}:{jobdir.name}")
        if cand is None:
            colcr = int(self.pairs * r.uniform(0.4, 0.9))
            fill = 0.3
        else:
            colcr = cand.colcr + int(cand.io_penalty) + r.randint(0, 6)
            fill = cand.fill
        return r, colcr, fill

    def place(self, cand, jobdir):
        """The screening stage (cafe --route-top): placed footprint only."""
        jobdir = Path(jobdir)
        jobdir.mkdir(parents=True, exist_ok=True)
        _, colcr, _ = self._draw(cand, jobdir)
        (jobdir / "result.txt").write_text(f"part={self.dev.part}\nvivado_version=mock\nplace_colcr={colcr - 10}\n"
                                           "t_opt=1.0\nt_place=2.0\n")
        (jobdir / "placed.dcp").write_text("mock")
        (jobdir / "PLACED").write_text("")
        return True, 0.01

    def implement(self, cand, jobdir):
        jobdir = Path(jobdir)
        jobdir.mkdir(parents=True, exist_ok=True)
        r, colcr, fill = self._draw(cand, jobdir)
        b = (self.full * 0.91) / self.pairs
        size = int((self.full * 0.09 + b * colcr) * r.gauss(1.0, 0.03))
        wns = self.slack - 3.0 * max(0.0, fill - 0.6) + r.gauss(0, 0.08)
        res = {"part": self.dev.part, "vivado_version": "mock", "route_errors": 0, "unrouted": 0,
               "wns": f"{wns:.3f}", "whs": "0.05", "ths": "0.000", "route_ok": 1, "tns": f"{min(0, wns) * 10:.3f}",
               "failing_endpoints": 0 if wns >= 0 else 10, "power_w": f"{0.1 + 0.0004 * colcr:.3f}",
               "place_colcr": colcr - 10, "route_colcr": colcr, "all_colcr": colcr,
               "bytes_compressed": max(size, 1000)}
        (jobdir / "result.txt").write_text("".join(f"{k}={v}\n" for k, v in res.items()))
        (jobdir / "cafe.bin").write_bytes(b"\0" * 16)
        (jobdir / "DONE").write_text("")
        return True, 0.01


def parallel(fn, items, jobs):
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        return list(ex.map(fn, items))
