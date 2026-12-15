# gammalab/calibration/energy.py
import numpy as np

def linear_calibrate(channels, energies) -> dict:
    """
    Fit E = a*C + b using Ordinary Least Squares.
    Warns if R-squared is statistically meaningless (n < 3).
    """
    channels = np.asarray(channels, dtype=float)
    energies = np.asarray(energies, dtype=float)
    
    if channels.size < 2:
        raise ValueError("Need at least 2 calibration points for a linear model.")
    if channels.size != energies.size:
        raise ValueError("Channels and energies must have the same length.")

    a, b = np.polyfit(channels, energies, 1)
    
    predicted = a * channels + b
    residuals = energies - predicted
    ss_res = float(np.sum(residuals**2))
    ss_tot = float(np.sum((energies - energies.mean())**2))
    
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 1.0
    is_r2_reliable = channels.size >= 3

    return {
        "a": float(a), 
        "b": float(b),
        "r2": float(r2),
        "r2_reliable": is_r2_reliable,
        "n_points": int(channels.size),
        "residuals": residuals.tolist()
    }

def apply_calibration(channels, a, b) -> np.ndarray:
    return a * np.asarray(channels, dtype=float) + b