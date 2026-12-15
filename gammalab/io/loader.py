# gammalab/io/loader.py
import numpy as np
import pandas as pd
from pathlib import Path

def load_spectrum(uploaded_file) -> dict:
    """
    Load a gamma spectrum and strictly validate the data.
    Rejects physically impossible data (negative counts).
    """
    name = getattr(uploaded_file, "name", "unknown")
    suffix = Path(name).suffix.lower()
    
    if suffix not in (".csv", ".txt", ".dat"):
        raise ValueError(f"Unsupported format '{suffix}'. Please upload CSV, TXT, or DAT.")

    try:
        df = pd.read_csv(uploaded_file, comment="#")
    except Exception:
        uploaded_file.seek(0)
        try:
            df = pd.read_csv(uploaded_file, sep=r"\s+", header=None, comment="#")
        except Exception as e:
            raise ValueError(f"Could not parse file as CSV or TXT. Error: {e}")

    df = df.dropna(how="all")

    if df.shape[1] == 1:
        counts = df.iloc[:, 0].to_numpy(dtype=float)
        channels = np.arange(len(counts))
    elif df.shape[1] >= 2:
        channels = df.iloc[:, 0].to_numpy(dtype=float)
        counts = df.iloc[:, 1].to_numpy(dtype=float)
    else:
        raise ValueError("File is empty or contains invalid columns.")

    # --- SCIENTIFIC VALIDATION ---
    if len(counts) == 0:
        raise ValueError("Spectrum contains 0 channels.")

    if np.isnan(counts).any():
        counts = np.nan_to_num(counts, nan=0.0)

    if (counts < 0).any():
        raise ValueError("Invalid data: Spectrum contains negative counts, which is physically impossible.")

    return {
        "name": name,
        "channels": channels,
        "counts": counts,
        "total_counts": float(np.sum(counts)),
        "n_channels": int(len(counts)),
        "metadata": {"format": suffix},
    }