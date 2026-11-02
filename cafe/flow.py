"""Running Vivado jobs (or a mock of them) and reading their results."""
import os
import random
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TCL_DIR = Path(__file__).resolve().parent / "tcl"


# ----------------------------------------------------------------------------- Tcl
def tcl(v):
    """Python value -> Tcl word (lists and dicts become braced lists)."""
    if isinstance(v, dict):
        return "{" + " ".join(f"{tcl(k)} {tcl(x)}" for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)):
        return "{" + " ".join(tcl(x) for x in v) + "}"
    if isinstance(v, bool):
        return "1" if v else "0"
    s = str(v)
    if s and all(c.isalnum() or c in "._-/:+=*" for c in s):
        return s
    if s.count("{") != s.count("}") or "\\" in s:
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("[", "\\[").replace("$", "\\$") + '"'
    return "{" + s + "}"


def write_job(d, job):
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    (d / "job.tcl").write_text("set JOB " + tcl(job) + "\n")
    return d / "job.tcl"


def read_kv(path):
    out = {}
    if Path(path).exists():
        for line in Path(path).read_text(errors="replace").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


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
        try:
            with open(d / "stdout.txt", "w") as out:
                subprocess.run(cmd, cwd=d, stdout=out, stderr=subprocess.STDOUT, timeout=self.timeout, check=False)
        except subprocess.TimeoutExpired:
            (d / "FAILED").write_text(f"timeout after {self.timeout} s\n")
        return (d / "DONE").exists(), time.time() - t0


# ----------------------------------------------------------------------------- mock
class Mock:
    """Stands in for Vivado in offline tests. Compressed size follows the
    measured model (floor + per-(column, CR) cost, 3 % noise); a free placement
    spreads over a random 40-90 % of the device; timing degrades with fill."""

    def __init__(self, dev, demand, seed=1, full_bytes=3_825_788, clock_slack=1.0):
        self.dev, self.demand = dev, demand
        self.rng = random.Random(seed)
        self.full = full_bytes
        self.slack = clock_slack
        self.pairs = len({(s.tile_col, s.cr) for s in dev.slices + dev.hard})

    def implement(self, cand, jobdir):
        jobdir = Path(jobdir)
        jobdir.mkdir(parents=True, exist_ok=True)
        r = self.rng
        if cand is None:
            colcr = int(self.pairs * r.uniform(0.4, 0.9))
            fill = 0.3
        else:
            colcr = cand.colcr + int(cand.io_penalty) + r.randint(0, 6)
            fill = cand.fill
        b = (self.full * 0.91) / self.pairs
        size = int((self.full * 0.09 + b * colcr) * r.gauss(1.0, 0.03))
        wns = self.slack - 3.0 * max(0.0, fill - 0.6) + r.gauss(0, 0.08)
        res = {"part": self.dev.part, "vivado_version": "mock", "route_errors": 0, "unrouted": 0,
               "wns": f"{wns:.3f}", "whs": "0.05", "tns": f"{min(0, wns) * 10:.3f}",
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
