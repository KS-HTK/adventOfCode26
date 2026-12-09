import os
from collections import deque
from collections.abc import Callable
from itertools import combinations
from math import comb
from time import perf_counter

type Grid = list[list[str]]
type Position = tuple[int, int]
type Edge = tuple[int, int]

DIRECTIONS: list[Position] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
OPPOSITE: list[int] = [1, 0, 3, 2]

TILE_DIRECTIONS: dict[str, frozenset[int]] = {
    "|": frozenset({0, 1}),
    "-": frozenset({2, 3}),
    "F": frozenset({1, 3}),
    "7": frozenset({1, 2}),
    "L": frozenset({0, 3}),
    "J": frozenset({0, 2}),
}
DIRECTION_TILE: dict[frozenset[int], str] = {directions: tile for tile, directions in TILE_DIRECTIONS.items()}
TILE_TIME: dict[str, int] = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def profiler[**P, R](method: Callable[P, R]) -> Callable[P, R]:
    def profiler_method(*arg: P.args, **kw: P.kwargs) -> R:
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


def connection_status(tile: str, direction: int) -> tuple[bool, bool]:
    """Return (can_connect, must_connect) for a tile reaching back to its neighbor."""
    if tile == "#":
        return False, False
    if tile == ".":
        return True, False
    return OPPOSITE[direction] in TILE_DIRECTIONS[tile], True


def find_tile(content: Grid, y: int, x: int) -> tuple[str, list[int]]:
    must_connect: list[int] = []
    can_connect: list[int] = []

    for direction, (dy, dx) in enumerate(DIRECTIONS):
        can, must = connection_status(content[y + dy][x + dx], direction)
        if can:
            can_connect.append(direction)
            if must:
                must_connect.append(direction)

    if len(must_connect) > 2:
        raise ValueError(f"Too many forced connections at {(y, x)}")

    if len(must_connect) == 2:
        directions = must_connect
    elif len(can_connect) == 2:
        directions = can_connect
    else:
        return ".", can_connect

    return DIRECTION_TILE[frozenset(directions)], can_connect


def calculate_prod_time(content: Grid) -> int:
    total = 0
    for y in range(1, len(content)):
        for x in range(1, len(content[0])):
            tile = content[y][x]
            if tile not in TILE_TIME:
                continue
            total += TILE_TIME[tile] * (1 + (y - 1) + 1000 * (x - 1))
    return total


# Part 1:
def part1(content: Grid) -> int:
    pending: deque[Position] = deque()

    for y in range(1, len(content)):
        for x in range(1, len(content[0])):
            if content[y][x] != ".":
                continue
            tile, can_connect = find_tile(content, y, x)
            if tile == ".":
                pending.append((y, x))
            else:
                content[y][x] = tile

    while pending:
        y, x = pending.popleft()
        if content[y][x] != ".":
            continue

        tile, can_connect = find_tile(content, y, x)
        if tile == ".":
            continue

        content[y][x] = tile
        for direction in can_connect:
            dy, dx = DIRECTIONS[direction]
            if content[y + dy][x + dx] == ".":
                pending.append((y + dy, x + dx))

    return calculate_prod_time(content)


