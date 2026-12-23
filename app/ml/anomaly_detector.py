import pandas as pd
from sklearn.ensemble import IsolationForest

MIN_SAMPLES = 10

def detect_anomalies(df:pd.DataFrame)-> pd.DataFrame:
    ok=df[df["status"] == "up"].copy()
    ok["is_slowdown"] = False

    for url, group in ok.groupby("url"):
        if len(group) < MIN_SAMPLES:
            continue

        model = IsolationForest(contamination=0.05, random_state=42)
        labels = model.fit_predict(group[["response_time_ms"]])

        times = group["response_time_ms"]
        slow = (labels == -1) & (times > 1.5* times.median())
        ok.loc[group.index,"is_slowdown"] = slow

    return ok[ok["is_slowdown"]][["url","checked_at", "response_time_ms"]]

if __name__ == "__main__":
    from app.database.db import SessionLocal
    from app.services.analytics import load_checks

    with SessionLocal() as session:
        df = load_checks(session)

    print(detect_anomalies(df).to_string(index=False))