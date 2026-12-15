import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import CheckRecord

COLUMNS = ["id", "url", "status", "status_code", "response_time_ms", "checked_at"]


def load_checks(session: Session) -> pd.DataFrame:
    rows = session.scalars(select(CheckRecord)).all()
    data = [
        {
            "id": row.id,
            "url": row.url,
            "status": row.status,
            "status_code": row.status_code,
            "response_time_ms": row.response_time_ms,
            "checked_at": row.checked_at,
        }
        for row in rows
    ]
    return pd.DataFrame(data, columns=COLUMNS)

def latency_stats(df: pd.DataFrame) -> pd.DataFrame:
    ok = df[df["status"] == "up"]
    return (
        ok.groupby("url")["response_time_ms"]
        .agg(
            count="count",
            mean="mean",
            median="median",
            p95=lambda s: s.quantile(0.95),
            min="min",
            max="max",
        )
        .round(2)
        .reset_index()
    )

if __name__ == "__main__":
    from app.database.db import SessionLocal

    with SessionLocal() as session:
        df = load_checks(session)

    print(df)
    print()
    print(df.dtypes)
    print()
    print(df.groupby("status").size())
    print()
    print(latency_stats(df))