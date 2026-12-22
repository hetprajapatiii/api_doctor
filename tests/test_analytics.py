import pandas as pd

from app.services.analytics import failure_rates


def test_failure_rate_ignores_invalid_url():
    # made-up test data, not real measurements
    df = pd.DataFrame([
        {"url": "a", "status": "up"},
        {"url": "a", "status": "timeout"},
        {"url": "hello", "status": "invalid_url"},
    ])

    result = failure_rates(df)

    assert len(result) == 1                        # "hello" was left out
    assert result["failure_rate"].iloc[0] == 0.5   # 1 failure out of 2
