import os
from time import perf_counter


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


# Part 1:
def part1(prog, acc=2026) -> str | int:
    for kind, c, cmp, thr in prog:
        if cmp is None or (cmp == ">" and acc > thr) or (cmp == "<" and acc < thr):
            acc = acc + c if kind == "add" else c - acc
    return acc


# Part 2:
def part2(prog) -> str | int:
    t = [(2026, 2026)]
    for step in reversed(prog):
        t = preimage(t, *step)

    return sum(hi - lo + 1 for lo, hi in t)


def preimage(t, kind, c, cmp, thr):
    if cmp is None:
        ident = []
    elif cmp == ">":
        ident = [(lo, min(hi, thr)) for lo, hi in t]
    else:
        ident = [(max(lo, thr), hi) for lo, hi in t]

    if kind == "add":
        tr = [(lo - c, hi - c) for lo, hi in t]
    else:
        tr = [(c - hi, c - lo) for lo, hi in t]

    if cmp == ">":
        tr = [(max(lo, thr + 1), hi) for lo, hi in tr]
    elif cmp == "<":
        tr = [(lo, min(hi, thr - 1)) for lo, hi in tr]

    return merge(ident + tr)


def merge(intervals):
    intervals.sort()
    out = []
    for lo, hi in intervals:
        if lo > hi:
            continue
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n")]
        prog = []
        for line in content:
            body, _, cond = line.partition(" if ")
            a, opp, b = body[6:].split(" ")
            if opp == "-":
                kind, c = "neg", int(a)
            else:
                kind, c = "add", int(b)
            if cond:
                prog.append((kind, c, cond[4], int(cond[6:])))
            else:
                prog.append((kind, c, None, None))
    return prog


@profiler
def solve():
    content = get_input()
    print(f"Part 1: {part1(content)}")
    print(f"Part 2: {part2(content)}")


if __name__ == "__main__":
    solve()
