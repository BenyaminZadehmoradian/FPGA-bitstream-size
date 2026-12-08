#!/usr/bin/env python3
"""Runner for the bitstream-size / configuration-time studies.

Every study lives in experiments/SNN_<name>/ and is completely independent:
  * every point of a study is ONE fresh Vivado process in its own directory
    work/SNN/<point>/  (no shared checkpoints, no shared in-memory state);
  * a study writes only to its own experiments/SNN_<name>/results/;
  * a study report reads only its own results.csv.

Commands
  python3 experiments/run.py preflight            # Vivado version + installed parts
  python3 experiments/run.py list                 # show studies and their points
  python3 experiments/run.py run S01 [S02 ...]    # run studies (or: run all)
        [-j N] [--force] [--dry-run] [--keep-dcp] [--timeout SEC] [--only ID,PATTERN]
  python3 experiments/run.py report S01|all       # rebuild results.csv + report.md
  python3 experiments/run.py summary              # cross-study SUMMARY.md
  python3 experiments/run.py describe             # regenerate study README.md files
  python3 experiments/run.py ml                   # ML analysis of all results (experiments/ml)
  python3 experiments/run.py compressors          # S27: literature compressors on the bitstreams (offline)
  python3 experiments/run.py hw --part xc7a35tcpg236-1 [--repeats 5]   # optional S09
"""
import argparse, concurrent.futures as cf, glob, importlib.util, json, os, random, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "common"))
import lib  # noqa: E402

COMMON = os.path.join(HERE, "common")


# --------------------------------------------------------------------------- studies
def study_dirs():
    return sorted(d for d in glob.glob(os.path.join(HERE, "S[0-9][0-9]_*")) if os.path.isdir(d))


def load_study(sid):
    for d in study_dirs():
        if os.path.basename(d).split("_")[0].upper() == sid.upper():
            spec = importlib.util.spec_from_file_location("study_" + sid, os.path.join(d, "study.py"))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mod.DIR = d
            return mod
    raise SystemExit("unknown study " + sid)


class Ctx:
    """What a study may use to build its points."""
    def __init__(self):
        self.parts = lib.load_parts()
        self.rtl = lib.RTL

    def part(self, device, package=None, exclude=()):
        return lib.resolve_part(device, self.parts, package, exclude)

    def packages(self, device):
        return lib.packages_of(device, self.parts)

    def info(self, part):
        return lib.part_info(part, self.parts)


# --------------------------------------------------------------------------- memory files
def write_mem(path, mode, words, seed):
    rnd = random.Random(seed)
    with open(path, "w") as f:
        for k in range(words):
            if mode == "zero":
                v = 0
            elif mode == "const":
                v = 0xA5A5A5A5
            elif mode == "counter":
                v = k & 0xFFFFFFFF
            elif mode == "random":
                v = rnd.getrandbits(32)
            elif mode == "sparse":          # 1 random word in 16, rest zero
                v = rnd.getrandbits(32) if k % 16 == 0 else 0
            else:
                raise ValueError(mode)
            f.write("%08x\n" % v)


# --------------------------------------------------------------------------- one point
def _running_elsewhere(rundir):
    """True if another runner process is currently building this point."""
    lock = os.path.join(rundir, "RUNNING")
    try:
        pid = int(open(lock).read().split()[0])
    except (OSError, ValueError, IndexError):
        return False
    if pid == os.getpid():
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def prepare(study, pt, force):
    rundir = os.path.join(lib.WORK, study.META["id"], pt["id"])
    if _running_elsewhere(rundir):
        return rundir, None          # another runner owns this point right now
    if os.path.isfile(os.path.join(rundir, "DONE")) and not force:
        # a finished point is reused only if its definition is unchanged (review B12)
        try:
            with open(os.path.join(rundir, "point.json")) as f:
                same = json.load(f) == json.loads(json.dumps(pt))
        except (OSError, ValueError):
            same = False
        if same:
            return rundir, False
        print("[rerun] %s/%s: definition changed since the last run" % (study.META["id"], pt["id"]), flush=True)
    if os.path.isdir(rundir):
        shutil.rmtree(rundir)
    os.makedirs(rundir)
    cfg = dict(pt["cfg"])
    mems = []
    if pt.get("mem"):
        m = pt["mem"]
        p = os.path.join(rundir, "bram_init.mem")
        write_mem(p, m["mode"], m["words"], m.get("seed", 1))
        mems.append(p)
    cfg["mems"] = mems
    with open(os.path.join(rundir, "RUNNING"), "w") as f:
        f.write("%d\n" % os.getpid())
    lib.write_point_tcl(os.path.join(rundir, "point.tcl"), cfg)
    with open(os.path.join(rundir, "point.json"), "w") as f:
        json.dump(pt, f, indent=1)
    return rundir, True


