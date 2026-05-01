import requests 
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
import time

OPSD_URL = (
    "https://data.open-power-system-data.org/time_series/latest/time_series_60min_singleindex.csv"
)

def download_opsd_italy(save_dir: str = 'data/raw'):
    """
    Scarica il dataset Open Power System Data (OPSD) che include
    il consumo elettrico italiano orario dal 2015 al presente.
    Fonte: https://open-power-system-data.org/
    """
    save_path = Path(save_dir) / "opsd_italy_raw.csv"

    if save_path.exists():
        print(f"File già presente: {save_path}")
        return save_path
    
    print("Download OPSD in corso...")

    with requests.get(OPSD_URL, stream=True, timeout=120) as r:
        r.raise_for_status()
        total = int(r.headers.get('content-length',0))
        downloaded = 0
        with open(save_path, "wb")as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
                downloaded += len(chunk)
                if total:
                    pct = downloaded / total * 100
                    print(f"\r {pct:.1f}%", end="", flush=True)

    print(f"\nSalvato in {save_path}")
    return save_path


def load_and_filter_italy(raw_path: Path) -> pd.DataFrame:
    """
    Carica il CSV OPSD e filtra solo le colonne Italia.
    Restituisce un DataFrame con indice datetime e colonna 'load_mw'.
    """
    print("Caricamento CSV...")

    df_full = pd.read_csv(
        raw_path,
        index_col=0,
        parse_dates=True,
        low_memory=False,
        usecols=lambda c: c == "utc_timestamp" or c.startswith("IT_load")
    )

    load_col = "IT_load_actual_entsoe_transparency"

    if load_col not in df_full.columns:
        available = [c for c in df_full.columns if "IT" in c]
        print(f"Colonne IT disponibili: {available}")
        raise ValueError(f"Colonna '{load_col}' non trovata.")
    
    df = df_full[[load_col]].copy()
    df.columns = ["load_mw"]
    df.index.name = "datetime_utc"
    
    # Converti in Europe/Rome
    df.index = pd.to_datetime(df.index, utc=True)
    df.index = df.index.tz_convert("Europe/Rome")
    
    print(f"Righe totali: {len(df):,}")
    print(f"Periodo: {df.index.min()} → {df.index.max()}")
    print(f"Valori mancanti: {df['load_mw'].isna().sum():,} ({df['load_mw'].isna().mean():.1%})")
    
    return df