import os
from math import isqrt
from time import perf_counter


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


def char_at(seed: str, p: int) -> str:
    s = len(seed)
    while p >= s:
        d = p - s
        n = (isqrt(1 + 8 * d) - 1) // 2
        while s + n * (n + 1) // 2 <= p:
            n += 1
        while n > 1 and s + (n - 1) * n // 2 > p:
            n -= 1

        prev_len = s + (n - 1) * n // 2
        offset = p - prev_len
        p = 2 * n - 2 - offset
    return seed[p]


# Part 1:
def part(seed, start, len_) -> str | int:
    return "".join(char_at(seed, start + i) for i in range(len_))


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n")]
        seed = content[0].split(" ")[1]
        start = int(content[1].split(": ")[1]) - 1
        len_ = int(content[2].split(": ")[1])
    return seed, start, len_


@profiler
def solve():
    seed, start, len_ = get_input()
    print(f"Part 1: {part(seed, start, len_)}")
    print(f"Part 2: {part(seed, start + 100000000000000, len_)}")


if __name__ == "__main__":
    solve()
