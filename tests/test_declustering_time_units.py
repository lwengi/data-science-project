"""Regression checks for elapsed-day calculations across Pandas datetime units."""
from pathlib import Path
import sys
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from methodology_analysis import gardner_knopoff_decluster


class DeclusteringTimeUnits(unittest.TestCase):
    def test_nearby_aftershocks_and_decades_apart_events(self):
        original = pd.DataFrame({
            'id': ['main_2000', 'after_2000', 'main_2020', 'after_2020'],
            'time': ['2000-01-01', '2000-01-02', '2020-01-01', '2020-01-02'],
            'latitude': [0.0] * 4, 'longitude': [0.0] * 4,
            'mag': [6.0, 4.8, 5.0, 4.5],
        })
        for unit in ['s', 'ms', 'us', 'ns']:
            with self.subTest(datetime_unit=unit):
                sample = original.copy()
                sample['time'] = pd.to_datetime(sample['time'], utc=True).dt.as_unit(unit)
                result = gardner_knopoff_decluster(sample)
                self.assertEqual(result['gk_is_background'].tolist(),
                                 [True, False, True, False])
                self.assertEqual(result.loc[1, 'gk_parent_id'], 'main_2000')
                self.assertEqual(result.loc[3, 'gk_parent_id'], 'main_2020')


if __name__ == '__main__':
    unittest.main()
