import os
import sys
from collections import deque
from itertools import combinations
from math import comb
from time import perf_counter

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
OPPOSITE = [1, 0, 3, 2]
TILE_DIRECTIONS = {
    "|": {0, 1},
    "-": {2, 3},
    "F": {1, 3},
    "7": {1, 2},
    "L": {0, 3},
    "J": {0, 2},
}
DIRECTION_TILE = {frozenset(v): k for k, v in TILE_DIRECTIONS.items()}


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


def print_map(content):
    max_ = len(content[0])
    vals = [x for x in range(-1, max_)]
    first = [(x // 10) % 10 for x in vals]
    second = [x % 10 for x in vals]

    print(f"     {''.join([str(x) if x > 0 else ' ' for x in first])}")
    print(f"     {''.join([str(x) for x in second])}")
    print(f"{'-' * (max_ + 5)}")

    for num, row in enumerate(content):
        print(f"{num - 1:3}: {''.join(row)}")


def neighbor_can_must_connect(tile, ny, nx):
    match tile:
        case "#":
            return False, False
        case ".":
            return True, False
        case "|":
            return ny != 0, True
        case "-":
            return nx != 0, True
        case "F":
            return (ny, nx) in [(0, -1), (-1, 0)], True
        case "7":
            return (ny, nx) in [(0, 1), (-1, 0)], True
        case "J":
            return (ny, nx) in [(0, 1), (1, 0)], True
        case "L":
            return (ny, nx) in [(0, -1), (1, 0)], True
        case _:
            raise ValueError(f"Invalid tile {tile}")


neighbor_options = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def find_tile(content, y, x):
    must_neighbors = []
    can_neighbors = []
    for ny, nx in neighbor_options:
        can, must = neighbor_can_must_connect(content[y + ny][x + nx], ny, nx)
        if can:
            can_neighbors.append((ny, nx))
            if must:
                must_neighbors.append((ny, nx))

    neighbors = []
    if len(must_neighbors) > 2:
        raise ValueError(f"To many connections forced at tile {y, x}")
    if len(must_neighbors) == 2:
        neighbors = must_neighbors
    elif len(can_neighbors) == 2:
        neighbors = can_neighbors

    if neighbors:
        if (-1, 0) in neighbors:
            if (1, 0) in neighbors:
                return "|", can_neighbors
            if (0, 1) in neighbors:
                return "L", can_neighbors
            if (0, -1) in neighbors:
                return "J", can_neighbors
        elif (1, 0) in neighbors:
            if (0, 1) in neighbors:
                return "F", can_neighbors
            if (0, -1) in neighbors:
                return "7", can_neighbors
        elif (0, 1) in neighbors and (0, -1) in neighbors:
            return "-", can_neighbors
        else:
            raise ValueError(f"Unknown neighbors combination: {neighbors}")
    return ".", can_neighbors


time_lookup = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def calculate_prod_time(content):
    time = 0
    for y in range(1, len(content)):
        for x in range(1, len(content)):
            symbol = content[y][x]
            if symbol == "#" or symbol == ".":
                continue
            base_time = time_lookup[symbol]
            pos_factor = 1
            pos_factor += y - 1 + (1000 * (x - 1))
            time += base_time * pos_factor
    return time


# Part 1:
def part1(content=None) -> str | int:
    revisit = []
    for y in range(1, len(content)):
        for x in range(1, len(content[0])):
            if content[y][x] == ".":
                tile, neighbors = find_tile(content, y, x)
                if tile == ".":
                    revisit.append((y, x))
                    continue
                content[y][x] = tile

    while revisit:
        y, x = revisit.pop(0)
        if content[y][x] != ".":
            continue
        tile, neighbors = find_tile(content, y, x)
        if tile == ".":
            continue
        content[y][x] = tile
        for ny, nx in neighbors:
            if content[y + ny][x + nx] == ".":
                revisit.append((y + ny, x + nx))
    # print_map(content)
    return calculate_prod_time(content)


def solve_loop(board):
    sys.setrecursionlimit(1_000_000)

    height, width = len(board), len(board[0])
    cells = [(y, x) for y in range(height) for x in range(width) if board[y][x] != "#"]
    cell_id = {pos: i for i, pos in enumerate(cells)}
    n = len(cells)

    edges = []
    edge_id = {}
    incident = [[] for _ in range(n)]

    for i, (y, x) in enumerate(cells):
        tile = board[y][x]

        for d, (dy, dx) in enumerate(DIRECTIONS):
            ny, nx = y + dy, x + dx

            if not (0 <= ny < height and 0 <= nx < width):
                continue
            if board[ny][nx] == "#":
                continue

            if tile != "." and d not in TILE_DIRECTIONS[tile]:
                continue

            ntile = board[ny][nx]
            if ntile != "." and OPPOSITE[d] not in TILE_DIRECTIONS[ntile]:
                continue

            a, b = i, cell_id[(ny, nx)]
            key = (min(a, b), max(a, b))

            if key in edge_id:
                continue

            edge_id[key] = len(edges)
            edges.append(key)
            incident[a].append(edge_id[key])
            incident[b].append(edge_id[key])

    # 0 = unknown, 1 = selected, -1 = forbidden
    state = [0] * len(edges)
    selected = [0] * n
    undecided = [0] * n

    for a, b in edges:
        undecided[a] += 1
        undecided[b] += 1

    total_selected = 0
    trail = []
    history = []

    parent = list(range(n))
    size = [1] * n

    def find(a):
        while parent[a] != a:
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)

        if ra == rb:
            return False

        if size[ra] < size[rb]:
            ra, rb = rb, ra

        parent[rb] = ra
        size[ra] += size[rb]
        history.append((rb, ra, size[rb]))
        return True

    def checkpoint():
        return len(trail), len(history), total_selected

    def rollback(cp):
        nonlocal total_selected

        trail_len, history_len, old_total = cp

        while len(trail) > trail_len:
            e, old, a, old_on_a, old_unk_a, b, old_on_b, old_unk_b = trail.pop()
            state[e] = old
            selected[a] = old_on_a
            undecided[a] = old_unk_a
            selected[b] = old_on_b
            undecided[b] = old_unk_b

        while len(history) > history_len:
            rb, ra, old_size = history.pop()
            parent[rb] = rb
            size[ra] -= old_size

        total_selected = old_total

    def set_state(e, new_state):
        nonlocal total_selected

        a, b = edges[e]
        old_state = state[e]

        if old_state == new_state:
            return

        trail.append(
            (
                e,
                old_state,
                a,
                selected[a],
                undecided[a],
                b,
                selected[b],
                undecided[b],
            )
        )

        if old_state == 1:
            selected[a] -= 1
            selected[b] -= 1
            total_selected -= 1
        elif old_state == 0:
            undecided[a] -= 1
            undecided[b] -= 1

        if new_state == 1:
            selected[a] += 1
            selected[b] += 1
            total_selected += 1
        elif new_state == 0:
            undecided[a] += 1
            undecided[b] += 1

        state[e] = new_state

    def select_edge(e, queue):
        if state[e] == 1:
            return True
        if state[e] == -1:
            return False

        a, b = edges[e]

        if selected[a] >= 2 or selected[b] >= 2:
            return False

        closes_cycle = find(a) == find(b)

        # A cycle is only allowed if it is the final edge of the single loop.
        if closes_cycle and total_selected + 1 != n:
            return False

        set_state(e, 1)

        if not closes_cycle:
            union(a, b)

        queue.append(a)
        queue.append(b)
        return True

    def forbid_edge(e, queue):
        if state[e] == -1:
            return True
        if state[e] == 1:
            return False

        a, b = edges[e]
        set_state(e, -1)
        queue.append(a)
        queue.append(b)
        return True

    def propagate(queue):
        while queue:
            c = queue.popleft()
            chosen = selected[c]
            possible = undecided[c]

            if chosen > 2 or chosen + possible < 2:
                return False

            if chosen == 2:
                for e in incident[c]:
                    if state[e] == 0 and not forbid_edge(e, queue):
                        return False
            elif chosen + possible == 2:
                for e in incident[c]:
                    if state[e] == 0 and not select_edge(e, queue):
                        return False

        return True

    # Force every already-known tile to use its two directions.
    queue = deque()

    for c, (y, x) in enumerate(cells):
        if board[y][x] != ".":
            for e in incident[c]:
                if state[e] == 0 and not select_edge(e, queue):
                    raise ValueError("fixed tile cannot connect")

    queue.extend(range(n))

    if not propagate(queue):
        raise ValueError("degree propagation failed")

    def choose_cell():
        best_cell = None
        best_count = None

        for c in range(n):
            if undecided[c] == 0:
                continue

            need = 2 - selected[c]

            if need < 0 or need > undecided[c]:
                return c, None

            choices = comb(undecided[c], need)

            if choices > 1 and (best_count is None or choices < best_count):
                best_cell = c
                best_count = choices

                if best_count == 2:
                    break

        return best_cell, best_count

    def search():
        if total_selected == n:
            return all(degree == 2 for degree in selected)

        c, choices = choose_cell()

        if c is None or choices is None:
            return False

        candidates = [e for e in incident[c] if state[e] == 0]
        need = 2 - selected[c]

        for combination in combinations(candidates, need):
            cp = checkpoint()
            branch_queue = deque()
            chosen = set(combination)
            ok = True

            for e in chosen:
                if not select_edge(e, branch_queue):
                    ok = False
                    break

            if ok:
                for e in candidates:
                    if e not in chosen and not forbid_edge(e, branch_queue):
                        ok = False
                        break

            if ok and propagate(branch_queue):
                if total_selected == n:
                    if all(degree == 2 for degree in selected):
                        return True
                elif search():
                    return True

            rollback(cp)

        return False

    if not search():
        raise ValueError("no single-loop repair found")

    # Convert the selected edges back into tile characters.
    for c, (y, x) in enumerate(cells):
        dirs = set()

        for e in incident[c]:
            if state[e] != 1:
                continue

            a, b = edges[e]
            other = b if a == c else a
            oy, ox = cells[other]
            dirs.add(DIRECTIONS.index((oy - y, ox - x)))

        board[y][x] = DIRECTION_TILE[frozenset(dirs)]

    return calculate_prod_time(board)


# Part 1:
def part2(content=None) -> str | int:
    return solve_loop(content)


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n")]
        map_ = [[c for c in l] for l in content]
        # add blocker around all tiles:
        map_ = [["#", *l, "#"] for l in map_]
        map_.append(["#"] * len(map_[0]))
        map_.insert(0, ["#"] * len(map_[0]))
    return map_


@profiler
def solve():
    content = get_input()
    print(f"Part 1: {part1(content)}")
    print(f"Part 2: {part2(content)}")


if __name__ == "__main__":
    solve()
