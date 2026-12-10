from typing import Literal

from pydantic import BaseModel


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