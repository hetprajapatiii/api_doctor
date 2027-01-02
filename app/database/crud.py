from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import CheckRecord


def save_check(session: Session, result: dict) -> CheckRecord | None:
    if result["status"] == "invalid_url":
        return None
    record = CheckRecord(
        url=result["url"],
        status=result["status"],
        status_code=result["status_code"],
        response_time_ms=result["response_time_ms"],
        error=result["error"],
        checked_at=datetime.fromisoformat(result["checked_at"]),
    )
    session.add(record)
    session.commit()
    session.refresh(record)
    return record

def get_history(session: Session, limit: int = 20) -> list[CheckRecord]:
    query = (
        select(CheckRecord)
        .order_by(CheckRecord.checked_at.desc())
        .limit(limit)
    )
    return list(session.scalars(query).all())

if __name__ == "__main__":
    import asyncio

    from app.database.db import SessionLocal, init_db
    from app.services.monitor import check_api

    init_db()

    test_urls = [
        "https://jsonplaceholder.typicode.com/posts/1",
        "https://this-domain-does-not-exist-12345.com",
    ]

    with SessionLocal() as session:
        for url in test_urls:
            result = asyncio.run(check_api(url))
            record = save_check(session, result)
            print("Saved:", record.id, record.status, record.status_code, record.response_time_ms)

        total = len(session.scalars(select(CheckRecord)).all())
        print("Total rows: ", total)