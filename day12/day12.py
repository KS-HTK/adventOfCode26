import os
from collections import defaultdict, deque
from heapq import heappop, heappush
from time import perf_counter

SIDES = ("L", "R", "T", "B")
INF = 10**30


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


class Room:
    def __init__(self, name, recursiv, mundane):
        self.name = name
        self.recursiv = recursiv.split("\n")
        self.mundane = [[x == "." for x in l] for l in mundane.split("\n")]
        self.size = len(self.mundane)
        center = self.size // 2
        self.door = {
            "L": (center, 0),
            "R": (center, self.size - 1),
            "T": (0, center),
            "B": (self.size - 1, center),
        }
        self.summary = self._level0_summary()

    def _level0_summary(self):
        size = self.size
        component = [[-1] * size for _ in range(size)]
        component_id = 0

        for row in range(size):
            for col in range(size):
                if not self.mundane[row][col] or component[row][col] >= 0:
                    continue
                component[row][col] = component_id
                queue = deque([(row, col)])
                while queue:
                    r, c = queue.popleft()
                    for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                        if 0 <= nr < size and 0 <= nc < size and self.mundane[nr][nc] and component[nr][nc] < 0:
                            component[nr][nc] = component_id
                            queue.append((nr, nc))
                component_id += 1

        doors_by_component = defaultdict(list)
        for side in SIDES:
            row, col = self.door[side]
            if self.mundane[row][col]:
                doors_by_component[component[row][col]].append((side, 0))

        summary = []
        for terminals in doors_by_component.values():
            if len(terminals) < 2:
                # Entering this component can only lead to a dead end.
                continue

            distances = {}
            for start in terminals:
                start_row, start_col = self.door[start[0]]
                dist = [[-1] * size for _ in range(size)]
                dist[start_row][start_col] = 0
                queue = deque([(start_row, start_col)])
                while queue:
                    r, c = queue.popleft()
                    for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                        if 0 <= nr < size and 0 <= nc < size and self.mundane[nr][nc] and dist[nr][nc] < 0:
                            dist[nr][nc] = dist[r][c] + 1
                            queue.append((nr, nc))

                for target in terminals:
                    target_row, target_col = self.door[target[0]]
                    distances[(start, target)] = dist[target_row][target_col]

            summary.append((terminals, distances))

        return summary


