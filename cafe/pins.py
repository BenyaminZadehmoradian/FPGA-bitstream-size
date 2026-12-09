"""Synthetic pin plans for evaluation (review M7).

The S28 designs have no board pinout, so in S28 cafe chose the pins itself
(--io near). A real design has its pins fixed by the PCB. To measure cafe in
that situation, a fixed pin plan is generated and given to EVERY run (baseline
and floorplans alike), and cafe is run with --io keep:

    scatter  ports spread round-robin over all banks (worst case, S26 "scatter")
    far      all ports in one bank, the one farthest from the device centre
    near     all ports in the bank closest to the device centre

Clock inputs go to a clock-capable pin of the first bank used. All pins use
LVCMOS18, which every 7-series and UltraScale+ bank type accepts.
"""
import csv
import re

STD = "LVCMOS18"


def _cr_xy(cr):
    m = re.search(r"X(\d+)Y(\d+)", cr or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def _bus_key(port):
    m = re.match(r"(.*)\[(\d+)\]$", port)
    return (m.group(1), int(m.group(2))) if m else (port, -1)


CC_FUNC = re.compile(r"_(GC|HDGC|MRCC|SRCC|CC)(_|$)")


def is_cc(pin):
    return str(pin.get("clock_capable")) == "1" or bool(CC_FUNC.search(pin.get("func") or ""))


def load(ports_csv, iopins_csv):
    with open(ports_csv, newline="") as fh:
        ports = list(csv.DictReader(fh))
    with open(iopins_csv, newline="") as fh:
        pins = [r for r in csv.DictReader(fh) if r.get("pin") and r.get("bank")]
    return ports, pins


def plan(ports, pins, mode):
    """Returns (xdc text, sorted list of the clock regions used)."""
    if mode not in ("scatter", "far", "near"):
        raise ValueError(f"unknown pin plan '{mode}'")
    banks = {}
    for p in pins:
        banks.setdefault(p["bank"], []).append(p)
    for b in banks.values():
        b.sort(key=lambda p: p["pin"])
    crs = [c for c in (_cr_xy(p["cr"]) for p in pins) if c]
    if not crs:
        raise ValueError("no clock region information in the pin list")
    cx = (min(c[0] for c in crs) + max(c[0] for c in crs)) / 2
    cy = (min(c[1] for c in crs) + max(c[1] for c in crs)) / 2

    def bank_dist(b):
        cs = [c for c in (_cr_xy(p["cr"]) for p in banks[b]) if c]
        if not cs:
            return 0.0
        return sum(abs(c[0] - cx) * 4 + abs(c[1] - cy) for c in cs) / len(cs)

    data = [p for p in ports if p.get("direction") in ("IN", "OUT", "INOUT") and str(p.get("is_clock")) != "1"
            and not p.get("pin")]
    clocks = [p for p in ports if str(p.get("is_clock")) == "1" and not p.get("pin")]
    data.sort(key=lambda p: _bus_key(p["port"]))
    # banks big enough for the data ports, in a deterministic order
    order = sorted(banks, key=lambda b: (bank_dist(b), b))
    if mode == "far":
        order = order[::-1]
    chosen = {}
    used_pins = set()
    if mode == "scatter":
        pools = [[p for p in banks[b] if not is_cc(p)] for b in sorted(banks)]
        i = 0
        for port in data:
            for _ in range(len(pools)):
                pool = pools[i % len(pools)]
                i += 1
                if pool:
                    pin = pool.pop(0)
                    chosen[port["port"]] = pin
                    used_pins.add(pin["pin"])
                    break
    else:
        pool = []
        for b in order:
            pool += [p for p in banks[b] if not is_cc(p)]
        for port, pin in zip(data, pool):
            chosen[port["port"]] = pin
            used_pins.add(pin["pin"])
    if len(chosen) < len(data):
        raise ValueError(f"not enough package pins for {len(data)} ports")
    # clocks: a clock-capable pin, preferably in a bank already used
    first_banks = [pin["bank"] for pin in chosen.values()] or order
    cc = [p for b in list(dict.fromkeys(first_banks)) + order for p in banks.get(b, [])
          if is_cc(p) and p["pin"] not in used_pins]
    if len(cc) < len(clocks):
        # an unplaceable clock input fails place_design later (S28 io_wide@zu3eg); fail here instead
        raise ValueError(f"no free clock-capable pin for {len(clocks) - len(cc)} clock input(s)")
    for port, pin in zip(clocks, cc):
        chosen[port["port"]] = pin
        used_pins.add(pin["pin"])
    lines = [f"# synthetic pin plan '{mode}' (cafe.pins) - evaluation only, not a board pinout"]
    for port in sorted(chosen, key=_bus_key):
        lines.append(f"set_property PACKAGE_PIN {chosen[port]['pin']} [get_ports {{{port}}}]")
        lines.append(f"set_property IOSTANDARD {STD} [get_ports {{{port}}}]")
    used_crs = sorted({pin["cr"] for pin in chosen.values() if pin.get("cr")})
    return "\n".join(lines) + "\n", used_crs
