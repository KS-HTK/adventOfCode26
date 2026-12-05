import os
from time import perf_counter


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


def solve_barcodes(lst: list[list[str]]) -> bool:
    known = ["?"] * len(lst[0])
    for row in lst:
        for idx, elem in enumerate(row):
            if elem != known[idx] and known[idx] != "?" and elem != "?":
                return False
            if known[idx] == "?" and elem != "?":
                known[idx] = elem
    # print(f'{"".join(lst)}: {"".join(known)}')
    return True


# Part 1:
def part1(content=None) -> str | int:
    total = 0
    for barcode in content:
        len_ = 1
        while True:
            parts = [barcode[i : i + len_] for i in range(0, len(barcode), len_)]
            if solve_barcodes(parts):
                total += len_
                break
            len_ += 1
    return total


# Part 2:
def part2(content=None) -> str | int:
    barcode = "".join(content)
    return part1([barcode])


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n")]
    return content


@profiler
def solve():
    content = get_input()
    print(f"Part 1: {part1(content)}")
    print(f"Part 2: {part2(content)}")


if __name__ == "__main__":
    solve()
