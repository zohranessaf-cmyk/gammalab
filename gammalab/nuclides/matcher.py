import json


def load_library(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def match_radionuclides(peak_energies, library, tolerance_kev=2.0):
    """
    Match detected peaks to reference gamma lines.

    Each detected peak and each reference line can be used
    at most once for a given nuclide.
    """
    results = []

    for nuclide, info in library.items():
        reference_energies = info["energies_kev"]

        # Generate all possible matches within the energy tolerance.
        candidates = []

        for ref_idx, ref_E in enumerate(reference_energies):
            for peak_idx, peak_E in enumerate(peak_energies):
                diff = abs(float(peak_E) - float(ref_E))

                if diff <= tolerance_kev:
                    candidates.append((diff, ref_idx, peak_idx))

        # Prefer the closest energy matches first.
        candidates.sort(key=lambda item: item[0])

        used_reference_lines = set()
        used_detected_peaks = set()
        matched_lines = []

        for diff, ref_idx, peak_idx in candidates:
            if ref_idx in used_reference_lines:
                continue

            if peak_idx in used_detected_peaks:
                continue

            ref_E = reference_energies[ref_idx]
            peak_E = peak_energies[peak_idx]

            matched_lines.append({
                "ref_keV": ref_E,
                "detected_keV": round(float(peak_E), 2),
                "diff_keV": round(diff, 2)
            })

            used_reference_lines.add(ref_idx)
            used_detected_peaks.add(peak_idx)

        if matched_lines:
            status = (
                "Multiple-line candidate"
                if len(matched_lines) >= 2
                else "Single-line candidate"
            )

            results.append({
                "nuclide": nuclide,
                "matches": matched_lines,
                "status": status
            })

    return results