# Part 2:
def part2(board: Grid) -> int:
    height, width = len(board), len(board[0])
    cells: list[Position] = [(y, x) for y in range(height) for x in range(width) if board[y][x] != "#"]
    cell_id: dict[Position, int] = {pos: i for i, pos in enumerate(cells)}
    cell_count = len(cells)

    edges: list[Edge] = []
    edge_id: dict[Edge, int] = {}
    incident: list[list[int]] = [[] for _ in range(cell_count)]

    for cell, (y, x) in enumerate(cells):
        tile = board[y][x]

        for direction, (dy, dx) in enumerate(DIRECTIONS):
            if tile != "." and direction not in TILE_DIRECTIONS[tile]:
                continue

            ny, nx = y + dy, x + dx
            if not (0 <= ny < height and 0 <= nx < width):
                continue

            can_connect, _ = connection_status(board[ny][nx], direction)
            if not can_connect:
                continue

            neighbor = cell_id[(ny, nx)]
            key = (min(cell, neighbor), max(cell, neighbor))
            if key in edge_id:
                continue

            edge_id[key] = len(edges)
            edges.append(key)
            incident[cell].append(edge_id[key])
            incident[neighbor].append(edge_id[key])

    UNKNOWN, SELECTED, FORBIDDEN = 0, 1, -1

    edge_state: list[int] = [UNKNOWN] * len(edges)
    chosen_count: list[int] = [0] * cell_count
    option_count: list[int] = [0] * cell_count

    for a, b in edges:
        option_count[a] += 1
        option_count[b] += 1

    total_chosen = 0
    edge_trail: list[tuple[int, int]] = []
    dsu_trail: list[tuple[int, int]] = []

    parent: list[int] = list(range(cell_count))
    size: list[int] = [1] * cell_count

    def find(cell: int) -> int:
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    def union(a: int, b: int) -> bool:
        root_a, root_b = find(a), find(b)
        if root_a == root_b:
            return False

        if size[root_a] < size[root_b]:
            root_a, root_b = root_b, root_a

        parent[root_b] = root_a
        size[root_a] += size[root_b]
        dsu_trail.append((root_b, root_a))
        return True

    def checkpoint() -> tuple[int, int]:
        return len(edge_trail), len(dsu_trail)

    def rollback(checkpoint_state: tuple[int, int]) -> None:
        nonlocal total_chosen

        edge_count, dsu_count = checkpoint_state

        while len(edge_trail) > edge_count:
            edge, old_state = edge_trail.pop()
            new_state = edge_state[edge]
            a, b = edges[edge]

            if new_state == SELECTED:
                chosen_count[a] -= 1
                chosen_count[b] -= 1
                total_chosen -= 1
            elif new_state == UNKNOWN:
                option_count[a] -= 1
                option_count[b] -= 1

            if old_state == SELECTED:
                chosen_count[a] += 1
                chosen_count[b] += 1
                total_chosen += 1
            elif old_state == UNKNOWN:
                option_count[a] += 1
                option_count[b] += 1

            edge_state[edge] = old_state

        while len(dsu_trail) > dsu_count:
            root_b, root_a = dsu_trail.pop()
            parent[root_b] = root_b
            size[root_a] -= size[root_b]

    def set_edge_state(edge: int, new_state: int) -> None:
        nonlocal total_chosen

        old_state = edge_state[edge]
        if old_state == new_state:
            return

        edge_trail.append((edge, old_state))
        a, b = edges[edge]

        if old_state == SELECTED:
            chosen_count[a] -= 1
            chosen_count[b] -= 1
            total_chosen -= 1
        elif old_state == UNKNOWN:
            option_count[a] -= 1
            option_count[b] -= 1

        if new_state == SELECTED:
            chosen_count[a] += 1
            chosen_count[b] += 1
            total_chosen += 1
        elif new_state == UNKNOWN:
            option_count[a] += 1
            option_count[b] += 1

        edge_state[edge] = new_state

    def select_edge(edge: int, queue: deque[int]) -> bool:
        if edge_state[edge] == SELECTED:
            return True
        if edge_state[edge] == FORBIDDEN:
            return False

        a, b = edges[edge]
        if chosen_count[a] >= 2 or chosen_count[b] >= 2:
            return False

        closes_cycle = find(a) == find(b)

        # A cycle is only valid if it is the final edge of the single loop.
        if closes_cycle and total_chosen + 1 != cell_count:
            return False

        set_edge_state(edge, SELECTED)
        if not closes_cycle:
            union(a, b)

        queue.extend((a, b))
        return True

    def forbid_edge(edge: int, queue: deque[int]) -> bool:
        if edge_state[edge] == FORBIDDEN:
            return True
        if edge_state[edge] == SELECTED:
            return False

        a, b = edges[edge]
        set_edge_state(edge, FORBIDDEN)
        queue.extend((a, b))
        return True

    def propagate(queue: deque[int]) -> bool:
        while queue:
            cell = queue.popleft()
            chosen = chosen_count[cell]
            possible = option_count[cell]

            if chosen > 2 or chosen + possible < 2:
                return False

            if chosen == 2:
                for edge in incident[cell]:
                    if edge_state[edge] == UNKNOWN and not forbid_edge(edge, queue):
                        return False
            elif chosen + possible == 2:
                for edge in incident[cell]:
                    if edge_state[edge] == UNKNOWN and not select_edge(edge, queue):
                        return False

        return True

    # Fix the edges of every already-known tile, then propagate all cells.
    queue: deque[int] = deque()
    for cell, (y, x) in enumerate(cells):
        if board[y][x] == ".":
            continue
        for edge in incident[cell]:
            if edge_state[edge] == UNKNOWN and not select_edge(edge, queue):
                raise ValueError("Invalid fixed tile")

    queue.extend(range(cell_count))
    if not propagate(queue):
        raise ValueError("Degree propagation failed")

    def choose_cell() -> tuple[int | None, int | None]:
        best_cell: int | None = None
        best_choice_count: int | None = None

        for cell in range(cell_count):
            if option_count[cell] == 0:
                continue

            needed = 2 - chosen_count[cell]
            if needed < 0 or needed > option_count[cell]:
                return cell, None

            choice_count = comb(option_count[cell], needed)
            if choice_count > 1 and (best_choice_count is None or choice_count < best_choice_count):
                best_cell = cell
                best_choice_count = choice_count
                if best_choice_count == 2:
                    break

        return best_cell, best_choice_count

    def search() -> bool:
        if total_chosen == cell_count:
            return True

        cell, choice_count = choose_cell()
        if cell is None or choice_count is None:
            return False

        candidates = [edge for edge in incident[cell] if edge_state[edge] == UNKNOWN]
        needed = 2 - chosen_count[cell]

        for combination in combinations(candidates, needed):
            checkpoint_state = checkpoint()
            branch_queue: deque[int] = deque()
            chosen = set(combination)
            valid = True

            for edge in chosen:
                if not select_edge(edge, branch_queue):
                    valid = False
                    break

            if valid:
                for edge in candidates:
                    if edge not in chosen and not forbid_edge(edge, branch_queue):
                        valid = False
                        break

            if valid and propagate(branch_queue) and (total_chosen == cell_count or search()):
                return True

            rollback(checkpoint_state)

        return False

    if not search():
        raise ValueError("No single-loop repair found")

    # Convert the selected edges back into tile characters.
    for cell, (y, x) in enumerate(cells):
        directions: set[int] = set()
        for edge in incident[cell]:
            if edge_state[edge] != SELECTED:
                continue

            a, b = edges[edge]
            other = b if a == cell else a
            oy, ox = cells[other]
            directions.add(DIRECTIONS.index((oy - y, ox - x)))

        board[y][x] = DIRECTION_TILE[frozenset(directions)]

    return calculate_prod_time(board)


def get_input() -> Grid:
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n")]
        map_ = [[c for c in line] for line in content]
        # Add a blocker around all tiles:
        map_ = [["#", *line, "#"] for line in map_]
        map_.append(["#"] * len(map_[0]))
        map_.insert(0, ["#"] * len(map_[0]))
    return map_


@profiler
def solve() -> None:
    content = get_input()
    print(f"Part 1: {part1(content)}")
    print(f"Part 2: {part2(content)}")


if __name__ == "__main__":
    solve()