def collect(study, pt, rundir):
    """Turn the files of one run directory into result rows (one per output)."""
    flow = study.META.get("flow", "build")
    facts = lib.parse_facts(rundir)
    util = lib.parse_util(os.path.join(rundir, "util.rpt"))
    base = {"study": study.META["id"], "point": pt["id"], "part": pt["cfg"].get("part", ""),
            "device": facts.get("part_DEVICE") or pt.get("device", ""),
            "vivado_version": facts.get("vivado_version", ""),
            "run_seconds": lib.parse_stages(rundir)}
    for k, v in pt.get("labels", {}).items():
        base[k] = v
    for k in ("lut", "ff", "bram", "dsp"):
        for s in ("_used", "_avail", "_pct"):
            base[k + s] = util.get(k + s, "")
    for k in ("lut_cells", "ff_cells", "bram_cells", "dsp_cells", "part_LUT_ELEMENTS",
              "part_FLIPFLOPS", "part_BLOCK_RAMS", "part_DSP", "part_SLICES", "part_SPEED",
              "part_TEMPERATURE_GRADE_LETTER", "pblock_range", "clock_region"):
        if k in facts:
            base[k] = facts[k]
    for k, v in facts.items():          # metrics (m_*), pblock (pb_*), post-synthesis (s_*)
        if k.startswith(("m_", "pb_", "s_")):
            base[k] = v
    f2 = os.path.join(rundir, "facts2.txt")
    if os.path.isfile(f2):                  # pair mode: facts of the second revision
        for line in open(f2, errors="replace"):
            if "=" in line:
                k, v = line.rstrip("\n").split("=", 1)
                base["p2_" + k] = v
    a, b = os.path.join(rundir, "v_u.bin"), os.path.join(rundir, "v_p2u.bin")
    if os.path.isfile(a) and os.path.isfile(b) and lib.frame_words(base["part"]):
        try:
            for k, v in lib.bf.frame_diff(a, b, lib.frame_words(base["part"])).items():
                base["pair_" + k] = v
        except Exception as e:
            base["pair_error"] = str(e)[:200]
    auto = {}
    ap = os.path.join(rundir, "auto_variants.csv")
    if os.path.isfile(ap):
        for r in lib.read_csv(ap):
            if r.get("variant", "-") != "-":
                auto[r["variant"]] = r
    expected, src = lib.doc_bits(base["device"] or pt.get("device", ""))
    if os.path.isfile(os.path.join(rundir, "FAILED")):
        msg = open(os.path.join(rundir, "FAILED"), errors="replace").readline().strip()
        return [dict(base, variant="", status="FAILED", error=msg[:300])]
    if not os.path.isfile(os.path.join(rundir, "DONE")):
        return [dict(base, variant="", status="NOT_RUN", error="")]
    cct = lib.parse_cct(rundir)
    rows = []
    for o in lib.parse_outputs(rundir):
        v = o["variant"]
        files = [("full", os.path.join(rundir, o["binfile"]))]
        if flow == "dfx":
            stem = os.path.splitext(o["binfile"])[0]
            for p in sorted(glob.glob(os.path.join(rundir, stem + "*partial*.bin"))):
                files.append(("partial", p))
        for kind, path in files:
            row = dict(base, variant=v, kind=kind, status="OK" if o["ok"] == "1" else "ERROR",
                       error=o.get("error", "")[:300])
            row["variant_props"] = json.dumps(dict(pt.get("variant_props", {}).get(v, {})))
            a = auto.get(v) or (auto.get(v[:-1]) if v.endswith("c") else None)
            if a:
                comp = v not in auto
                props = {a["property"]: a["value"]}
                if comp:
                    props["BITSTREAM.GENERAL.COMPRESS"] = "TRUE"
                row.update(auto_property=a["property"], auto_value=a["value"], auto_default=a["default"],
                           auto_compressed=int(comp), variant_props=json.dumps(props))
            compressed = str(json.loads(row["variant_props"]).get("BITSTREAM.GENERAL.COMPRESS", "")).upper() == "TRUE"
            row["compressed"] = int(compressed)
            if kind == "full":
                row["doc_bits"] = expected or ""
                row["doc_source"] = src
            if o["ok"] == "1" and os.path.isfile(path):
                row.update(lib.analyse_bin(path, row["part"]))
                row["bin_file"] = os.path.relpath(path, lib.WORK)
                # the vendor figure is the UNCOMPRESSED size; a compressed bitstream is
                # not "inconsistent" with it (review B14)
                if kind == "full" and expected and not compressed:
                    row["match_doc"] = int(row["bin_bytes"] * 8 == expected)
            elif o["ok"] == "1":
                row["status"] = "MISSING_BIN"
            for (cv, i), text in cct.items():
                if cv == v:
                    row["cct%d_raw" % i] = " / ".join(t.strip() for t in text.splitlines() if t.strip())[:400]
                    row["cct%d_ms" % i] = lib.first_time_ms(text) or ""
            rows.append(row)
    if not rows:
        rows.append(dict(base, variant="", status="NO_OUTPUT", error=""))
    return rows


