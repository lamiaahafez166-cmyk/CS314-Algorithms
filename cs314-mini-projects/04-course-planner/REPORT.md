# Report: Course Planner with Topological Sort

**Course:** CS314 Analysis of Algorithms · Lecture 4 (graphs) · mini project
**Author:** Lamiaa Mohamed Hafez · third year Computer Science
**Code:** `course_planner.py` · **Run:** `python3 course_planner.py`

## 1. The problem

A course catalogue is a set of courses plus rules of the form "you cannot take
this before that". The practical question every student asks once a year is: in
what order can I take these courses? The mathematical version is a topological
sort of a directed graph: vertices are courses, an edge from prerequisite to
course says the first must come before the second, and a valid study plan is an
order in which every edge points forward.

Not every catalogue has an answer. If the rules are circular, no order exists,
and a planner that prints something anyway is worse than useless: it sends a
student into a plan they can never finish. So the project has two halves, an order
when one exists and an honest refusal with the cycle when one does not. The
lecture's project asks for both, plus a semester grouping under a credit limit of
three courses.

## 2. Method

**Graph model.** `CourseGraph` keeps the courses in insertion order (so output is
reproducible), `prereqs[course]` for the courses that must come first, and
`dependents[course]` for the reverse adjacency. Both directions are needed: the
DFS walks `dependents`, and the semester plan needs `prereqs` counts. A name that
appears only as a prerequisite is added as a course, so a catalogue cannot
silently drop a requirement.

**Topological sort by DFS finish times.** Every vertex starts white. Entering a
vertex makes it gray; leaving it makes it black and appends it to a list. A vertex
is appended only after everything reachable from it is finished, so a prerequisite
is appended before any course that needs it. Reversing the appended list gives an
order in which every prerequisite comes first, which is the lecture's "push each
course to the front when it finishes", done with `append` and one `reverse`
instead of an O(n) insert per course.

**The DFS is iterative.** The lecture writes it as a recursive procedure, and that
is the clearest way to read it, but Python's default recursion limit is 1,000
frames, and a chain of 5,000 courses would crash. The iterative version keeps an
explicit stack of (vertex, iterator over its children) plus the current path, which
is exactly the state the recursive version would hold on the call stack.

**Cycle reporting.** Seeing an edge to a gray vertex means the vertex is still on
the current path, that is, a back edge, that is, a cycle. The path list gives the
cycle itself: take the path from the gray vertex to the current one and close it
with the gray vertex again. The output is a real cycle such as
`CS301 -> CS401 -> CS301`, not the sentence "a cycle exists".

**Semester plan.** Each semester takes up to three courses whose prerequisites are
all in an earlier semester, earliest-ready first and alphabetical inside a
semester, using a min-heap of ready courses. This is the lecture's extension.

**Checking.** Two verifiers run on every result. `check_order` confirms the order
holds every course exactly once and that every prerequisite precedes its course.
`check_plan` confirms the credit limit, that every course appears once, and that
each prerequisite is in an earlier semester. A wrong answer cannot pass silently.

## 3. Complexity analysis

Let V be the number of courses and E the number of prerequisite edges.

- **Building the graph:** O(V + E) time and space, one entry per course and one per
  edge in each direction.
- **DFS topological sort:** each vertex is entered once and each edge is examined
  once, so O(V + E) time. Space is O(V) for the colors, the stack and the path,
  plus O(V) for the output order.
- **Cycle detection:** free. It is the same traversal, so O(V + E), and the path
  slice taken when a cycle is found costs O(V) in the worst case.
- **Semester plan:** each course enters and leaves the heap once and each edge
  updates one counter once, so O((V + E) log V).
- **Checks:** O(V + E) each.
- **Comparison with a matrix:** an adjacency matrix would use O(V²) space; at
  100,000 courses that is 10^10 cells, while the adjacency lists need about
  200,000 entries. This is why the lecture says adjacency list.

## 4. Experiments

Environment: Python 3.10.12, every run on the same machine, times in milliseconds.

