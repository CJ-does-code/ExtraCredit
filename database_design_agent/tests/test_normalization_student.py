"""Tests for the 3NF normalization extension."""
import json
import unittest
from pathlib import Path
from dbagent.normalization import find_3nf_violations, decompose_to_3nf
from dbagent.fd_tools import attribute_closure

CASE = Path(__file__).resolve().parent.parent / 'examples' / 'normalization_case.json'


class StudentNormalizationTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(CASE.read_text(encoding='utf-8'))

    def test_violation_detection(self):
        violations = find_3nf_violations(self.case['attributes'], self.case['functional_dependencies'])
        self.assertTrue(violations)

    def test_synthesis(self):
        relations = decompose_to_3nf(self.case['attributes'], self.case['functional_dependencies'])
        self.assertTrue(relations)
        relation_sets = [set(relation['attributes']) for relation in relations]
        self.assertIn({'student_id', 'student_name'}, relation_sets)
        self.assertIn({'course_id', 'course_title'}, relation_sets)
        self.assertIn({'student_id', 'course_id', 'grade'}, relation_sets)

        for relation in relations:
            attrs = relation['attributes']
            projected = []
            for fd in self.case['functional_dependencies']:
                lhs = set(fd['lhs'])
                rhs = set(fd['rhs'])
                if lhs | rhs <= set(attrs):
                    projected.append(fd)
            self.assertFalse(find_3nf_violations(attrs, projected))

    def test_passing_relation_is_preserved(self):
        fds = [{'lhs': ['A'], 'rhs': ['B', 'C']}]
        relations = decompose_to_3nf(['A', 'B', 'C'], fds)
        self.assertEqual(relations, [{'attributes': ['A', 'B', 'C']}])
        self.assertEqual(find_3nf_violations(['A', 'B', 'C'], fds), [])

    def test_redundant_fd_dependency_preservation(self):
        fds = [
            {'lhs': ['A'], 'rhs': ['B']},
            {'lhs': ['B'], 'rhs': ['C']},
            {'lhs': ['A'], 'rhs': ['C']},
        ]
        relations = decompose_to_3nf(['A', 'B', 'C'], fds)
        relation_sets = [set(relation['attributes']) for relation in relations]
        self.assertIn({'A', 'B'}, relation_sets)
        self.assertIn({'B', 'C'}, relation_sets)
        self.assertTrue(attribute_closure(['A'], fds) >= {'A', 'B', 'C'})


if __name__ == '__main__':
    unittest.main()
