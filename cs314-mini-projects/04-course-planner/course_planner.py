"""Course Planner: topological order of a prerequisite graph (CS314 Lecture 4).

Reads a catalogue of courses and prerequisites, orders the courses so that every
prerequisite comes before the course that needs it, and reports the cycle when no
such order exists.

Run:  python3 course_planner.py
      python3 course_planner.py --file catalogs/cs_program.txt --limit 4
      python3 course_planner.py --benchmark
"""

import argparse
import heapq
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG_DIR = os.path.join(HERE, "catalogs")

WHITE, GRAY, BLACK = 0, 1, 2


class CourseGraph(object):
    """Directed graph of prerequisites.

    An edge prereq -> course means "prereq must be finished before course".
    Courses are kept in insertion order so the output is reproducible.
    """

    def __init__(self):
        self.courses = []
        self._index = {}
        self.prereqs = {}       # course -> list of courses that must come first
        self.dependents = {}    # course -> list of courses that need it

    def add_course(self, name):
        if name not in self._index:
            self._index[name] = len(self.courses)
            self.courses.append(name)
            self.prereqs[name] = []
            self.dependents[name] = []
        return name

    def add_prerequisite(self, course, prereq):
        """Record that `prereq` must be taken before `course`."""
        self.add_course(course)
        self.add_course(prereq)
        if prereq == course:
            # A course that requires itself is a cycle of length one; keep the
            # edge so the cycle report can name it.
            self.prereqs[course].append(prereq)
            self.dependents[prereq].append(course)
            return
        if prereq not in self.prereqs[course]:
            self.prereqs[course].append(prereq)
            self.dependents[prereq].append(course)

    def __len__(self):
        return len(self.courses)

    def edge_count(self):
        return sum(len(v) for v in self.prereqs.values())

    # ------------------------------------------------------------------ DFS
    def topological_order(self):
        """Topological sort by DFS finish times.

        Returns (order, None) for a DAG, or (None, cycle) when a back edge to a
        gray vertex is found; `cycle` is the actual cycle, e.g.
        ['A', 'B', 'C', 'A'].

        The DFS is iterative because a 100,000-course chain would overflow
        Python's recursion limit. Finishing a course appends it to `order`, and
        the list is reversed at the end: that is the same sequence as pushing
        each finished course to the front, without the O(n^2) cost of
        list.insert(0, ...).
        """
        color = dict.fromkeys(self.courses, WHITE)
        order = []
        for start in self.courses:
            if color[start] != WHITE:
                continue
            color[start] = GRAY
            stack = [(start, iter(self.dependents[start]))]
            path = [start]
            while stack:
                node, children = stack[-1]
                moved = False
                for child in children:
                    if color[child] == WHITE:
                        color[child] = GRAY
                        stack.append((child, iter(self.dependents[child])))
                        path.append(child)
                        moved = True
                        break
                    if color[child] == GRAY:
                        # Back edge: the cycle runs from `child` down the
                        # current path to `node`, then closes on `child`.
                        start_of_cycle = path.index(child)
                        return None, path[start_of_cycle:] + [child]
                if not moved:
                    color[node] = BLACK
                    order.append(node)
                    stack.pop()
                    path.pop()
        order.reverse()
        return order, None

    # -------------------------------------------------------- semester plan
    def course_levels(self, order):
        """Level 1 = no prerequisites; level of a course = 1 + deepest prereq."""
        level = {}
        for course in order:
            deepest = 0
            for prereq in self.prereqs[course]:
                deepest = max(deepest, level[prereq])
            level[course] = deepest + 1
        return level

    def semester_plan(self, order, max_per_semester=3):
        """Group the courses into semesters.

        Each semester takes up to `max_per_semester` courses whose
        prerequisites are all in an earlier semester, earliest-ready first and
        alphabetical inside a semester. This is the lecture's extension: a
        credit limit of at most three courses per semester, on top of the
        prerequisite order.
        """
        waiting = {course: len(self.prereqs[course]) for course in self.courses}
        ready = [course for course in self.courses if waiting[course] == 0]
        heapq.heapify(ready)
        semesters = []
        scheduled = 0
        total = len(self.courses)
        while scheduled < total:
            batch = []
            while ready and len(batch) < max_per_semester:
                batch.append(heapq.heappop(ready))
            if not batch:
                raise ValueError("the prerequisites contain a cycle")
            semesters.append(sorted(batch))
            for course in batch:
                scheduled += 1
                for dependent in self.dependents[course]:
                    waiting[dependent] -= 1
                    if waiting[dependent] == 0:
                        heapq.heappush(ready, dependent)
        return semesters

    def check_order(self, order):
        """Every course exactly once, and every prerequisite before its course."""
        if sorted(order) != sorted(self.courses):
            return False, "the order does not contain every course exactly once"
        position = {course: i for i, course in enumerate(order)}
        for course in self.courses:
            for prereq in self.prereqs[course]:
                if position[prereq] >= position[course]:
                    return False, "%s comes after %s" % (prereq, course)
        return True, "every prerequisite comes first"

    def check_plan(self, semesters, max_per_semester=3):
        """Semester plan rules: credit limit, every course once, prerequisites
        in an earlier semester."""
        where = {}
        for number, semester in enumerate(semesters, 1):
            if len(semester) > max_per_semester:
                return False, "semester %d has %d courses (limit %d)" % (
                    number, len(semester), max_per_semester)
            for course in semester:
                if course in where:
                    return False, "%s appears twice" % course
                where[course] = number
        if len(where) != len(self.courses):
            return False, "the plan does not contain every course"
        for course in self.courses:
            for prereq in self.prereqs[course]:
                if where[prereq] >= where[course]:
                    return False, "%s is not taken before %s" % (prereq, course)
        return True, "credit limit respected, prerequisites in earlier semesters"


