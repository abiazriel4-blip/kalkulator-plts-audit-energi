import math
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Kalkulator Sizing PLTS & Audit Energi", layout="wide")

st.title("Kalkulator Sizing PLTS & Audit Energi")
st.caption("Estimasi awal kebutuhan kapasitas PLTS, penyimpanan energi, dan penghematan biaya.")

# Sidebar untuk parameter lokasi & asumsi teknis
st.sidebar.header("Parameter Sistem")
psh = st.sidebar.slider("Peak Sun Hours / PSH (jam/hari)", 2.5, 6.5, 4.5, 0.1)
pr = st.sidebar.slider("Performance Ratio / PR", 0.65, 0.90, 0.80, 0.01)
wp_modul = st.sidebar.number_input("Daya per Modul Panel (Wp)", min_value=100, max_value=1000, value=550, step=50)
v_sistem = st.sidebar.selectbox("Tegangan Sistem Baterai (V)", [12, 24, 48])
dod = st.sidebar.slider("Depth of Discharge / DoD Baterai", 0.40, 0.90, 0.80, 0.05)
tarif_kwh = st.sidebar.number_input("Tarif Listrik (Rp/kWh)", min_value=500.0, max_value=3000.0, value=1444.70, step=50.0)
biaya_per_kwp = st.sidebar.number_input("Estimasi Biaya per kWp (Rp)", min_value=5000000, max_value=30000000, value=12000000, step=500000)

# Input beban cepat oleh pengguna
st.subheader("1. Input Profil Beban Utama")
col1, col2, col3 = st.columns(3)
with col1:
    daya_lampu = st.number_input("Total Daya Lampu (Watt)", min_value=0, value=40, step=10)
    jam_lampu = st.number_input("Jam Nyala Lampu / Hari", min_value=0.0, max_value=24.0, value=6.0, step=0.5)
with col2:
    daya_pendingin = st.number_input("Daya Kipas / AC / Kulkas (Watt)", min_value=0, value=115, step=10)
    jam_pendingin = st.number_input("Jam Nyala Beban Pendingin / Hari", min_value=0.0, max_value=24.0, value=12.0, step=0.5)
with col3:
    daya_lain = st.number_input("Daya Elektronik Lain / Perangkat Kerja (Watt)", min_value=0, value=65, step=10)
    jam_lain = st.number_input("Jam Nyala Elektronik Lain / Hari", min_value=0.0, max_value=24.0, value=5.0, step=0.5)

df = pd.DataFrame([
    {"Kategori Beban": "Penerangan", "Daya (W)": daya_lampu, "Jam/Hari": jam_lampu, "Energi (kWh/hari)": (daya_lampu * jam_lampu) / 1000},
    {"Kategori Beban": "Kipas / AC / Kulkas", "Daya (W)": daya_pendingin, "Jam/Hari": jam_pendingin, "Energi (kWh/hari)": (daya_pendingin * jam_pendingin) / 1000},
    {"Kategori Beban": "Elektronik Lain", "Daya (W)": daya_lain, "Jam/Hari": jam_lain, "Energi (kWh/hari)": (daya_lain * jam_lain) / 1000},
])

energi_kwh_hari = df["Energi (kWh/hari)"].sum()
energi_kwh_bulan = energi_kwh_hari * 30
kapasitas_kwp = energi_kwh_hari / (psh * pr) if (psh * pr) > 0 else 0
jumlah_modul = math.ceil((kapasitas_kwp * 1000) / wp_modul) if wp_modul > 0 else 0
kapasitas_kwp_aktual = (jumlah_modul * wp_modul) / 1000
kapasitas_baterai_kwh = energi_kwh_hari / dod if dod > 0 else 0
kapasitas_baterai_ah = (kapasitas_baterai_kwh * 1000) / v_sistem
estimasi_capex = kapasitas_kwp_aktual * biaya_per_kwp
hemat_bulan = energi_kwh_bulan * tarif_kwh
payback_tahun = estimasi_capex / (hemat_bulan * 12) if hemat_bulan > 0 else 0

st.subheader("2. Ringkasan Hasil Estimasi")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Konsumsi Harian", f"{energi_kwh_hari:.2f} kWh")
m2.metric("Kapasitas PLTS", f"{kapasitas_kwp_aktual:.2f} kWp", f"{jumlah_modul} modul")
m3.metric("Estimasi Biaya Awal", f"Rp {estimasi_capex:,.0f}")
m4.metric("Perkiraan Payback", f"{payback_tahun:.1f} tahun")

st.write(f"**Kapasitas baterai acuan (1 hari otonomi):** {kapasitas_baterai_kwh:.2f} kWh ({kapasitas_baterai_ah:.1f} Ah @ {v_sistem}V) | **Estimasi hemat bulanan:** Rp {hemat_bulan:,.0f}")

fig, ax = plt.subplots(figsize=(7, 3))
ax.bar(df["Kategori Beban"], df["Energi (kWh/hari)"])
ax.set_ylabel("kWh / hari")
ax.set_title("Distribusi Konsumsi Energi Harian")
st.pyplot(fig)
