import unittest

import pandas as pd

from .phti import select_returns


class EventTests(unittest.TestCase):
    def setUp(self):
        dates = pd.bdate_range("2007-01-01", "2009-12-31").difference(
            pd.DatetimeIndex(["2008-09-15"]))
        self.r = pd.Series(range(len(dates)), index=dates)

    def test_notebook_month_bounds(self):
        sample, info = select_returns(self.r, "2008-09-15")
        pd.testing.assert_series_equal(sample, self.r.loc["2007-07-15":"2008-12-15"])
        self.assertEqual(info["anchor"], "2008-09-16")
        self.assertEqual(info["event_date"], "2008-09-15")

    def test_rows(self):
        sample, info = select_returns(self.r, "2008-09-15", before=47, after=16, unit="rows")
        self.assertEqual(len(sample), 64)
        self.assertEqual(sample.index[47], pd.Timestamp(info["anchor"]))
        self.assertFalse(info["clipped"])

    def test_policies(self):
        _, info = select_returns(self.r, "2008-09-15", policy="previous")
        self.assertEqual(info["anchor"], "2008-09-12")
        with self.assertRaises(ValueError):
            select_returns(self.r, "2008-09-15", policy="exact")

    def test_edges(self):
        for unit in ("months", "rows"):
            _, info = select_returns(self.r, self.r.index[0], unit=unit)
            self.assertTrue(info["clipped"])
        with self.assertRaises(ValueError):
            select_returns(self.r, "2024-08-05")
        with self.assertRaises(ValueError):
            select_returns(self.r, "2008-09-15", after=0)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            select_returns(self.r[::-1], "2008-09-15")
        with self.assertRaises(ValueError):
            select_returns(self.r, "2008-09-15", before=-1)
