import math
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Kalkulator Sizing PLTS & Audit Energi", layout="wide")

st.title("Kalkulator Sizing PLTS & Audit Energi")
st.caption("Estimasi awal kebutuhan kapasitas PLTS, penyimpanan energi, dan penghematan biaya.")

# Sidebar untuk parameter lokasi & asumsi teknis
st.sidebar.header("Parameter Sistem")
psh = st.sidebar.slider("Peak Sun Hours / PSH (jam/hari)", 2.5, 6.5, 4.5, 0.1)
pr = st.sidebar.slider("Performance Ratio / PR", 0.65, 0.90, 0.80, 0.01)
wp_modul = st.sidebar.number_input(
    "Daya per Modul Panel (Wp)", min_value=100, max_value=1000, value=550, step=5
)
v_sistem = st.sidebar.selectbox("Tegangan Sistem Baterai (V)", [12, 24, 48])
dod = st.sidebar.slider("Depth of Discharge / DoD Baterai", 0.40, 0.90, 0.80, 0.05)
autonomy_days = st.sidebar.number_input(
    "Hari Otonomi Baterai (Autonomy Days)", min_value=1, max_value=5, value=1, step=1
)
tarif_kwh = st.sidebar.number_input(
    "Tarif Listrik (Rp/kWh)", min_value=500.0, max_value=3000.0, value=1444.70, step=50.0
)
biaya_per_kwp = st.sidebar.number_input(
    "Estimasi Biaya per kWp (Rp)",
    min_value=5000000,
    max_value=30000000,
    value=12000000,
    step=500000,
)

# Input beban cepat oleh pengguna
st.subheader("1. Input Profil Beban Utama")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**Pencahayaan & Elektronik Ringan**")
    daya_lampu = st.number_input("Total Daya Lampu (W)", min_value=0, value=120, step=10)
    jam_lampu = st.number_input("Jam Nyala Lampu / Hari", min_value=0.0, max_value=24.0, value=8.0, step=0.5)

with col2:
    st.markdown("**Pendingin Ruangan (AC / Kipas)**")
    daya_ac = st.number_input("Total Daya AC / Kipas (W)", min_value=0, value=750, step=50)
    jam_ac = st.number_input("Jam Operasi AC / Hari", min_value=0.0, max_value=24.0, value=6.0, step=0.5)

with col3:
    st.markdown("**Beban Lainnya (Kulkas / Pompa / Kerja)**")
    daya_lain = st.number_input("Total Daya Beban Lain (W)", min_value=0, value=300, step=25)
    jam_lain = st.number_input("Jam Operasi Beban Lain / Hari", min_value=0.0, max_value=24.0, value=10.0, step=0.5)

# Perhitungan energi harian & bulanan (kWh)
energi_lampu = (daya_lampu * jam_lampu) / 1000.0
energi_ac = (daya_ac * jam_ac) / 1000.0
energi_lain = (daya_lain * jam_lain) / 1000.0

energi_kwh_hari = energi_lampu + energi_ac + energi_lain
energi_kwh_bulan = energi_kwh_hari * 30.0

# Perhitungan ukuran PLTS (kWp) & jumlah modul
kapasitas_kwp = energi_kwh_hari / (psh * pr) if (psh * pr) > 0 else 0.0
jumlah_modul = math.ceil((kapasitas_kwp * 1000.0) / wp_modul) if wp_modul > 0 else 0

# Perhitungan kapasitas baterai (kWh & Ah)
kapasitas_baterai_kwh = (energi_kwh_hari * autonomy_days) / dod if dod > 0 else 0.0
kapasitas_baterai_ah = (kapasitas_baterai_kwh * 1000.0) / v_sistem if v_sistem > 0 else 0.0

# Estimasi biaya & penghematan
estimasi_capex = kapasitas_kwp * biaya_per_kwp
hemat_bulanan = energi_kwh_bulan * tarif_kwh
hemat_tahunan = hemat_bulanan * 12.0
payback_tahun = (estimasi_capex / hemat_tahunan) if hemat_tahunan > 0 else 0.0

st.divider()
st.subheader("2. Ringkasan Hasil Sizing & Audit Energi")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Konsumsi Energi Harian", f"{energi_kwh_hari:.2f} kWh/hari")
m2.metric("Rekomendasi Kapasitas PLTS", f"{kapasitas_kwp:.2f} kWp", f"{jumlah_modul} modul ({wp_modul} Wp)")
m3.metric("Kapasitas Baterai", f"{kapasitas_baterai_kwh:.2f} kWh", f"{kapasitas_baterai_ah:.0f} Ah @ {v_sistem}V")
m4.metric("Estimasi Payback Period", f"{payback_tahun:.1f} tahun", f"Hemat Rp {hemat_bulanan:,.0f}/bln")

st.info(
    f"Perkiraan investasi awal (CAPEX): **Rp {estimasi_capex:,.0f}** | "
    f"Perkiraan tagihan/penghematan setara: **Rp {hemat_tahunan:,.0f}/tahun**."
)

st.subheader("3. Distribusi Beban Harian per Kategori")
df = pd.DataFrame(
    {
        "Kategori Beban": ["Pencahayaan", "AC / Kipas", "Beban Lainnya"],
        "Energi (kWh/hari)": [energi_lampu, energi_ac, energi_lain],
    }
)

st.dataframe(df, use_container_width=True, hide_index=True)
st.bar_chart(df.set_index("Kategori Beban")["Energi (kWh/hari)"])
