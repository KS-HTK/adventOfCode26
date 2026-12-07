import os
from collections import defaultdict, deque
from time import perf_counter


def profiler(method):
    def profiler_method(*arg, **kw):
        t = perf_counter()
        ret = method(*arg, **kw)
        print(f"{method.__name__} method took : {perf_counter() - t:.4f} sec")
        return ret

    return profiler_method


def parse_content(
    content: list[str],
) -> tuple[dict[str, tuple[int, int]], dict[str, list[tuple[str, str, str] | tuple[str, str, int, int]]]]:
    known = {}
    inst = defaultdict(list)  # goal, (command, args)
    for line in content:
        if "is at" in line:
            a, b = line.split(" is at ")
            x, y = b.split(",")
            known[a] = (int(x), int(y))
        elif "is between" in line:
            a, b = line.split(" is between ")
            c, d = b.split(" and ")
            inst[a].append(("between", c, d))
        else:
            a, _, b, _, c = line.split(" ")
            x, y = b.split(",")
            inst[a].append(("from", c, int(x), int(y)))

    return known, inst


from sympy import SparseMatrix


class LocationSolver:
    def __init__(self, known, inst):
        self.known = dict(known)
        self.equations = []
        self.dependent = defaultdict(list)

        for target, instructions in inst.items():
            for command, *args in instructions:
                coefficients = defaultdict(int)
                coefficients[target] += 1

                if command == "from":
                    source, dx, dy = args
                    coefficients[source] -= 1
                    rhs = (dx, dy)

                elif command == "between":
                    left, right = args
                    coefficients[target] += 1
                    coefficients[left] -= 1
                    coefficients[right] -= 1
                    rhs = (0, 0)

                else:
                    raise ValueError(f"Unknown instruction: {command}")

                coefficients = {name: coefficient for name, coefficient in coefficients.items() if coefficient}

                equation_id = len(self.equations)
                self.equations.append((coefficients, rhs))

                for name in coefficients:
                    self.dependent[name].append(equation_id)

        self.queue = deque(range(len(self.equations)))

    def reduce_equation(self, equation_id):
        coefficients, (rx, ry) = self.equations[equation_id]
        unknown = {}

        for name, coefficient in coefficients.items():
            if name in self.known:
                x, y = self.known[name]
                rx -= coefficient * x
                ry -= coefficient * y
            else:
                unknown[name] = coefficient

        return unknown, rx, ry

    def add_known(self, name, x, y):
        if name in self.known:
            if self.known[name] != (x, y):
                raise ValueError(f"Conflicting coordinates for {name}")
            return

        self.known[name] = (x, y)
        self.queue.extend(self.dependent[name])

    def propagate(self):
        """Solve every equation that has at most one unknown."""
        while self.queue:
            equation_id = self.queue.popleft()
            unknown, rx, ry = self.reduce_equation(equation_id)

            if not unknown:
                continue

            if len(unknown) != 1:
                continue

            name, coefficient = next(iter(unknown.items()))
            self.add_known(name, rx // coefficient, ry // coefficient)

    def solve_system(self, target):
        names = {target}
        pending = deque([target])
        selected = set()

        while pending:
            name = pending.popleft()
            for equation_id in self.dependent[name]:
                if equation_id in selected:
                    continue
                selected.add(equation_id)
                coefficients, _ = self.equations[equation_id]
                for related in coefficients:
                    if related not in self.known and related not in names:
                        names.add(related)
                        pending.append(related)

        names = sorted(names)
        columns = {name: index for index, name in enumerate(names)}
        n = len(names)
        entries = {}

        for row, equation_id in enumerate(sorted(selected)):
            unknown, rx, ry = self.reduce_equation(equation_id)
            for name, coefficient in unknown.items():
                entries[row, columns[name]] = coefficient
            if rx:
                entries[row, n] = rx
            if ry:
                entries[row, n + 1] = ry

        # Both coordinate dimensions share the same coefficient matrix.
        matrix = SparseMatrix(len(selected), n + 2, entries)
        reduced, pivots = matrix.rref()
        row = pivots.index(columns[target])
        x, y = reduced[row, n], reduced[row, n + 1]
        self.add_known(target, int(x), int(y))

    def solve(self, target):
        self.propagate()

        if target not in self.known:
            self.solve_system(target)

        return ",".join(map(str, self.known[target]))


def get_input():
    with open(os.path.dirname(os.path.realpath(__file__)) + "/input", "r", encoding="utf-8") as f:
        content = [s.strip() for s in f.read().rstrip().split("\n")]
    return content


@profiler
def solve():
    content = get_input()
    known, inst = parse_content(content)

    solver = LocationSolver(known, inst)

    print(f"Part 1: {solver.solve('SHOVEL')}")
    print(f"Part 2: {solver.solve('X')}")


if __name__ == "__main__":
    solve()
