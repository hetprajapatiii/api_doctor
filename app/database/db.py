from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.models import Base

DATABASE_URL = "sqlite:///api_doctor.db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    Base.metadata.create_all(engine)


if __name__ == "__main__":
    from sqlalchemy import select

    from app.database.models import CheckRecord

    init_db()
    with SessionLocal() as session:
        rows = session.scalars(select(CheckRecord)).all()
        print("Rows in check_records:", len(rows))