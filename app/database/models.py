from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class CheckRecord(Base):
    __tablename__ = "check_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(20))
    status_code: Mapped[int | None]
    response_time_ms: Mapped[float | None]
    error: Mapped[str | None] = mapped_column(Text)
    checked_at: Mapped[datetime]


if __name__ == "__main__":
    from sqlalchemy import create_engine, inspect

    engine = create_engine("sqlite:///api_doctor.db")
    Base.metadata.create_all(engine)

    inspector = inspect(engine)
    print("Tables:", inspector.get_table_names())
    for col in inspector.get_columns("check_records"):
        print(col["name"], col["type"], "nullable:", col["nullable"])