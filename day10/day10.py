import heapq
import os
from collections import deque
from time import perf_counter

type Position = tuple[int, int]
type Grid = list[str]
type Automaton = tuple[list[list[int]], int, list[int], int]

DIRECTIONS: list[Position] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
INF = 10**18


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


def parse_regions(content: list[str]) -> list[Grid]:
    regions: list[Grid] = []
    current: Grid = []

    for line in content:
        if line:
            current.append(line)
        elif current:
            regions.append(current)
            current = []

    if current:
        regions.append(current)

    return regions


def find_tiles(grid: Grid) -> tuple[list[Position], list[Position]]:
    robots: list[Position] = []
    shelters: list[Position] = []

    for y, row in enumerate(grid):
        for x, tile in enumerate(row):
            if tile == "@":
                robots.append((y, x))
            elif tile == "S":
                shelters.append((y, x))

    return robots, shelters


def distances_to_shelters(grid: Grid, start: Position, shelters: list[Position]) -> list[int]:
    height, width = len(grid), len(grid[0])
    distances = [-1] * (height * width)
    start_y, start_x = start
    distances[start_y * width + start_x] = 0

    pending: deque[Position] = deque([start])
    while pending:
        y, x = pending.popleft()
        distance = distances[y * width + x] + 1

        for dy, dx in DIRECTIONS:
            ny, nx = y + dy, x + dx
            if not (0 <= ny < height and 0 <= nx < width):
                continue
            if grid[ny][nx] == "#":
                continue

            index = ny * width + nx
            if distances[index] != -1:
                continue

            distances[index] = distance
            pending.append((ny, nx))

    return [distances[y * width + x] if distances[y * width + x] != -1 else INF for y, x in shelters]


def min_assignment(cost: list[list[int]]) -> int:
    robot_count = len(cost)
    shelter_count = len(cost[0]) if cost else 0
    if robot_count != shelter_count:
        raise ValueError("Each region must contain the same number of robots and shelters")

    dp = [INF] * (1 << shelter_count)
    dp[0] = 0

    for mask in range(1 << shelter_count):
        robot = mask.bit_count()
        if robot == robot_count:
            continue

        for shelter in range(shelter_count):
            if mask & (1 << shelter):
                continue

            next_mask = mask | (1 << shelter)
            candidate = dp[mask] + cost[robot][shelter]
            dp[next_mask] = min(dp[next_mask], candidate)

    return dp[-1]


def build_automaton(grid: Grid, start: Position) -> Automaton:
    height, width = len(grid), len(grid[0])
    positions: dict[Position, int] = {start: 0}
    cells: list[Position] = [start]
    shelter: Position | None = start if grid[start[0]][start[1]] == "S" else None

    pending: deque[Position] = deque([start])
    while pending:
        y, x = pending.popleft()
        if grid[y][x] == "S":
            shelter = (y, x)

        for dy, dx in DIRECTIONS:
            ny, nx = y + dy, x + dx
            if not (0 <= ny < height and 0 <= nx < width):
                continue
            if grid[ny][nx] == "#" or (ny, nx) in positions:
                continue

            positions[(ny, nx)] = len(cells)
            cells.append((ny, nx))
            pending.append((ny, nx))

    if shelter is None:
        raise ValueError("Each robot must have a reachable shelter")

    transitions: list[list[int]] = []
    for y, x in cells:
        transitions.append([positions.get((y + dy, x + dx), positions[(y, x)]) for dy, dx in DIRECTIONS])

    reverse: list[list[int]] = [[] for _ in cells]
    for source, targets in enumerate(transitions):
        for target in targets:
            if target != source:
                reverse[target].append(source)

    target = positions[shelter]
    distances = [-1] * len(cells)
    distances[target] = 0
    pending = deque([target])
    while pending:
        cell = pending.popleft()
        for neighbor in reverse[cell]:
            if distances[neighbor] != -1:
                continue
            distances[neighbor] = distances[cell] + 1
            pending.append(neighbor)

    return transitions, target, distances, len(cells)


def minimum_broadcast_instructions(grid: Grid, robots: list[Position]) -> int:
    automata = [build_automaton(grid, robot) for robot in robots]
    robot_count = len(automata)

    bases = [automaton[3] for automaton in automata]
    prefix = [1]
    for base in bases:
        prefix.append(prefix[-1] * base)

    def encode(values: list[int]) -> int:
        state = 0
        for value, multiplier in zip(values, prefix):
            state += value * multiplier
        return state

    def decode(state: int) -> list[int]:
        values: list[int] = []
        for base in bases:
            values.append(state % base)
            state //= base
        return values

    start_values = [0] * robot_count
    target_values = [automaton[1] for automaton in automata]
    start = encode(start_values)
    target = encode(target_values)

    def heuristic(values: list[int]) -> int:
        return max(automaton[2][value] for automaton, value in zip(automata, values))

    pending: list[tuple[int, int, int]] = [(heuristic(start_values), 0, start)]
    best = {start: 0}

    while pending:
        _, cost, state = heapq.heappop(pending)
        if best.get(state) != cost:
            continue
        if state == target:
            return cost

        values = decode(state)
        for direction in range(len(DIRECTIONS)):
            next_values: list[int] = []
            next_state = state
            for i, automaton in enumerate(automata):
                next_value = automaton[0][values[i]][direction]
                next_values.append(next_value)
                next_state += (next_value - values[i]) * prefix[i]

            next_cost = cost + 1
            if next_cost >= best.get(next_state, INF):
                continue

            best[next_state] = next_cost
            heapq.heappush(pending, (next_cost + heuristic(next_values), next_cost, next_state))

    raise ValueError("No broadcast sequence reaches all shelters")


def get_regions(content) -> list[Grid]:
    if content and isinstance(content[0], str):
        return parse_regions(content)

    return content


# Part 1 and 2:
def part(content) -> int:
    regions = get_regions(content)

    result1 = 1
    result2 = 1
    for grid in regions:
        robots, shelters = find_tiles(grid)
        cost = [distances_to_shelters(grid, robot, shelters) for robot in robots]
        result1 *= min_assignment(cost)
        result2 *= minimum_broadcast_instructions(grid, robots)

    return result1, result2


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n\n")]
        maps = [[s.strip() for s in l.split("\n")] for l in content]
    return maps


@profiler
def solve():
    res1, res2 = part(get_input())
    print(f"Part 1: {res1}")
    print(f"Part 2: {res2}")


if __name__ == "__main__":
    solve()
