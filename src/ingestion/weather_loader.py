import requests
import pandas as pd
from pathlib import Path
from datetime import date

HISTORICAL_URL = "https://archive-api.open-meteo.com/v1/archive"

def download_weather_italy(
        start_date: str = "2019-01-01",
        end_date: str = "2025-12-31",
        save_dir: str = "data/raw"
) -> Path:
    """
    Scarica dati meteo storici orari per l'Italia da Open-Meteo.
    Usa Roma come punto di riferimento (proxy nazionale).
    """
    save_path = Path(save_dir) / "weather_italy_raw.csv"

    if save_path.exists():
        print(f"File meteo già presente: {save_path}")
        return save_path

    params = {
        "latitude": 41.9,
        "longitude": 12.5,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": [
            "temperature_2m",
            "apparent_temperature",
            "cloudcover",
            "windspeed_10m",
            "shortwave_radiation",
            "precipitation",
        ],
        "timezone": "Europe/Rome"
    }

    print(f"Download meteo {start_date} -> {end_date}...")

    r = requests.get(HISTORICAL_URL, params=params, timeout=60)
    r.raise_for_status()
    data = r.json()

    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    df = df.set_index("time")

    df.to_csv(save_path)

    return save_path


def load_weather(raw_path: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_path, index_col=0, parse_dates=True)
    print(f"Meteo caricato: {len(df):,} righe, {df.shape[1]} variabili")
    print(f"Valori mancanti:\n{df.isna().sum()}")
    return df