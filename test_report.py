"""Run with python -m unittest -v in this directory."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

import pandas as pd
from run import BASE, analyse, main


def reject_constant(token):
    raise ValueError(f'Invalid JSON number {token}')


class ChannelReport(unittest.TestCase):
    def test_strict_export_unknown_conflict_zero_and_leading_zero_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / 'data'
            data.mkdir()
            (data / 'crm_data.csv').write_text(
                'user_id,lead_status\n1,Converted\n1,Lost\n3,Lost\n03,Converted\n', encoding='utf-8')
            (data / 'web_tracking.csv').write_text(
                'user_id,session_id,utm_source,time_spent_sec\n'
                '1,A,orphan,11\n2,B,orphan,23\n3,C,zero,8\n03,D,full,5\n03,E,full,8\n',
                encoding='utf-8')
            with redirect_stdout(StringIO()):
                main(root)
            out = root / 'outputs'
            body = json.loads((out / 'metrics.json').read_text('utf-8'), parse_constant=reject_constant)
            rows = {r['utm_source']: r for r in body['channels']}
            r = rows['orphan']
            self.assertIsNone(r['conversion_rate_pct'])
            self.assertEqual((r['known_users'], r['conflicting_users'], r['unknown_users']), (0, 1, 1))
            self.assertEqual(r['status_coverage_pct'], 0)
            self.assertEqual(rows['zero']['conversion_rate_pct'], 0)
            self.assertEqual(rows['full']['conversion_rate_pct'], 100)
            self.assertEqual(rows['full']['unique_users'], 1)
            with (out / 'channel_metrics.csv').open(encoding='utf-8', newline='') as f:
                self.assertEqual(
                    next(r for r in csv.DictReader(f) if r['utm_source'] == 'orphan')
                    ['conversion_rate_pct'], ''
                )
            self.assertTrue((out / 'conversion.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))

    def test_actual_channels(self):
        df_crm = pd.read_csv(BASE / 'data/crm_data.csv')
        df_web = pd.read_csv(BASE / 'data/web_tracking.csv')
        result = analyse(df_crm, df_web)
        self.assertEqual(result.sessions.sum(), 100)
        self.assertEqual(dict(zip(result.utm_source, result.conversion_rate_pct)),
                         {'newsletter': 53.33, 'google': 46.67, 'linkedin': 33.33, 'facebook': 25})
        self.assertTrue((
            result.unique_users == result.known_users + result.unknown_users
            + result.conflicting_users
        ).all())

    def test_invalid_times_and_session_duplicates(self):
        users = pd.DataFrame({'user_id': [1], 'lead_status': ['Lost']})
        web = pd.DataFrame({
            'user_id': [1, 1],
            'session_id': ['s', 's'],
            'utm_source': ['a', 'a'],
            'time_spent_sec': [1, 1]
        })
        self.assertEqual(analyse(users, web).sessions.sum(), 1)
        for t in (2, -1, float('inf'), float('nan')):
            with self.subTest(t=t), self.assertRaises(ValueError):
                analyse(users, web.assign(time_spent_sec=[1, t]))


if __name__ == '__main__':
    unittest.main()
