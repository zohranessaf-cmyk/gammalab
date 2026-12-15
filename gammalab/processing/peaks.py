import numpy as np
from scipy.signal import find_peaks, peak_widths

def detect_peaks(counts, prominence_factor=5.0, distance=5):
    """
    Detect peaks mathematically.
    prominence_factor: Threshold based on background noise (default 5x noise).
    distance: Minimum number of channels between two peaks.
    """
    counts = np.asarray(counts, dtype=float)
    
    # 1. Calculate the background noise level (median)
    background = np.median(counts)
    
    # 2. Set a dynamic prominence threshold
    # We use the square root of the background as a statistical noise estimate
    prominence = prominence_factor * np.sqrt(max(background, 1.0))
    
    # 3. Find peaks using scipy
    idx, props = find_peaks(counts, prominence=prominence, distance=distance)
    
    return idx

def fwhm_in_samples(counts, peak_idx):
    """
    Calculate FWHM (Full Width at Half Maximum) in channels.
    """
    # peak_widths calculates the width at 50% of the peak height (rel_height=0.5)
    widths, _, left_ips, right_ips = peak_widths(
        np.asarray(counts, dtype=float), [int(peak_idx)], rel_height=0.5
    )
    return float(widths[0])
