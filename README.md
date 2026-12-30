# 🩺 API Doctor

An API monitoring and diagnostic tool written in Python. It checks endpoints, stores every result, finds unusual slowdowns with machine learning, and asks an LLM to explain failures in simple words.

Python does the monitoring and anomaly detection using measured data. The LLM only explains a failed check.

## Features

- **Endpoint checks** with response time, using async HTTPX
- **Failure classification:** `up`, `http_error`, `timeout`, `connection_error`, `request_error`, `invalid_url`
- **History** of checks in SQLite, with timestamps in IST (UTC+5:30)
- **Analytics** per URL: mean, median, 95th percentile and failure rate (Pandas)
- **Slowdown detection** with Isolation Forest (scikit-learn)
- **AI explanations** for failed checks, on the dashboard and through the `/explain` endpoint
- **Streamlit dashboard** with charts, alerts, history, and light and dark mode
- **REST API** built with FastAPI

## How it works

```text
URL -> validate -> HTTP GET (timed) -> classify -> save to SQLite
                                                        |
                        analytics, slowdown detection <-+-> FastAPI and dashboard

failed check (dashboard or /explain) -> LLM explanation
```

## Setup

Developed on Windows with Python 3.14.

```powershell
git clone https://github.com/hetprajapatiii/api_doctor.git
cd api_doctor
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Then edit `.env`:

| Variable | Meaning |
|---|---|
| `LLM_API_KEY` | API key for your LLM provider |
| `LLM_BASE_URL` | Base URL of an OpenAI-compatible API |
| `LLM_MODEL` | Model name |

Monitoring, analytics and slowdown detection work without these. Only the AI explanation needs them.

## Usage

Run all commands from the project root.

**Collect data** (10 rounds of 4 public APIs, a few minutes):

```powershell
python -m app.services.collector
```

**Start the dashboard:**

```powershell
python -m streamlit run dashboard.py
```

**Start the API** (interactive docs at http://127.0.0.1:8000/docs):

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

| Method | Path | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Health check |
| GET | `/check?url=...` | Check a URL, save and return the result |
| GET | `/explain?url=...` | Check a URL and, if it failed, explain why with the LLM (not saved to history) |
| GET | `/history?limit=20` | Latest saved checks, newest first |
| GET | `/stats` | Latency statistics and failure rates per URL |
| GET | `/anomalies` | Detected slowdowns |

## Slowdown detection

An Isolation Forest is fitted separately for each URL, because each API has its own normal speed. A check is reported as a slowdown only if:

1. the URL has at least 10 successful checks,
2. the model marks the response time as an outlier (`contamination=0.05`), and
3. the time is more than 1.5 times that URL's median.

The third rule stops small variations from being reported. The detector has not been evaluated against labelled data, so no accuracy figure is claimed.

## Tests

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
```

The AI explainer is tested with a fake client, so the tests send no LLM requests.

## Project structure

```text
app/
  main.py        FastAPI endpoints
  schemas.py     Pydantic response models
  services/      monitoring, data collection, analytics
  database/      SQLAlchemy model and queries
  ml/            slowdown detection
  ai/            LLM explanation
  scripts/       helper scripts
tests/           pytest tests
dashboard.py     Streamlit dashboard
```

## Limitations

- **Run it locally only.** The tool requests any URL it is given, including private and localhost addresses (no SSRF protection yet).
- Before a URL goes into the LLM prompt, its query string and any username or password are removed. The path is still sent.
- Checks run when you trigger them; there is no scheduler.