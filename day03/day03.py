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
def part1(content, max_iter) -> str | int:
    squares = 0
    for (row, col) in content:
        # iter for square size
        for size in range(1, max_iter-max(row, col)):
            if (
                (row, col+size) in content
                and (row+size, col) in content
                and (row+size, col+size) in content
            ):
                squares += 1
    return squares


# Part 2:
def part2(content, max_iter) -> str | int:
    squares = part1(content, max_iter)
    for (row, col) in content:
        for r_offset in range(1, max_iter-row):
            for c_offset in range(1, max_iter-col):
                if (
                    (row+r_offset, col+c_offset) in content
                    and (row-c_offset, col+r_offset) in content
                    and (row+r_offset-c_offset, col+c_offset+r_offset) in content
                ):
                    squares += 1
    return squares


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n")]
        row_len = len(content[0])
        col_len = len(content)
        tree_map = set()
        for row, line in enumerate(content):
            for col, char in enumerate(line):
                if char == "#":
                    tree_map.add((row, col))
    return tree_map, max(row_len, col_len)


@profiler
def solve():
    content, max_iter = get_input()
    print(f"Part 1: {part1(content, max_iter)}")
    print(f"Part 2: {part2(content, max_iter)}")


if __name__ == "__main__":
    solve()