def cleanup(rundir, keep_dcp, keep_bit):
    if not keep_dcp:
        for p in glob.glob(os.path.join(rundir, "*.dcp")):
            os.remove(p)
    if not keep_bit:
        for p in glob.glob(os.path.join(rundir, "*.bit")):
            os.remove(p)
    shutil.rmtree(os.path.join(rundir, ".Xil"), ignore_errors=True)


MIN_FREE_GB = float(os.environ.get("BITSTREAM_MIN_FREE_GB", "5"))


def check_disk():
    """Refuse to start a Vivado run when the work disk or /tmp is almost full."""
    for path in (lib.WORK, os.environ.get("TMPDIR", "/tmp"), os.path.expanduser("~")):
        try:
            free = shutil.disk_usage(path).free / 1e9
        except OSError:
            continue
        if free < MIN_FREE_GB:
            raise SystemExit("STOP: only %.1f GB free on %s (need %.0f GB). Free disk space and rerun; "
                             "finished points are kept." % (free, path, MIN_FREE_GB))


def run_point(study, pt, args, vivado):
    if not args.dry_run:
        check_disk()
    rundir, needed = prepare(study, pt, args.force)
    tag = "%s/%s" % (study.META["id"], pt["id"])
    if needed is None:
        print("[busy] %s (being built by another runner process)" % tag, flush=True)
        return collect(study, pt, rundir)
    if needed and not args.dry_run:
        tcl = os.path.join(COMMON, study.META.get("tcl", "build.tcl"))
        t0 = time.time()
        print("[run ] %s" % tag, flush=True)
        tmo = max(args.timeout, study.META.get("min_timeout", 0))
        rc = lib.run_vivado(vivado, tcl, "point.tcl", rundir, tmo)
        if rc == "timeout":
            with open(os.path.join(rundir, "FAILED"), "w") as f:
                f.write("timeout after %d s\n" % tmo)
        elif rc != 0 and not os.path.isfile(os.path.join(rundir, "FAILED")):
            with open(os.path.join(rundir, "FAILED"), "w") as f:
                f.write("vivado exit code %s (see vivado.log)\n" % rc)
        state = "done" if os.path.isfile(os.path.join(rundir, "DONE")) else "FAILED"
        print("[%s] %s  %.0f s" % (state, tag, time.time() - t0), flush=True)
        cleanup(rundir, args.keep_dcp, study.META.get("keep_bit", False))
        try:
            os.remove(os.path.join(rundir, "RUNNING"))
        except OSError:
            pass
    elif not needed:
        print("[skip] %s (already done; --force to rerun)" % tag, flush=True)
    else:
        print("[dry ] %s -> %s" % (tag, rundir), flush=True)
    return collect(study, pt, rundir)


