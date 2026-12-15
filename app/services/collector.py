import asyncio

from app.database.crud import save_check
from app.database.db import SessionLocal, init_db
from app.services.monitor import check_api

URLS = [
    "https://jsonplaceholder.typicode.com/posts/1",
    "https://httpbin.org/get",
    "https://api.github.com",
    "https://example.com",
]
ROUNDS = 10
PAUSE_SECONDS = 20


async def collect(rounds: int = ROUNDS, pause: int = PAUSE_SECONDS) -> None:
    init_db()
    for round_number in range(1, rounds + 1):
        with SessionLocal() as session:
            for url in URLS:
                result = await check_api(url)
                save_check(session, result)
                print(f"round {round_number}: {result['status']} {result['response_time_ms']} ms  {url}")
        if round_number < rounds:
            await asyncio.sleep(pause)


if __name__ == "__main__":
    asyncio.run(collect())