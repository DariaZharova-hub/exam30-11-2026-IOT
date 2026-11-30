import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import requests

st.set_page_config(page_title="SwardSense Open Cloud", layout="wide")
st.title("🐑 SwardSense: Open Cloud Parasite-Risk & Grazing System")
st.markdown("**Student:** Daria Zharova | **Architecture:** Supabase S3 + PostgreSQL/PostGIS + Open Cloud")

st.info(
    "**Cloud GeoTIFF (EPSG:3059):** [ortho_rgb.tif](https://supabase.co) | "
    "**Live Farmer Push Channel:** [ntfy.sh/swardsense_farm_daria_2026](https://ntfy.sh/swardsense_farm_daria_2026)"
)

st.sidebar.header("Pasture & Sensor Simulation")
dung_density = st.sidebar.slider("Dung contamination density (%)", 10, 50, 28) / 100.0
sheep_west_bias = st.sidebar.slider("Flock grazing in West zone (%)", 50, 99, 98)

np.random.seed(42)
rows, cols = 20, 25
chm_raw = np.random.uniform(2.5, 11.5, size=(rows, cols))
dung_map = np.random.rand(rows, cols) > (1 - dung_density)
h_true = 1.12 * chm_raw + 0.8

risk_grid = np.where((h_true < 5.5) & dung_map, 0.95, np.where(h_true < 5.5, 0.50, 0.10))
high_risk_share = (risk_grid > 0.7).mean() * 100

sward_height = np.clip(np.tile(np.linspace(3.0, 12.5, cols), (rows, 1)) + np.random.normal(0, 0.5, (rows, cols)), 2.0, 14.0)
sheep_x = np.clip(np.random.normal(loc=5.0 if sheep_west_bias > 75 else 12.0, scale=2.5, size=350), 0, cols - 1)
sheep_y = np.clip(np.random.normal(loc=10.0, scale=4.5, size=350), 0, rows - 1)

col1, col2 = st.columns(2)
with col1:
    st.subheader("1. Parasite Risk Map (10×10m Grid, Paddock P03)")
    fig1, ax1 = plt.subplots(figsize=(7, 4))
    im1 = ax1.imshow(risk_grid, cmap='RdYlGn_r', vmin=0, vmax=1)
    plt.colorbar(im1, ax=ax1, label='Infection Risk (0..1)')
    ax1.set_xlabel("Cells X (10m)")
    ax1.set_ylabel("Cells Y (10m)")
    st.pyplot(fig1)

with col2:
    st.subheader("2. Grazing Balance & SmartFlock GPS Telemetry")
    fig2, ax2 = plt.subplots(figsize=(7, 4))
    ax2.imshow(sward_height, cmap='YlGn', vmin=2, vmax=13)
    ax2.scatter(sheep_x, sheep_y, c='blue', alpha=0.5, s=20, label='SmartFlock GPS (30 min)')
    ax2.axvline(x=12.5, color='red', linestyle='--', label='Grazing boundary')
    ax2.legend(loc="lower right")
    st.pyplot(fig2)

st.subheader("3. Veterinary Blood Tests (D4) & Live Weather Telemetry (D3)")
c1, c2, c3 = st.columns(3)
c1.metric("High-Risk Pasture Area", f"{high_risk_share:.1f}%", "Move group if >15%")
c2.metric("Critical Sheep (LV0123456789012)", "PCV: 17%", "Isolate (<19%)", delta_color="inverse")
c3.metric("Weather (Riga, Europe/Riga)", "-1.5°C | Wind 4.2 m/s", "Cold Alert: Heat Barn", delta_color="inverse")

west_avg = sward_height[:, :10].mean()
east_avg = sward_height[:, 15:].mean()
ungrazed_pct = (sward_height > 9.5).mean() * 100

summary_report = (
    f"SWARDSENSE UNIFIED FARM REPORT (Paddock P03):\n"
    f"1. PARASITE RISK: {high_risk_share:.1f}% high-risk cells. Exclude red zones.\n"
    f"2. GRAZING BALANCE: West overgrazed ({west_avg:.1f} cm, {sheep_west_bias}% GPS), East UNTOUCHED ({ungrazed_pct:.0f}% unused, {east_avg:.1f} cm) -> Guide flock to East end!\n"
    f"3. HEALTH (D4): Sheep LV0123456789012 PCV=17% (<19%) -> Isolate & call vet!\n"
    f"4. WEATHER (D3): -1.5°C -> Cold warning! Turn on barn heating/stove."
)

if st.button("🚨 Send Live Alert to Farmer (ntfy.sh)"):
    requests.post(
        "/".join(["https:/", "ntfy.sh", "swardsense_farm_daria_2026"]),
        data=summary_report.encode("utf-8"),
        headers={"Title": "SwardSense Open Cloud Alert", "Priority": "high", "Tags": "sheep,warning"}
    )
    st.success("Alert sent to https://ntfy.sh/swardsense_farm_daria_2026!")
