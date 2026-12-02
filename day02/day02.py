import os
from time import perf_counter


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


WAYPOINTS = "roygbv"

SORT_ORDER = {"r": 0, "v": 1, "b": 2, "g": 3, "y": 4, "o": 5}


# Part 1:
def part1(content=None) -> str | int:
    total = 0
    current_pos = 0
    for instr in content:
        next_pos = WAYPOINTS.find(instr)
        if next_pos == current_pos:
            total += 6
        elif next_pos < current_pos:
            total += 6 - current_pos + next_pos
            current_pos = next_pos
        elif next_pos > current_pos:
            total += next_pos - current_pos
            current_pos = next_pos
    return total


# Part 2:
def part2(content=None) -> str | int:
    content = [x for x in content]
    content.sort(key=lambda x: SORT_ORDER[x])
    return part1(content)


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = next(s.strip() for s in f.read().rstrip().split("\n"))
    return content


@profiler
def solve():
    content = get_input()
    print(f"Part 1: {part1(content)}")
    print(f"Part 2: {part2(content)}")


if __name__ == "__main__":
    solve()
