"""Convert the included fictional tables into the visit table for Power BI."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
from run import analyse

ROOT = Path(__file__).parent


def visitors(crm, web):
    # Reuse the report's input validation before calculating the SQL version.
    analyse(crm, web)
    sql = (ROOT / "bi/visitors.sql").read_text(encoding="utf-8")
    with closing(sqlite3.connect(":memory:")) as db:
        crm.to_sql("crm", db, index=False)
        web.to_sql("web", db, index=False)
        return pd.read_sql_query(sql, db)


def read_demo():
    return (
        pd.read_csv(ROOT / "data/crm_data.csv", dtype="string"),
        pd.read_csv(ROOT / "data/web_tracking.csv", dtype="string"),
    )


if __name__ == "__main__":
    rows = visitors(*read_demo())
    target = ROOT / "outputs" / "Visits.csv"
    target.parent.mkdir(exist_ok=True)
    rows.to_csv(target, index=False, encoding="utf-8", lineterminator="\n")
    print(
        f"{len(rows)} rows, {rows.user_id.nunique()} people, {rows.sessions.sum()} sessions"
    )
