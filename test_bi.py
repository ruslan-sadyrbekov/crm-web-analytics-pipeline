import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

from export_bi import read_demo, visitors
from run import analyse


class TestDashboard(unittest.TestCase):
    def test_channel_breakdown_agrees_with_pandas(self):
        crm, web = read_demo()
        df = visitors(crm, web)
        self.assertFalse(df.duplicated(["user_id", "source"]).any())
        for row in analyse(crm, web).itertuples():
            chunk = df[df.source == row.utm_source]
            self.assertEqual(len(chunk), row.unique_users)
            self.assertEqual(chunk.sessions.sum(), row.sessions)
            self.assertEqual(chunk.status.eq("Converted").sum(), row.converted_users)
            self.assertEqual(chunk.status.eq("Conflict").sum(), row.conflicting_users)
            self.assertEqual(chunk.status.eq("Unknown").sum(), row.unknown_users)
            self.assertEqual(
                chunk.status.isin(["Converted", "Prospect", "Lost"]).sum(),
                row.known_users,
            )

    def test_totals_do_not_add_channel_visitors(self):
        df = visitors(*read_demo())
        self.assertEqual(
            (len(df), df.user_id.nunique(), df.sessions.sum()), (85, 61, 100)
        )
        self.assertEqual((df.groupby("user_id").source.nunique() > 1).sum(), 22)
        self.assertEqual(df.groupby("user_id").status.nunique().max(), 1)

    def test_repeat_and_missing_status(self):
        crm, web = read_demo()
        rows = visitors(crm, web)
        self.assertTrue(rows.equals(visitors(crm, web)))
        by_user = rows.drop_duplicates("user_id")
        self.assertEqual(len(by_user), 61)
        self.assertEqual(by_user.status.value_counts().to_dict(), {
            "Converted": 17, "Lost": 14, "Prospect": 8, "Conflict": 8, "Unknown": 14,
        })
        missing = visitors(crm.iloc[:0], web)
        self.assertEqual(len(missing), 85)
        self.assertTrue(missing.status.eq("Unknown").all())

    def test_follow_up_tracks_cross_channel_visits(self):
        rows = visitors(*read_demo())
        sql = Path(__file__).with_name("bi") / "review.sql"
        with closing(sqlite3.connect(":memory:")) as db:
            rows.to_sql("Visits", db, index=False)
            cases = db.execute(sql.read_text(encoding="utf-8")).fetchall()
        reach = rows.groupby("user_id").source.nunique()
        self.assertEqual(len({r[0] for r in cases}), 22)
        self.assertEqual(sum(r[1] == "newsletter" for r in cases), 11)
        for user, _, status, _, channels in cases:
            self.assertIn(status, {"Conflict", "Unknown"})
            self.assertEqual(channels, reach[user])
