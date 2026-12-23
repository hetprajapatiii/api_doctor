import pandas as pd

from app.ml.anomaly_detector import detect_anomalies


def test_detect_anomalies():
    # made-up test data, not real measurements
    times = [100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 900]
    df = pd.DataFrame([
        {"url": "a", "status": "up", "response_time_ms": t, "checked_at": i}
        for i, t in enumerate(times)
    ])

    result = detect_anomalies(df)

    assert len(result) == 1                            # only one slowdown
    assert result["response_time_ms"].iloc[0] == 900   # and it is the slow one