# --------------------------------------------------------------------------- reports
def results_dir(study):
    return os.path.join(study.DIR, "results")


def write_report(study, rows=None):
    rd = results_dir(study)
    if rows is None:
        rows = lib.read_csv(os.path.join(rd, "results.csv"))
    env_path = os.path.join(rd, "environment.json")
    env = json.load(open(env_path)) if os.path.isfile(env_path) else lib.environment()
    text = study.report(rows, env)
    with open(os.path.join(rd, "report.md"), "w") as f:
        f.write(text)
    print("[report] %s" % os.path.relpath(os.path.join(rd, "report.md"), lib.ROOT))


def select(pts, only):
    """--only a,b,c (point ids or fnmatch patterns)."""
    if not only:
        return pts
    import fnmatch
    pats = [p.strip() for p in only.split(",") if p.strip()]
    return [p for p in pts if any(fnmatch.fnmatch(p["id"], q) for q in pats)]


def run_batch(study, todo, args, vivado, rows_by_point, rd, order):
    with cf.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        futs = {ex.submit(run_point, study, pt, args, vivado): pt for pt in todo}
        for fut in cf.as_completed(futs):
            pt = futs[fut]
            try:
                rows_by_point[pt["id"]] = fut.result()
            except Exception as e:  # keep going with the other points
                rows_by_point[pt["id"]] = [{"study": study.META["id"], "point": pt["id"],
                                            "status": "RUNNER_ERROR", "error": str(e)[:300]}]
            ordered = [r for p in order for r in rows_by_point.get(p["id"], [])]
            lib.write_csv(os.path.join(rd, "results.csv"), ordered)   # after every point


def saved_points(study):
    """Points of an adaptive study = the point.json files already in work/<study>/."""
    sdir = os.path.join(lib.WORK, study.META["id"])
    pts = []
    for p in sorted(glob.glob(os.path.join(sdir, "*", "point.json"))):
        try:
            pts.append(json.load(open(p)))
        except (OSError, ValueError):
            pass
    return pts


def run_adaptive(study, ctx, args, vivado, rows_by_point, rd):
    """Rounds of propose -> run -> learn. A round that already has run
    directories is reused, so the study can be resumed like any other."""
    rounds = study.META["adaptive"]["rounds"]
    all_pts = []
    for k in range(rounds):
        tag = "r%02d_" % k
        done = [p for p in saved_points(study) if p["id"].startswith(tag)]
        hist = [r for p in all_pts for r in rows_by_point.get(p["id"], [])]
        pts = done or study.propose(ctx, hist, k)
        if not pts:
            break
        print("=== %s round %d/%d (%d points%s)" % (study.META["id"], k + 1, rounds, len(pts),
                                                    ", resumed" if done else ""), flush=True)
        all_pts += pts
        run_batch(study, pts, args, vivado, rows_by_point, rd, all_pts)
    return all_pts


