import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

# --- 1. KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="SQL Enterprise Dashboard with Filter",
    page_icon="🗄️",
    layout="wide"
)


# --- 2. FUNGSI AMBIL DATA DARI SQL ---
@st.cache_data
def load_data_from_sql():
    engine = create_engine("sqlite:///toko_retail.db")
    query = "SELECT * FROM performa_toko"
    df = pd.read_sql(query, con=engine)
    return df


# --- 3. JUDUL DASHBOARD ---
st.title("🗄️ SQL Enterprise Data Dashboard")
st.markdown("Aplikasi ini terhubung ke **Database SQLite** dan dilengkapi dengan fitur filter wilayah dinamis.")

# --- 4. MEMPROSES DATA ---
try:
    # Mengambil data master dari database
    data_master = load_data_from_sql()

    # --- 5. SIDEBAR & FILTER INTERAKTIF ---
    st.sidebar.header("🔌 Pengaturan & Filter")
    st.sidebar.success("Status: Terkoneksi ke Database SQL")

    # NYONTEK TRIK SENIOR: Mengambil daftar wilayah unik langsung dari kolom database
    # Kita tambahkan pilihan "Semua Wilayah" di posisi paling atas dropdown
    list_wilayah = ["Semua Wilayah"] + list(data_master["Wilayah"].unique())

    # Membuat widget Dropdown Filter di Sidebar
    wilayah_terpilih = st.sidebar.selectbox("📍 Pilih Wilayah Analisis:", list_wilayah)

    # LOGIKA NYARING DATA (FILTERING)
    # Jika user memilih "Semua Wilayah", jangan disaring. Jika memilih wilayah tertentu, saring datanya.
    if wilayah_terpilih == "Semua Wilayah":
        data_penjualan = data_master
    else:
        data_penjualan = data_master[data_master["Wilayah"] == wilayah_terpilih]

    # Tombol kecil buat intip data yang sudah ter-filter di sidebar
    with st.sidebar.expander(f"🔍 Intip Data {wilayah_terpilih}"):
        st.dataframe(data_penjualan)

    # --- 6. GRID LAYOUT UNTUK KPI (Merespons Filter) ---
    st.markdown(f"### 🎯 Key Performance Indicators (KPI) - {wilayah_terpilih}")
    kolom1, kolom2, kolom3 = st.columns(3)

    # Angka ini sekarang dinamis mengikuti hasil filter!
    total_revenue = data_penjualan["Penjualan"].sum()
    total_qty = len(data_penjualan)

    with kolom1:
        st.metric(label="💰 Total Pendapatan", value=f"Rp {total_revenue:,}")
    with kolom2:
        st.metric(label="📦 Total Produk Terjual", value=f"{total_qty} Pcs")
    with kolom3:
        st.metric(label="👥 Pelanggan Baru", value="89 Orang")

    st.markdown("---")
    st.markdown("### 📊 Analisis Tren & Performa Produk")

    # --- 7. MEMBUAT TABS UNTUK GRAFIK (Merespons Filter) ---
    tab_tren, tab_kategori = st.tabs(["📈 Tren Penjualan", "📦 Performa Kategori"])

    with tab_tren:
        st.subheader(f"Grafik Tren Penjualan Bulanan ({wilayah_terpilih})")
        chart_data_bulan = data_penjualan.groupby("Bulan")["Penjualan"].sum().reset_index()
        st.bar_chart(data=chart_data_bulan, x="Bulan", y="Penjualan", color="#29B6F6")

    with tab_kategori:
        st.subheader(f"Total Penjualan Berdasarkan Kategori ({wilayah_terpilih})")
        chart_data_kategori = data_penjualan.groupby("Kategori")["Penjualan"].sum().reset_index()
        st.bar_chart(data=chart_data_kategori, x="Kategori", y="Penjualan", color="#FF7043")

        # AI Insight Otomatis yang ikut berubah secara dinamis!
        st.markdown("---")
        st.markdown("### 💡 AI Data Analyst Insight")

        if not chart_data_kategori.empty:
            idx_tertinggi = chart_data_kategori["Penjualan"].idxmax()
            kategori_top = chart_data_kategori.loc[idx_tertinggi, "Kategori"]
            nilai_top = chart_data_kategori.loc[idx_tertinggi, "Penjualan"]

            st.write(
                f"🎯 **Produk Unggulan:** Di wilayah **{wilayah_terpilih}**, kategori **{kategori_top}** adalah kontributor pendapatan terbesar dengan total omzet **Rp {nilai_top:,}**.")
        else:
            st.write("Data tidak tersedia untuk wilayah ini.")

    st.toast(f"Data berhasil difilter: {wilayah_terpilih}", icon="📍")

except Exception as e:
    st.error(f"❌ Gagal memproses data: {e}")