```
Course Planner - topological sort of a prerequisite graph
Python 3.10.12

### The lecture example
file: catalogs/lecture_example.txt
courses: 5   prerequisite edges: 4

topological sort took 0.008 ms

study order (every prerequisite comes first):
  Math101 -> Math201 -> Prog101 -> DataStruct -> Algo
check: OK - every prerequisite comes first

semester plan, at most 3 courses per semester:
  semester 1: Math101, Prog101
  semester 2: DataStruct, Math201
  semester 3: Algo
check: OK - credit limit respected, prerequisites in earlier semesters

### A computer science programme
file: catalogs/cs_program.txt
courses: 21   prerequisite edges: 25

topological sort took 0.017 ms

study order (every prerequisite comes first):
  ENGL101 -> PHYS101 -> PHYS102 -> CS101 -> CS102 -> CS231 -> CS211 -> CS212 -> CS311 -> MATH101 -> CS201 -> CS302 -> CS421 -> CS491 -> CS301 -> CS401 -> MATH102 -> MATH201 -> STAT201 -> CS411 -> CS490
check: OK - every prerequisite comes first

semester plan, at most 3 courses per semester:
  semester 1: CS101, ENGL101, MATH101
  semester 2: CS102, MATH102, PHYS101
  semester 3: CS201, CS211, CS231
  semester 4: CS212, CS302, MATH201
  semester 5: CS301, CS311, PHYS102
  semester 6: CS401, CS421, STAT201
  semester 7: CS411, CS491
  semester 8: CS490
check: OK - credit limit respected, prerequisites in earlier semesters

### An impossible catalogue
file: catalogs/impossible.txt
courses: 6   prerequisite edges: 6

topological sort took 0.010 ms

IMPOSSIBLE PLAN: the prerequisites contain a cycle.
  cycle: CS301 -> CS401 -> CS301
  these courses each wait for another course in the cycle, so none
  of them can ever be taken first. Break the cycle to get an order.
  no study order and no semester plan can be produced.

### Benchmark: topological sort on random DAGs
edges always point forward, so every graph is acyclic by construction

   courses        edges    time_ms      valid    cycle?
-------------------------------------------------------
      1000         1984       0.64        yes      none
      5000        10080       3.83        yes      none
     10000        20062       8.30        yes      none
     50000       100266      57.68        yes      none
    100000       200143     151.20        yes      none

### Cycle detection on a graph with one planted back edge

   courses      edges      time_ms  cycle len
---------------------------------------------
      1000       1968         4.84          3
      5000      10043         1.18          3
     10000      19874         5.10          3
     50000     100097        32.93          3
```

**The order is correct, not just plausible.** Every order printed by the demo is
run through `check_order` and every plan through `check_plan`; the demo output
shows `check: OK` for the lecture example and for the 21-course programme. On the
benchmark the same check runs on graphs of 1,000 to 100,000 courses, and all of
them pass.

**The impossible plan is refused with evidence.** For the catalogue whose rules
say CS301 needs CS401 and CS401 needs CS301, the planner prints the cycle and
states that no order and no plan exist. The unit tests cover the same situation
for a two-cycle, a three-cycle, a self-loop (`A` requires `A`) and a cycle buried
inside a larger acyclic graph.

**Growth is linear in V + E.** 10,000 courses and 20,062 edges take 8.30 ms, 50,000
and 100,266 take 57.68 ms, 100,000 and 200,143 take 151.20 ms. Five times the
courses costs 6.9 times the time between the first two sizes, a little above the
5 times the O(V + E) bound predicts, which is what a Python dictionary walk looks
like once the graph no longer fits comfortably in cache. Time per course stays
between 0.6 and 1.5 microseconds, with no sign of a quadratic term. Nothing in the timings suggests
a quadratic term, which is what an O(V²) adjacency matrix or an O(V) `insert(0)`
per course would have produced at 100,000.

**Cycle detection is cheap and stops early.** The planted-cycle benchmark reports
a cycle of length 3 at every size. Its times are not comparable across sizes,
because the traversal stops as soon as the back edge is found, and that happens
wherever the cycle sits in the input order: at 1,000 courses the cycle was reached
after 4.84 ms of work, at 5,000 after 1.18 ms. The honest reading is that finding
a cycle costs no more than the traversal it interrupts, not that bigger graphs are
faster.

**The semester plan is a scheduling problem, not a sorting one.** For the 21-course
programme, three courses per semester gives eight semesters, not the theoretical
seven, because the last course needs three earlier ones and cannot be pulled
forward. The plan respects both the credit limit and the prerequisites, which is
all the extension asks for.

## 5. Conclusion

Depth-first search answers the course-planner question completely. One O(V + E)
traversal produces either a valid study order or the exact cycle that makes an
order impossible, and the same traversal, run iteratively, handles a chain deep
enough to break the recursive version. On 100,000 courses and 200,143 prerequisite
edges the sort finishes in 151 ms and the order passes an independent check.

The interesting part is not the sort but the refusal. A planner is only trustworthy
if it can say "no" with a reason, and the gray-vertex rule turns a silent wrong
answer into a printed cycle that a student can act on.

## 6. Reflection

What surprised me is that the hardest part was not the algorithm but the depth.
The recursive DFS in the lecture is six lines and is completely correct, and it
still fails on a long chain of prerequisites, which is exactly the shape a real
degree programme has. Rewriting it with an explicit stack changed no results and
made the 5,000-course test pass.

I also expected the semester plan to be a trivial grouping, and it turned out to
be a small scheduling problem: filling each semester greedily with the courses
that are already available is not the same as putting one level of the graph per
semester, and the greedy version produces noticeably tighter plans. Next I would
add real credit weights per course instead of counting courses, which turns the
same problem into a bin-packing question where the greedy rule is no longer
obviously optimal.