def cmd_run(args):
    vivado = lib.find_vivado()
    if not vivado and not args.dry_run:
        raise SystemExit("vivado not found: source settings64.sh or set VIVADO=/path/to/vivado")
    if not lib.load_parts():
        raise SystemExit("run 'python3 experiments/run.py preflight' first")
    ids = [os.path.basename(d).split("_")[0] for d in study_dirs()] if args.studies == ["all"] else args.studies
    ctx = Ctx()
    for sid in ids:
        study = load_study(sid)
        if study.META.get("manual"):
            if args.studies == ["all"]:
                print("[skip] %s is manual (%s)" % (sid, study.META.get("manual")))
                continue
        rd = results_dir(study)
        os.makedirs(rd, exist_ok=True)
        env = lib.environment()
        env["vivado"] = vivado or ""
        env["started"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        rows_by_point = {}
        if study.META.get("adaptive"):
            pts = run_adaptive(study, ctx, args, vivado, rows_by_point, rd)
        else:
            pts = select(study.points(ctx), args.only)
            print("=== %s  %s  (%d points)" % (study.META["id"], study.META["title"], len(pts)), flush=True)
            run_batch(study, pts, args, vivado, rows_by_point, rd, pts)
            if args.only:   # keep the rows of the points that were not selected
                pts = study.points(ctx)
                for pt in pts:
                    if pt["id"] not in rows_by_point:
                        rows_by_point[pt["id"]] = collect(study, pt, os.path.join(lib.WORK, study.META["id"], pt["id"]))
        env["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        env.update(point_span(study, pts))
        with open(os.path.join(rd, "environment.json"), "w") as f:
            json.dump(env, f, indent=1)
        ordered = [r for p in pts for r in rows_by_point.get(p["id"], [])]
        lib.write_csv(os.path.join(rd, "results.csv"), ordered)
        write_report(study, ordered)


def point_span(study, pts):
    """Real time span of the Vivado runs behind the results (review D11).

    started/finished above belong to this invocation; reused points were run
    earlier, so the span is taken from the facts.txt of every point."""
    stamps = []
    for pt in pts:
        f = os.path.join(lib.WORK, study.META["id"], pt["id"], "facts.txt")
        if os.path.isfile(f):
            stamps.append(os.path.getmtime(f))
    if not stamps:
        return {}
    fmt = lambda t: time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t))
    return {"points_with_facts": len(stamps), "first_point_finished": fmt(min(stamps)),
            "last_point_finished": fmt(max(stamps))}


def cmd_publish(args):
    """Copy the local results of each study (experiments/SNN_*/results/) to the
    published folder results/SNN_*/ (review D3). Raw Vivado output stays in work/."""
    import shutil
    ids = [os.path.basename(d).split("_")[0] for d in study_dirs()] if args.studies == ["all"] else args.studies
    for sid in ids:
        s = load_study(sid)
        src = results_dir(s)
        if not os.path.isfile(os.path.join(src, "results.csv")):
            print("[skip] %s: no results" % sid)
            continue
        dst = os.path.join(lib.ROOT, "results", os.path.basename(s.DIR))
        os.makedirs(dst, exist_ok=True)
        n = 0
        for name in sorted(os.listdir(src)):
            path = os.path.join(src, name)
            if os.path.isfile(path) and not name.endswith((".bit", ".bin", ".dcp")):
                shutil.copy2(path, os.path.join(dst, name))
                n += 1
        print("[publish] %s: %d files -> %s" % (sid, n, os.path.relpath(dst, lib.ROOT)))


def cmd_preflight(args):
    vivado = lib.find_vivado()
    if not vivado:
        raise SystemExit("vivado not found: source <Vivado>/settings64.sh or set VIVADO=/path/to/vivado")
    os.makedirs(lib.PREFLIGHT, exist_ok=True)
    print("vivado:", vivado)
    rc = lib.run_vivado(vivado, os.path.join(COMMON, "preflight.tcl"), lib.PREFLIGHT, lib.PREFLIGHT,
                        3600, log="preflight.log")
    parts = lib.load_parts()
    print("vivado version:", lib.vivado_version(), " exit:", rc)
    print("installed parts:", len(parts), " devices:", len({p["device"] for p in parts}))
    ctx = Ctx()
    for d in study_dirs():
        s = load_study(os.path.basename(d).split("_")[0])
        try:
            pts = s.points(ctx) if not s.META.get("adaptive") else s.propose(ctx, [], 0)
        except Exception as e:
            pts = []
            print("  %s: cannot build points: %s" % (s.META["id"], e))
        missing = getattr(s, "MISSING", [])
        print("  %s %-45s %3d points%s" % (s.META["id"], s.META["title"][:45], len(pts),
                                           ("  (devices not installed: %s)" % ", ".join(missing)) if missing else ""))
    with open(os.path.join(lib.PREFLIGHT, "environment.json"), "w") as f:
        json.dump(dict(lib.environment(), vivado=vivado), f, indent=1)


def cmd_list(args):
    ctx = Ctx()
    for d in study_dirs():
        s = load_study(os.path.basename(d).split("_")[0])
        pts = (saved_points(s) if s.META.get("adaptive") else s.points(ctx)) if ctx.parts else []
        print("%s  %s%s" % (s.META["id"], s.META["title"], "  [manual]" if s.META.get("manual") else
                            "  [adaptive: %d rounds]" % s.META["adaptive"]["rounds"] if s.META.get("adaptive") else ""))
        for p in pts:
            print("     %-28s %s" % (p["id"], p["cfg"].get("part", "")))


