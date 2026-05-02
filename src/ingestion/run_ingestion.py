from pathlib import Path
from terna_loader import download_opsd_italy, load_and_filter_italy
from weather_loader import download_weather_italy, load_weather
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR       = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    load_path = download_opsd_italy(save_dir=RAW_DIR)
    df_load = load_and_filter_italy(load_path)

    weather_path = download_weather_italy(
        start_date="2019-01-01",
        end_date="2025-12-31",
        save_dir=RAW_DIR
    )
    df_weather = load_weather(weather_path)

    df_load.index = df_load.index.tz_localize(None)
    df_weather.index = pd.to_datetime(df_weather.index)

    df = df_load.join(df_weather, how="inner")

    print(f"\nDataset finale: {df.shape}")
    print(df.head())
    print(df.dtypes)

    out_path = Path(PROCESSED_DIR/ "energy_weather_merged.parquet")
    df.to_parquet(out_path)
    print(f"\nDataset processato salvato: {out_path}")

    return df

if __name__ == "__main__":
    df = main()