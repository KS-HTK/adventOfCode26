import os
from collections import defaultdict, deque
from math import isqrt
from time import perf_counter


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


def bfs_distances(graph, start):
    distances = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbour in graph[node]:
            if neighbour not in distances:
                distances[neighbour] = distances[node] + 1
                queue.append(neighbour)
    return distances


def layout_grid(graph):
    size = isqrt(len(graph))
    corners = [node for node, neighbours in graph.items() if len(neighbours) == 2]
    first_corner = corners[0]
    dist_first = bfs_distances(graph, first_corner)

    # An adjacent corner is exactly size - 1 steps away.
    second_corner = next(c for c in corners if dist_first[c] == size - 1)
    dist_second = bfs_distances(graph, second_corner)

    coordinates = {}
    for node in graph:
        row = (dist_first[node] - dist_second[node] + size - 1) // 2
        col = dist_first[node] - row
        coordinates[node] = (row, col)
    return coordinates


# Part 1:
def part1(content=None) -> str | int:
    coordinates = layout_grid(content)
    size = isqrt(len(content))
    middle = (size // 2, size // 2)
    for node, coordinate in coordinates.items():
        if coordinate == middle:
            return node
    raise ValueError("No light found in the middle")


ORIENTATION_TARGETS = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}


def d4_transforms():
    return (
        lambda x, y: (x, y),
        lambda x, y: (x, -y),
        lambda x, y: (-x, y),
        lambda x, y: (-x, -y),
        lambda x, y: (y, x),
        lambda x, y: (y, -x),
        lambda x, y: (-y, x),
        lambda x, y: (-y, -x),
    )


# Part 2:
def part2(content=None) -> str:
    coordinates = layout_grid(content)
    target_1 = ORIENTATION_TARGETS[1]

    for transform in d4_transforms():
        # Translation that puts light 1 at its required coordinate.
        transformed_1 = transform(*coordinates[1])
        offset = (target_1[0] - transformed_1[0], target_1[1] - transformed_1[1])

        if all(
            transform(*coordinates[light])[0] + offset[0] == target[0]
            and transform(*coordinates[light])[1] + offset[1] == target[1]
            for light, target in ORIENTATION_TARGETS.items()
        ):
            x, y = transform(*coordinates[2026])
            return f"{x + offset[0]},{y + offset[1]}"
    raise ValueError("Could not find a valid grid orientation")


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n")]
        grid = defaultdict(set)
        for line in content:
            k, v = line.split("-")
            k = int(k)
            vals = {int(val) for val in v.split(",")}
            grid[k].update(vals)
            for v in vals:
                grid[v].add(k)
    return grid


@profiler
def solve():
    content = get_input()
    print(f"Part 1: {part1(content)}")
    print(f"Part 2: {part2(content)}")


if __name__ == "__main__":
    solve()
