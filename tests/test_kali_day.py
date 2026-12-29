from datetime import date
import json
from pathlib import Path
import unittest

from diagnostics import investigation
from kali_day import backtrack


class KaliDay(unittest.TestCase):
    def test_day_count(self):
        with investigation('day_count_regression', calendar='Gregorian', anchor='SE08238') as log:
            result = backtrack(date(2026,12,28),log)
            saved = Path(__file__).resolve().parents[1]/'validation/kali_day.json'
            self.assertEqual(json.loads(saved.read_text()),json.loads(json.dumps(result)))
            self.assertEqual((result['elapsed'],result['ordinal_day']),(1872937,1872938))
            self.assertEqual(result['zero_julian'],(-3101,2,18))
            self.assertEqual(result['weekday_monday_zero'],0)
            self.assertEqual([r['residual_days'] for r in result['controls']],[0]*8+[1]*5)

    def test_calendar_conversion(self):
        with investigation('calendar_regression',calendar='Gregorian',anchor='SE08238') as log:
            self.assertEqual(backtrack(date(1467,3,15),log)['elapsed'],1668478)
            self.assertEqual(backtrack(date(2026,12,29),log)['elapsed'],1872938)
            self.assertEqual(backtrack(date(2024,3,1),log)['elapsed']-
                             backtrack(date(2024,2,28),log)['elapsed'],2)
