# Course Planner

Orders courses so that every prerequisite comes first, and reports the cycle when
no such order exists.

Mini project from CS314 Lecture 4 (graphs): *"Order courses so every prerequisite
comes first, and report impossible plans."* The lecture's milestones: read courses
and prerequisites into an adjacency list, run DFS and push each course to the
front when it finishes, report the cycle when DFS sees a gray vertex, print the
study order or group the courses by semester. The extension is a credit limit of
at most three courses per semester.

## Run it

```
python3 course_planner.py                            # three bundled catalogues + benchmark
python3 course_planner.py --file my_catalog.txt      # your own catalogue
python3 course_planner.py --file my_catalog.txt --limit 4
python3 -m unittest -v                               # unit tests
```

Python 3.8 or newer. Standard library only: nothing to install.

## Catalogue format

One course per line, `COURSE: PREREQ1, PREREQ2`. A course with no prerequisites
ends at the colon, `#` starts a comment, and prerequisites may be separated by
commas or spaces.

```
Prog101:
Math101:
DataStruct: Prog101
Algo: DataStruct, Math201
Math201: Math101
```

## What the program does

| file | what it is |
| --- | --- |
| `course_planner.py` | the graph, the DFS topological sort, cycle reporting, the semester plan, the demo and the benchmark |
| `catalogs/lecture_example.txt` | the five-course example from the lecture |
| `catalogs/cs_program.txt` | a 21-course computer science programme with several chains that meet |
| `catalogs/impossible.txt` | a catalogue whose prerequisites contain a cycle |
| `test_course_planner.py` | unit tests: order validity, cycle detection, semester rules, catalogue parsing |
| `sample_output.txt` | the full console output of one run |

## Results (one run, Python 3.10)

**The lecture example** (5 courses, 4 prerequisite edges):

```
Math101 -> Math201 -> Prog101 -> DataStruct -> Algo
semester 1: Math101, Prog101
semester 2: DataStruct, Math201
semester 3: Algo
```

**The 21-course programme** gets a valid order and an 8-semester plan with at
most 3 courses per semester, both checked automatically.

**The impossible catalogue** is reported as such, with the actual cycle:

```
IMPOSSIBLE PLAN: the prerequisites contain a cycle.
  cycle: CS301 -> CS401 -> CS301
```

**Benchmark** on random DAGs whose edges always point forward, so they are
acyclic by construction:

| courses | edges | time |
| --- | --- | --- |
| 1,000 | 1,984 | 0.64 ms |
| 5,000 | 10,080 | 3.83 ms |
| 10,000 | 20,062 | 8.30 ms |
| 50,000 | 100,266 | 57.68 ms |
| 100,000 | 200,143 | 151.20 ms |

Every order is verified before its row is printed: 100,000 courses in 151 ms, and
a planted three-course cycle is found at every size.

Full discussion in [REPORT.md](REPORT.md).
