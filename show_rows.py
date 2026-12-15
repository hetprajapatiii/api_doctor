from sqlalchemy import select

from app.database.db import SessionLocal
from app.database.models import CheckRecord

with SessionLocal() as session:
    for row in session.scalars(select(CheckRecord)):
        print(row.id, row.url, row.status, row.status_code)