def cmd_report(args):
    """Rebuild results.csv from the run directories (if present) and report.md."""
    ids = [os.path.basename(d).split("_")[0] for d in study_dirs()] if args.studies == ["all"] else args.studies
    ctx = Ctx()
    for sid in ids:
        s = load_study(sid)
        rd = results_dir(s)
        sdir = os.path.join(lib.WORK, s.META["id"])
        if ctx.parts and os.path.isdir(sdir) and not s.META.get("manual"):
            pts = saved_points(s) if s.META.get("adaptive") else s.points(ctx)
            rows = [r for pt in pts for r in collect(s, pt, os.path.join(sdir, pt["id"]))]
            os.makedirs(rd, exist_ok=True)
            lib.write_csv(os.path.join(rd, "results.csv"), rows)
            print("[collect] %s: %d rows from %s" % (s.META["id"], len(rows), sdir))
        if os.path.isfile(os.path.join(rd, "results.csv")):
            write_report(s)


def cmd_summary(args):
    sys.path.insert(0, HERE)
    import summary
    summary.main([load_study(os.path.basename(d).split("_")[0]) for d in study_dirs()])


def cmd_describe(args):
    import describe
    describe.main([load_study(os.path.basename(d).split("_")[0]) for d in study_dirs()])


def cmd_ml(args):
    sys.path.insert(0, os.path.join(HERE, "ml"))
    import analyze
    analyze.main([load_study(os.path.basename(d).split("_")[0]) for d in study_dirs()], args)


def cmd_compressors(args):
    sys.path.insert(0, os.path.join(HERE, "analysis"))
    import compressors
    compressors.main(args)


def cmd_hw(args):
    s = load_study("S09")
    s.run_hw(args, Ctx(), lib.find_vivado(), sys.modules[__name__], s)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight")
    sub.add_parser("list")
    r = sub.add_parser("run")
    r.add_argument("studies", nargs="+")
    r.add_argument("-j", "--jobs", type=int, default=1)
    r.add_argument("--force", action="store_true")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--keep-dcp", action="store_true")
    r.add_argument("--timeout", type=int, default=4 * 3600)
    r.add_argument("--only", default="", help="comma-separated point ids / patterns, e.g. 'free_*,pb_rows1'")
    rp = sub.add_parser("report")
    rp.add_argument("studies", nargs="+")
    sub.add_parser("summary")
    pb = sub.add_parser("publish", help="copy experiments/SNN_*/results/ to results/SNN_*/")
    pb.add_argument("studies", nargs="+")
    sub.add_parser("describe")
    m = sub.add_parser("ml", help="machine-learning analysis over all results (experiments/ml)")
    m.add_argument("--target", default="c_ratio", help="c_ratio | nonzero_frac | c_bytes")
    m.add_argument("--folds", type=int, default=5)
    c = sub.add_parser("compressors", help="S27: literature compressors on the produced bitstreams (offline)")
    c.add_argument("--max", type=int, default=400)
    h = sub.add_parser("hw")
    h.add_argument("--part", required=True, help="part on your board, e.g. xc7a35tcpg236-1")
    h.add_argument("--repeats", type=int, default=5)
    h.add_argument("--yes", action="store_true", help="do not ask before programming the board")
    h.add_argument("--hw-server", default="localhost:3121")
    h.add_argument("--force", action="store_true")
    h.add_argument("--keep-dcp", action="store_true")
    h.add_argument("--dry-run", action="store_true")
    h.add_argument("--timeout", type=int, default=4 * 3600)
    h.add_argument("-j", "--jobs", type=int, default=1)
    args = ap.parse_args()
    {"preflight": cmd_preflight, "list": cmd_list, "run": cmd_run, "report": cmd_report,
     "summary": cmd_summary, "hw": cmd_hw, "describe": cmd_describe, "ml": cmd_ml,
     "compressors": cmd_compressors, "publish": cmd_publish}[args.cmd](args)


if __name__ == "__main__":
    main()
