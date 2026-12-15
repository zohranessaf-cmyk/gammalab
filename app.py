import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd
from gammalab.io.loader import load_spectrum
from gammalab.calibration.energy import linear_calibrate, apply_calibration
from gammalab.processing.peaks import detect_peaks, fwhm_in_samples
from gammalab.nuclides.matcher import load_library, match_radionuclides

st.set_page_config(page_title="GammaLab | Nessaf Fatima Zohra", page_icon="⚛️", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #F8F9FA; color: #2C3E50; font-family: 'Segoe UI', sans-serif; }
    .main-title { color: #1A5276; text-align: center; font-size: 2.8em; font-weight: 700; margin-bottom: 0px; }
    .sub-title { text-align: center; color: #5D6D7E; font-size: 1.1em; margin-top: 5px; margin-bottom: 20px; }
    .author-tag { text-align: center; color: #1A5276; font-weight: bold; background-color: #EBF5FB; border-radius: 5px; padding: 5px 15px; }
    [data-testid="stSidebar"] { background-color: #FFFFFF; border-right: 1px solid #D5D8DC; }
    .stButton>button { background-color: #1A5276; color: #FFFFFF; font-weight: 600; border-radius: 4px; border: none; width: 100%; margin-top: 10px;}
    .stButton>button:hover { background-color: #2980B9; color: #FFFFFF; }
    h3 { color: #1A5276; font-weight: 600; border-bottom: 2px solid #EBF5FB; padding-bottom: 10px; }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<p class="main-title">⚛️ GammaLab</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Gamma-Ray Spectral Analysis & Radionuclide Identification Platform</p>', unsafe_allow_html=True)
st.markdown('<div style="text-align: center;"><span class="author-tag">Developed by: Nessaf Fatima Zohra</span></div>', unsafe_allow_html=True)
st.markdown("<hr style='border: 1px solid #D5D8DC; margin-bottom: 30px;'>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 📥 Data Acquisition")
    uploaded_file = st.file_uploader("Upload Experimental Spectrum (CSV / TXT)", type=["csv", "txt", "dat"])
    
    st.markdown("---")
    if st.button("Load Synthetic Data"):
        channels = np.arange(1024)
        counts = np.random.poisson(15, size=1024).astype(float)
        counts += 800 * np.exp(-0.5 * ((channels - 450) / 2.5) ** 2)
        counts += 350 * np.exp(-0.5 * ((channels - 701) / 3.0) ** 2)
        counts += 400 * np.exp(-0.5 * ((channels - 780) / 3.0) ** 2)
        
        st.session_state['spectrum'] = {
            "name": "SYNTHETIC_DEMO", "channels": channels, "counts": counts,
            "total_counts": float(np.sum(counts)), "n_channels": len(counts)
        }
        if 'calibration' in st.session_state: del st.session_state['calibration']
        if 'peaks' in st.session_state: del st.session_state['peaks']

    if uploaded_file is not None:
        try:
            st.session_state['spectrum'] = load_spectrum(uploaded_file)
            if 'calibration' in st.session_state: del st.session_state['calibration']
            if 'peaks' in st.session_state: del st.session_state['peaks']
        except ValueError as e:
            st.error(f"File Error: {e}")

    if 'spectrum' in st.session_state:
        sp = st.session_state['spectrum']
        st.success(f"**Active File:** {sp['name']}")

    st.markdown("---")
    st.markdown("### ⚙️ Energy Calibration")
    ch1 = st.number_input("Channel 1", value=450.0)
    en1 = st.number_input("Energy 1 (keV)", value=661.7)
    ch2 = st.number_input("Channel 2", value=780.0)
    en2 = st.number_input("Energy 2 (keV)", value=1332.5)
    
    if st.button("Apply Calibration"):
        try:
            calib = linear_calibrate([ch1, ch2], [en1, en2])
            st.session_state['calibration'] = calib
        except Exception as e:
            st.error(f"Calibration Error: {e}")

    if 'calibration' in st.session_state:
        cal = st.session_state['calibration']
        # The defensive fix is here:
        if cal.get('r2_reliable', False):
            st.success(f"Applied! R² = {cal['r2']:.4f}")
        else:
            st.warning(f"Applied! R² = {cal['r2']:.4f} (Warning: R² is meaningless with only 2 points.)")
        st.info(f"E = {cal['a']:.3f} C + ({cal['b']:.3f})")

    st.markdown("---")
    st.markdown("### 🔍 Peak Detection")
    if st.button("Detect Peaks"):
        if 'spectrum' in st.session_state:
            idx = detect_peaks(st.session_state['spectrum']['counts'])
            st.session_state['peaks'] = idx
        else:
            st.warning("Load data first.")

    st.markdown("---")
    st.markdown("### ☢️ Identification Settings")
    tolerance = st.slider("Energy Tolerance (± keV)", 0.5, 5.0, 2.0, 0.5)

if 'spectrum' in st.session_state:
    sp = st.session_state['spectrum']
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("### 📊 Pulse Height Spectrum")
        fig = go.Figure()
        
        if 'calibration' in st.session_state:
            cal = st.session_state['calibration']
            x_data = apply_calibration(sp["channels"], cal['a'], cal['b'])
            x_title = "Energy (keV)"
        else:
            x_data = sp["channels"]
            x_title = "Channel Number"

        fig.add_trace(go.Scattergl(
            x=x_data, y=sp["counts"], mode="lines", name="Raw Data",
            line=dict(color='#2980B9', width=1.2), fill='tozeroy', fillcolor='rgba(41, 128, 185, 0.1)'
        ))
        
        if 'peaks' in st.session_state:
            peak_idx = st.session_state['peaks']
            fig.add_trace(go.Scatter(
                x=x_data[peak_idx], y=sp["counts"][peak_idx], mode="markers", name="Detected Peaks",
                marker=dict(color='#E74C3C', size=10, symbol='triangle-up', line=dict(width=1, color='black'))
            ))
        
        fig.update_layout(
            template="plotly_white", plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
            xaxis_title=x_title, yaxis_title="Counts", height=450,
            hovermode="x unified"
        )
        st.plotly_chart(fig, use_container_width=True)
        
    with col2:
        st.markdown("### 🔬 Analysis Status")
        if 'calibration' in st.session_state: st.success("Calibration applied.")
        if 'peaks' in st.session_state: st.info(f"Peaks Detected: {len(st.session_state['peaks'])}")

if 'peaks' in st.session_state and 'spectrum' in st.session_state:
    st.markdown("### 📋 Peak Analysis Table")
    peak_data = []
    peak_energies = []
    
    for idx in st.session_state['peaks']:
        ch = sp["channels"][idx]
        cnt = sp["counts"][idx]
        fw_ch = fwhm_in_samples(sp["counts"], idx)
        
        if 'calibration' in st.session_state:
            en = apply_calibration([ch], cal['a'], cal['b'])[0]
            peak_energies.append(en)
            en_str = f"{en:.2f}"
            fw_str = f"{fw_ch * cal['a']:.2f}"
        else:
            en_str = "N/A"
            fw_str = "N/A"
            
        peak_data.append({
            "Channel": int(ch),
            "Energy (keV)": en_str,
            "Height (Counts)": int(cnt),
            "FWHM (Ch)": round(fw_ch, 2),
            "FWHM (keV)": fw_str
        })
        
    st.dataframe(pd.DataFrame(peak_data), use_container_width=True)

    if 'calibration' in st.session_state and len(peak_energies) > 0:
        st.markdown("---")
        st.markdown("### ☢️ Radionuclide Identification Results")
        try:
            library = load_library("data/reference_library.json")
            matches = match_radionuclides(peak_energies, library, tolerance_kev=tolerance)
            
            if matches:
                for m in matches:
                    if m['status'] == "Strong Evidence":
                        st.success(f"✅ **CONFIRMED: {m['nuclide']}**")
                    else:
                        st.warning(f"⚠️ **POSSIBLE: {m['nuclide']}**")
                        
                    df_matches = pd.DataFrame(m['matches'])
                    df_matches.columns = ["Reference (keV)", "Detected (keV)", "Diff (keV)"]
                    st.dataframe(df_matches, use_container_width=True)
            else:
                st.error("❌ No known radionuclides matched.")
        except Exception as e:
            st.error(f"Error: {e}")