import ipaddress
import socket
import asyncio
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

import httpx

# India Standard Time is UTC+5:30 all year
IST = timezone(timedelta(hours=5, minutes=30))


def is_valid_url(url:str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)

def is_public_url(url: str) -> bool:
    host = urlparse(url).hostname
    results = socket.getaddrinfo(host, None)
    return all(ipaddress.ip_address(item[4][0]).is_global for item in results)

def normalize_url(url:str)-> str:
    parsed = urlparse(url)
    if parsed.path =="/":
        url = parsed._replace(path="").geturl()
    return url

async def check_api(url: str, timeout:float=10.0) -> dict:
    url = normalize_url(url)
    result ={
        "url":url,
        "status":None,
        "status_code":None,
        "response_time_ms":None,
        "error":None,
        "checked_at": datetime.now(IST).isoformat()
    }

    if not is_valid_url(url):
        result["status"] = "invalid_url"
        result["error"] = "URL must start with http:// or https:// and include a domain"
        return result

    try:
        public = is_public_url(url)
    except (socket.gaierror, UnicodeError):
        result["status"] = "connection_error"
        result["error"] = "Could not find this domain"
        return result

    if not public:
        result["status"] = "invalid_url"
        result["error"] = "Local and private network addresses are not allowed"
        return result
    
    async with httpx.AsyncClient(timeout=timeout) as client:
        start = time.perf_counter()
        try:
            response = await client.get(url)
            elapsed = time.perf_counter()-start


            result["status_code"] = response.status_code
            result["response_time_ms"] = round(elapsed*1000,2)
            result["status"]= "up" if response.status_code < 400 else "http_error"

        except httpx.TimeoutException:
            result["status"] = "timeout"
            result["error"] = f"No response within {timeout} seconds"

        except httpx.ConnectError as exc:
            result["status"] = "connection_error"
            result["error"] = str(exc)
        
        except httpx.RequestError as exc:
            result["status"] = "request_error"
            result["error"] = str(exc)

    return result

test_urls = [
        "https://jsonplaceholder.typicode.com/posts/1",
        "https://httpbin.org/status/404",
        "https://httpbin.org/status/500",
        "https://httpbin.org/delay/10",
        "https://this-domain-does-not-exist-12345.com",
    ]

if __name__ == "__main__":
    async def main():
        for url in test_urls:
            print(await check_api(url, timeout=3.0))

    asyncio.run(main())