def build_level(rooms, child_summaries, child_span):
    size = next(iter(rooms.values())).size
    level_summaries = {}

    for root, room in rooms.items():
        layout = room.recursiv
        term_to_id = {}
        id_info = []
        edges = defaultdict(dict)

        def terminal_id(cell, terminal, id_info, term_to_id):
            key = (cell, terminal)
            node = term_to_id.get(key)
            if node is None:
                node = len(id_info)
                term_to_id[key] = node
                id_info.append(key)
            return node

        for row in range(size):
            for col in range(size):
                cell = (row, col)
                room_type = layout[row][col]
                for terminals, distances in child_summaries[room_type]:
                    ids = [terminal_id(cell, terminal, id_info, term_to_id) for terminal in terminals]
                    for a in range(len(terminals)):
                        for b in range(a + 1, len(terminals)):
                            weight = distances[(terminals[a], terminals[b])]
                            u, v = ids[a], ids[b]
                            if weight < edges[u].get(v, INF):
                                edges[u][v] = weight
                                edges[v][u] = weight

        terminals_by_cell_side = defaultdict(dict)
        for (cell, terminal), node in term_to_id.items():
            side, index = terminal
            terminals_by_cell_side[(cell, side)][index] = node

        for row in range(size):
            for col in range(size):
                cell = (row, col)

                if col + 1 < size:
                    right_terminals = terminals_by_cell_side.get((cell, "R"), {})
                    left_terminals = terminals_by_cell_side.get(((row, col + 1), "L"), {})
                    for index, u in right_terminals.items():
                        v = left_terminals.get(index)
                        if v is not None and 1 < edges[u].get(v, INF):
                            edges[u][v] = 1
                            edges[v][u] = 1

                if row + 1 < size:
                    bottom_terminals = terminals_by_cell_side.get((cell, "B"), {})
                    top_terminals = terminals_by_cell_side.get(((row + 1, col), "T"), {})
                    for index, u in bottom_terminals.items():
                        v = top_terminals.get(index)
                        if v is not None and 1 < edges[u].get(v, INF):
                            edges[u][v] = 1
                            edges[v][u] = 1

        adjacency = defaultdict(list)
        for u, neighbours in edges.items():
            for v, weight in neighbours.items():
                adjacency[u].append((v, weight))

        component = [-1] * len(id_info)
        components = []
        for start in range(len(id_info)):
            if component[start] >= 0:
                continue
            component_id = len(components)
            component[start] = component_id
            stack = [start]
            nodes = []
            while stack:
                node = stack.pop()
                nodes.append(node)
                for neighbour, _ in adjacency[node]:
                    if component[neighbour] < 0:
                        component[neighbour] = component_id
                        stack.append(neighbour)
            components.append(nodes)

        parent_terminals = []
        for node, (cell, terminal) in enumerate(id_info):
            row, col = cell
            side, index = terminal
            if side == "L" and col == 0 or side == "R" and col == size - 1:
                parent_terminals.append((node, side, row * child_span + index))
            elif side == "T" and row == 0 or side == "B" and row == size - 1:
                parent_terminals.append((node, side, col * child_span + index))

        parent_by_component = defaultdict(list)
        for node, side, index in parent_terminals:
            parent_by_component[component[node]].append((node, side, index))

        summary = []
        for terminals in parent_by_component.values():
            if len(terminals) < 2:
                continue

            nodes = [node for node, _, _ in terminals]
            names = [(side, index) for _, side, index in terminals]
            all_distances = {}

            for source in nodes:
                dist = {source: 0}
                queue = [(0, source)]
                while queue:
                    current_dist, node = heappop(queue)
                    if current_dist != dist[node]:
                        continue
                    for neighbour, weight in adjacency[node]:
                        new_dist = current_dist + weight
                        if new_dist < dist.get(neighbour, INF):
                            dist[neighbour] = new_dist
                            heappush(queue, (new_dist, neighbour))
                all_distances[source] = dist

            distances = {}
            for a, start in enumerate(names):
                for b, target in enumerate(names):
                    distances[(start, target)] = all_distances[nodes[a]][nodes[b]]

            summary.append((names, distances))

        level_summaries[root] = summary

    return level_summaries


def build_summaries(rooms, levels):
    size = next(iter(rooms.values())).size
    summaries = {name: room.summary for name, room in rooms.items()}

    for level in range(1, levels + 1):
        child_span = size ** (level - 1)
        summaries = build_level(rooms, summaries, child_span)

    return summaries


# Part 1:
def part1(rooms) -> int:
    # Level 9 is the initial T layout plus eight recursive expansions.
    summaries = build_summaries(rooms, 9)
    best: int | None = None

    for terminals, distances in summaries["T"]:
        lefts = [terminal for terminal in terminals if terminal[0] == "L"]
        rights = [terminal for terminal in terminals if terminal[0] == "R"]
        for left in lefts:
            for right in rights:
                distance = distances[(left, right)]
                if best is None or distance < best:
                    best = distance

    return best if best is not None else -1


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n\n\n")]
        rooms = parse_rooms(content)
    return rooms


def parse_rooms(rooms):
    roomdict = {}
    for room in rooms:
        nameline, recursiv, mundane = room.split("\n\n")
        name = nameline[6]
        r = Room(name, recursiv, mundane)
        roomdict[name] = r
    return roomdict


@profiler
def solve():
    rooms = get_input()
    print(f"Part 1: {part1(rooms)}")


if __name__ == "__main__":
    solve()
