import functools
import os
from time import perf_counter
from collections.abc import Callable
from itertools import product


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method
    

def parse_buttons(button: str) -> Callable[[int], int]:
    if button == "[bksp]":
        return lambda x: x//10
    if button == "[oct]":
        return lambda x: int(oct(x)[2:])
    if button.startswith("[*"):
        return lambda x: x*int(button[2:-1])
    if button.startswith("[/"):
        return lambda x: x//int(button[2:-1])
    if "->" in button:
        return lambda x: int(str(x).replace(button[1], button[4]))
    if button.startswith("["):
        return lambda x: int(str(x)+button[1:-1])
    raise ValueError(f"Unknown button: {button}")


# Part 1:
def part1(content=None) -> str | int:
    funcs = [parse_buttons(x) for x in content]
    reachable = set()
    for a in funcs:
        reachable.add(a(0))
    for a, b in product(funcs, repeat=2):
        reachable.add(b(a(0)))
    for a, b, c in product(funcs, repeat=3):
        reachable.add(c(b(a(0))))
    return sum(reachable)


# Part 2:
def part2(content=None) -> str | int:
    funcs = [parse_buttons(x) for x in content]
    completed = set()
    tasks = [0]
    reachable = set()
    while tasks:
        num = tasks.pop(0)
        completed.add(num)
        for f in funcs:
            neo = f(num)
            if neo < 10000 and neo not in completed and neo not in tasks:
                tasks.append(neo)
                reachable.add(neo)
    return sum(reachable)


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n")]
        content = content[0].split(" ")
    return content


@profiler
def solve():
    content = get_input()
    print(f"Part 1: {part1(content)}")
    print(f"Part 2: {part2(content)}")


if __name__ == "__main__":
    solve()