def load_catalog(path):
    """Read a catalogue.

    Format, one course per line:
        COURSE: PREREQ1, PREREQ2
    A course with no prerequisites ends at the colon. Lines starting with # are
    comments. Prerequisites may be separated by commas or spaces. A name used
    only as a prerequisite is added as a course of its own.
    """
    graph = CourseGraph()
    with open(path, encoding="utf-8") as fh:
        for line_number, raw in enumerate(fh, 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            if ":" not in line:
                raise ValueError("%s:%d: expected 'COURSE: PREREQS'" % (path, line_number))
            course, _, rest = line.partition(":")
            course = course.strip()
            if not course:
                raise ValueError("%s:%d: empty course name" % (path, line_number))
            graph.add_course(course)
            for prereq in rest.replace(",", " ").split():
                graph.add_prerequisite(course, prereq)
    return graph


# --------------------------------------------------------------------- demo
def report_catalog(title, path, limit):
    print("### %s" % title)
    print("file: %s" % os.path.relpath(path, HERE))
    graph = load_catalog(path)
    print("courses: %d   prerequisite edges: %d" % (len(graph), graph.edge_count()))
    print("")
    start = time.perf_counter()
    order, cycle = graph.topological_order()
    elapsed = (time.perf_counter() - start) * 1000.0
    print("topological sort took %.3f ms" % elapsed)
    print("")
    if cycle is None:
        print("study order (every prerequisite comes first):")
        print("  " + " -> ".join(order))
        ok, message = graph.check_order(order)
        print("check: %s" % ("OK - " + message if ok else "FAILED - " + message))
        print("")
        print("semester plan, at most %d courses per semester:" % limit)
        semesters = graph.semester_plan(order, limit)
        for number, semester in enumerate(semesters, 1):
            print("  semester %d: %s" % (number, ", ".join(semester)))
        ok, message = graph.check_plan(semesters, limit)
        print("check: %s" % ("OK - " + message if ok else "FAILED - " + message))
    else:
        print("IMPOSSIBLE PLAN: the prerequisites contain a cycle.")
        print("  cycle: %s" % " -> ".join(cycle))
        print("  these courses each wait for another course in the cycle, so none")
        print("  of them can ever be taken first. Break the cycle to get an order.")
        print("  no study order and no semester plan can be produced.")
    print("")


def demo(limit=3):
    print("Course Planner - topological sort of a prerequisite graph")
    print("Python %s" % sys.version.split()[0])
    print("")
    report_catalog("The lecture example", os.path.join(CATALOG_DIR, "lecture_example.txt"), limit)
    report_catalog("A computer science programme", os.path.join(CATALOG_DIR, "cs_program.txt"), limit)
    report_catalog("An impossible catalogue", os.path.join(CATALOG_DIR, "impossible.txt"), limit)


# ---------------------------------------------------------------- benchmark
def random_dag(n_courses, avg_prereqs=2, seed=11):
    """A random DAG: edges always point from a lower index to a higher one, so
    a cycle is impossible by construction."""
    rnd = random.Random(seed)
    graph = CourseGraph()
    for i in range(n_courses):
        graph.add_course("C%06d" % i)
    for i in range(n_courses):
        for _ in range(rnd.randrange(0, 2 * avg_prereqs + 1)):
            j = rnd.randrange(0, i) if i else None
            if j is None:
                break
            graph.add_prerequisite("C%06d" % i, "C%06d" % j)
    return graph


def planted_cycle(n_courses, seed=12):
    """A random DAG with one guaranteed cycle of three courses.

    The DAG is built first, then a -> m -> b is added (m needs a, b needs m)
    and a needs b closes the loop, so a, m and b can never be ordered.
    """
    graph = random_dag(n_courses, seed=seed)
    rnd = random.Random(seed + 1)
    a = rnd.randrange(0, n_courses // 3)
    m = rnd.randrange(n_courses // 3, 2 * n_courses // 3)
    b = rnd.randrange(2 * n_courses // 3, n_courses)
    name = lambda i: "C%06d" % i
    graph.add_prerequisite(name(m), name(a))
    graph.add_prerequisite(name(b), name(m))
    graph.add_prerequisite(name(a), name(b))   # closes the cycle
    return graph


def benchmark():
    print("### Benchmark: topological sort on random DAGs")
    print("edges always point forward, so every graph is acyclic by construction")
    print("")
    header = "%10s %12s %10s %10s %9s" % ("courses", "edges", "time_ms", "valid", "cycle?")
    print(header)
    print("-" * len(header))
    for n in (1000, 5000, 10000, 50000, 100000):
        graph = random_dag(n)
        start = time.perf_counter()
        order, cycle = graph.topological_order()
        elapsed = (time.perf_counter() - start) * 1000.0
        ok, _ = graph.check_order(order)
        print("%10d %12d %10.2f %10s %9s" % (
            n, graph.edge_count(), elapsed, "yes" if ok else "NO",
            "none" if cycle is None else "found"))
    print("")
    print("### Cycle detection on a graph with one planted back edge")
    print("")
    header = "%10s %10s %12s %10s" % ("courses", "edges", "time_ms", "cycle len")
    print(header)
    print("-" * len(header))
    for n in (1000, 5000, 10000, 50000):
        graph = planted_cycle(n)
        start = time.perf_counter()
        order, cycle = graph.topological_order()
        elapsed = (time.perf_counter() - start) * 1000.0
        print("%10d %10d %12.2f %10s" % (
            n, graph.edge_count(), elapsed,
            "none" if cycle is None else str(len(cycle) - 1)))
    print("")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Course Planner: topological sort")
    parser.add_argument("--file", help="a catalogue file to plan instead of the bundled ones")
    parser.add_argument("--limit", type=int, default=3,
                        help="maximum courses per semester (default 3)")
    parser.add_argument("--benchmark", action="store_true", help="only run the benchmark")
    args = parser.parse_args(argv)

    if args.file:
        report_catalog("Your catalogue", args.file, args.limit)
    elif not args.benchmark:
        demo(args.limit)

    if args.benchmark or not args.file:
        benchmark()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
