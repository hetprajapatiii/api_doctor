from typing import Literal
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class CheckResult(BaseModel):
    url: str
    status: Literal[
        "up",
        "http_error",
        "timeout",
        "connection_error",
        "request_error",
        "invalid_url",
    ]
    status_code:int | None=None
    response_time_ms:float| None=None
    error:str |None=None
    checked_at:str

class CheckRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    status: str
    status_code: int | None = None
    response_time_ms: float | None = None
    error: str | None = None
    checked_at: datetime