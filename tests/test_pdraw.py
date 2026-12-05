import unittest

from hvcc.interpreters.pd2hv.PdRaw import PdRawException, parse_pd_raw_args


class TestPdRawArgs(unittest.TestCase):

    def test_range_and_default(self):
        args = parse_pd_raw_args(['Freq', '@raw', 'A', '220', '880', '440'])
        self.assertEqual((args['raw'], args['min'], args['max'], args['default']), ('A', 220.0, 880.0, 440.0))

    def test_no_range(self):
        args = parse_pd_raw_args(['gain', '@raw', 'A'])
        self.assertEqual((args['min'], args['max'], args['default']), (0.0, 1.0, 0.5))

    def test_default_is_the_middle_of_the_range(self):
        args = parse_pd_raw_args(['freq', '@raw', 'A', '100', '200'])
        self.assertEqual(args['default'], 150.0)

    def test_default_of_a_negative_range(self):
        args = parse_pd_raw_args(['pan', '@raw', 'B', '-1', '1'])
        self.assertEqual(args['default'], 0.0)

    def test_separate_min_and_max(self):
        args = parse_pd_raw_args(['freq', '@raw', 'A', '@raw_min', '100', '@raw_max', '300'])
        self.assertEqual((args['min'], args['max'], args['default']), (100.0, 300.0, 200.0))

    def test_explicit_default_is_kept(self):
        args = parse_pd_raw_args(['freq', '@raw', 'A', '@raw_min', '100', '@raw_max', '300', '@raw_default', '120'])
        self.assertEqual(args['default'], 120.0)

    def test_legacy_owl_attributes(self):
        args = parse_pd_raw_args(['freq', '@owl', 'C', '100', '200'])
        self.assertEqual((args['raw'], args['default']), ('C', 150.0))

    def test_non_numeric_value(self):
        with self.assertRaises(PdRawException):
            parse_pd_raw_args(['freq', '@raw', 'A', '@raw_min', 'low'])
