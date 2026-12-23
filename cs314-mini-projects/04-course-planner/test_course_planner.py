"""Unit tests for course_planner.py.  Run: python3 -m unittest -v"""

import os
import tempfile
import unittest

from course_planner import CourseGraph, load_catalog, planted_cycle, random_dag


def build(edges):
    graph = CourseGraph()
    for course, prereq in edges:
        graph.add_prerequisite(course, prereq)
    return graph


class TestTopologicalOrder(unittest.TestCase):
    def test_lecture_example(self):
        graph = build([("DataStruct", "Prog101"), ("Algo", "DataStruct"),
                       ("Math201", "Math101"), ("Algo", "Math201")])
        order, cycle = graph.topological_order()
        self.assertIsNone(cycle)
        self.assertEqual(sorted(order), sorted(graph.courses))
        ok, message = graph.check_order(order)
        self.assertTrue(ok, message)
        # The lecture's own order is also valid; both satisfy the same rules.
        lecture_order = ["Math101", "Prog101", "Math201", "DataStruct", "Algo"]
        self.assertTrue(graph.check_order(lecture_order)[0])

    def test_chain_is_in_order(self):
        graph = build([("B", "A"), ("C", "B"), ("D", "C")])
        order, _ = graph.topological_order()
        self.assertEqual(order, ["A", "B", "C", "D"])

    def test_diamond(self):
        graph = build([("B", "A"), ("C", "A"), ("D", "B"), ("D", "C")])
        order, cycle = graph.topological_order()
        self.assertIsNone(cycle)
        self.assertTrue(graph.check_order(order)[0])

    def test_disconnected_components_all_appear(self):
        graph = build([("B", "A"), ("D", "C")])
        graph.add_course("E")
        order, _ = graph.topological_order()
        self.assertEqual(sorted(order), ["A", "B", "C", "D", "E"])
        self.assertTrue(graph.check_order(order)[0])

    def test_empty_and_single(self):
        self.assertEqual(CourseGraph().topological_order(), ([], None))
        graph = CourseGraph()
        graph.add_course("ONLY")
        self.assertEqual(graph.topological_order(), (["ONLY"], None))

    def test_duplicate_edges_are_not_doubled(self):
        graph = build([("B", "A"), ("B", "A")])
        self.assertEqual(graph.edge_count(), 1)
        self.assertTrue(graph.check_order(graph.topological_order()[0])[0])

    def test_long_chain_does_not_hit_the_recursion_limit(self):
        graph = CourseGraph()
        previous = "C00000"
        graph.add_course(previous)
        for i in range(1, 5000):
            name = "C%05d" % i
            graph.add_prerequisite(name, previous)
            previous = name
        order, cycle = graph.topological_order()
        self.assertIsNone(cycle)
        self.assertEqual(len(order), 5000)
        self.assertTrue(graph.check_order(order)[0])

    def test_random_dags_are_always_acyclic_and_valid(self):
        for n in (10, 100, 1000):
            graph = random_dag(n)
            order, cycle = graph.topological_order()
            self.assertIsNone(cycle)
            self.assertTrue(graph.check_order(order)[0], "n=%d" % n)


class TestCycleDetection(unittest.TestCase):
    def test_two_cycle(self):
        graph = build([("A", "B"), ("B", "A")])
        order, cycle = graph.topological_order()
        self.assertIsNone(order)
        self.assertEqual(cycle[0], cycle[-1])      # closes on itself
        self.assertEqual(len(cycle), 3)

    def test_three_cycle_names_the_real_courses(self):
        graph = build([("A", "B"), ("B", "C"), ("C", "A")])
        order, cycle = graph.topological_order()
        self.assertIsNone(order)
        self.assertEqual(set(cycle), {"A", "B", "C"})
        self.assertEqual(cycle[0], cycle[-1])

    def test_self_loop(self):
        graph = build([("A", "A")])
        order, cycle = graph.topological_order()
        self.assertIsNone(order)
        self.assertEqual(cycle, ["A", "A"])

    def test_cycle_buried_inside_a_larger_graph(self):
        graph = build([("B", "A"), ("D", "C"), ("E", "D"), ("C", "E")])
        order, cycle = graph.topological_order()
        self.assertIsNone(order)
        self.assertEqual(cycle[0], cycle[-1])
        self.assertEqual(set(cycle), {"C", "D", "E"})

    def test_planted_cycle_is_found(self):
        graph = planted_cycle(200)
        order, cycle = graph.topological_order()
        self.assertIsNone(order)
        self.assertEqual(len(cycle), 4)          # three courses, closed
        self.assertEqual(cycle[0], cycle[-1])

    def test_semester_plan_refuses_a_cycle(self):
        graph = build([("A", "B"), ("B", "A")])
        with self.assertRaises(ValueError):
            graph.semester_plan([], 3)


class TestSemesterPlan(unittest.TestCase):
    def test_lecture_example_plan(self):
        graph = build([("DataStruct", "Prog101"), ("Algo", "DataStruct"),
                       ("Math201", "Math101"), ("Algo", "Math201")])
        order, _ = graph.topological_order()
        semesters = graph.semester_plan(order, 3)
        self.assertEqual(semesters,
                         [["Math101", "Prog101"], ["DataStruct", "Math201"], ["Algo"]])
        self.assertTrue(graph.check_plan(semesters, 3)[0])

    def test_credit_limit_is_never_exceeded(self):
        graph = random_dag(300, avg_prereqs=2)
        order, _ = graph.topological_order()
        for limit in (1, 2, 3, 5):
            semesters = graph.semester_plan(order, limit)
            self.assertTrue(all(len(s) <= limit for s in semesters), "limit=%d" % limit)
            self.assertTrue(graph.check_plan(semesters, limit)[0])

    def test_every_course_is_scheduled_once(self):
        graph = random_dag(200)
        order, _ = graph.topological_order()
        semesters = graph.semester_plan(order, 3)
        flat = [course for semester in semesters for course in semester]
        self.assertEqual(sorted(flat), sorted(graph.courses))

    def test_check_plan_rejects_a_wrong_plan(self):
        graph = build([("B", "A")])
        self.assertFalse(graph.check_plan([["B"], ["A"]], 3)[0])
        self.assertFalse(graph.check_plan([["A", "B"], ["B"]], 3)[0])
        self.assertFalse(graph.check_plan([["A", "B"]], 1)[0])


class TestCatalogParsing(unittest.TestCase):
    def test_parses_comments_commas_and_spaces(self):
        text = ("# a comment\n"
                "A:\n"
                "B: A\n"
                "C: A, B\n"
                "D: A B\n")
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                         encoding="utf-8") as fh:
            fh.write(text)
            path = fh.name
        try:
            graph = load_catalog(path)
            self.assertEqual(sorted(graph.courses), ["A", "B", "C", "D"])
            self.assertEqual(graph.edge_count(), 5)
            self.assertEqual(sorted(graph.prereqs["C"]), ["A", "B"])
        finally:
            os.unlink(path)

    def test_bundled_catalogs_load(self):
        here = os.path.dirname(os.path.abspath(__file__))
        for name, expected_courses in (("lecture_example.txt", 5),
                                       ("cs_program.txt", 21),
                                       ("impossible.txt", 6)):
            graph = load_catalog(os.path.join(here, "catalogs", name))
            self.assertEqual(len(graph), expected_courses, name)
        impossible = load_catalog(os.path.join(here, "catalogs", "impossible.txt"))
        self.assertIsNone(impossible.topological_order()[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
