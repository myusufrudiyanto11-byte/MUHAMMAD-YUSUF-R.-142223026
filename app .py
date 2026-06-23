import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Kerja Praktik – Hoist Crane",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .hero-banner {
        background: linear-gradient(135deg, #0f2d54 0%, #1a5276 60%, #2e86c1 100%);
        border-radius: 16px; padding: 2rem 2.5rem; margin-bottom: 1.5rem;
        color: white;
    }
    .hero-banner h1 { font-size: 1.9rem; font-weight: 700; margin: 0 0 0.3rem; }
    .hero-banner p  { font-size: 0.95rem; opacity: 0.85; margin: 0; }

    .kpi-box {
        background: white; border-radius: 12px; padding: 1.1rem 1.3rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-top: 4px solid #2e86c1; text-align: center;
    }
    .kpi-num  { font-size: 2rem; font-weight: 700; color: #0f2d54; }
    .kpi-label{ font-size: 0.78rem; color: #555; margin-top: 0.1rem; }

    .section-title {
        font-size: 1.15rem; font-weight: 700; color: #0f2d54;
        border-left: 5px solid #2e86c1; padding-left: 0.7rem; margin: 1.2rem 0 0.8rem;
    }
    .info-pill {
        display: inline-block; background: #eaf3fb; color: #0f2d54;
        border-radius: 20px; padding: 0.25rem 0.8rem; font-size: 0.8rem;
        font-weight: 600; margin: 0.15rem;
    }
    .risk-card {
        border-radius: 10px; padding: 0.9rem 1.1rem; margin-bottom: 0.5rem;
        font-size: 0.85rem; border-left: 5px solid transparent;
    }
    .risk-tinggi { background:#fdecea; border-color:#c0392b; }
    .risk-sedang { background:#fef9e7; border-color:#f39c12; }
    .risk-rendah { background:#eafaf1; border-color:#27ae60; }

    section[data-testid="stSidebar"] { background: linear-gradient(180deg,#0f2d54,#1a5276); }
    section[data-testid="stSidebar"] * { color: #d6eaf8 !important; }
    section[data-testid="stSidebar"] .stSelectbox > div > div { background:#1a5276 !important; }

    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0; padding: 0.4rem 1rem;
        font-weight: 600; color: #1a5276;
    }
    .stTabs [aria-selected="true"] { background: #2e86c1 !important; color: white !important; }

    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── COLOUR PALETTE ─────────────────────────────────────────────────────────────
C = dict(
    navy="#0f2d54", blue="#2e86c1", sky="#5dade2", light="#aed6f1",
    red="#c0392b", orange="#e67e22", green="#27ae60", grey="#bdc3c7",
)
SEQ = [C["navy"], C["blue"], C["sky"], C["light"], C["orange"], C["green"]]

# ═══════════════════════════════════════════════════════════════════════════════
# DATA
# ═══════════════════════════════════════════════════════════════════════════════

JAM_KERJA = pd.DataFrame({
    "No": range(1, 9),
    "Hari": ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu","Tanggal Merah"],
    "Jam Kerja": ["08.00–16.00","08.00–16.00","08.00–16.00","08.00–16.00",
                  "08.00–16.00","08.00–13.00","–","–"],
    "Status": ["Aktif","Aktif","Aktif","Aktif","Aktif","Aktif","Libur","Libur"],
    "Durasi (jam)": [8, 8, 8, 8, 8, 5, 0, 0],
})

LOG_KEGIATAN = pd.DataFrame({
    "No": range(1, 47),
    "Kegiatan / Permasalahan": [
        "Hoist crane mati total; kabel push button ketarik putus",
        "Hoist crane mati total; MCB kontrol trip",
        "Panel berasap, trafo terbakar",
        "Kabel konslet dan arah utara bermasalah, platina kontaktor aus",
        "Trafo terbakar",
        "Arah barat-timur bermasalah",
        "Motor samping lepas",
        "Hoist crane mati",
        "Hoist crane mati",
        "Motor samping lepas",
        "Hoist crane konslet",
        "Hoist crane arah selatan tidak bisa",
        "Overhoul motor hoist crane hotdip",
        "Arah naik rewel",
        "Hoist crane kanan kiri bermasalah",
        "Motor samping mati sebelah",
        "Progres pemasangan motor traveling",
        "Roda hoist crane anjlok",
        "Hoist crane mati",
        "Naik turun mati; trip overload platina kontaktor aus",
        "Arah timur barat macet; kabel motor putus 1",
        "Push button rusak",
        "Motor samping mati 1; kabel putus 1",
        "Progres lepas motor samping",
        "Kabel power konslet",
        "Kabel power konslet",
        "Copot motor samping yang akan diganti",
        "Preparing motor yang akan dipasang",
        "Motor samping lepas",
        "Progres penggantian motor",
        "Hoist crane mati",
        "Kabel power putus 1 phase",
        "Naik turun tidak bisa",
        "Motor samping suara kasar",
        "Motor naik turun bermasalah",
        "4 arah tidak bisa",
        "Kabel power putus ketarik",
        "Hoist crane mati",
        "Hoist crane mati",
        "Motor samping mati 1",
        "Overhoul motor samping",
        "Naik turun tidak bisa",
        "Hoist crane mati",
        "Tombol bermasalah",
        "Hoist crane mati dan naik turun melorot",
        "Progress penggantian set kabel & push button baru",
    ],
    "Tindakan": [
        "Cek voltase power dan kontrol; perbaikan kabel push button yang putus",
        "Cek voltase power dan kontrol; perbaikan kabel kontrol yang terkelupas",
        "Cek panel, lepas trafo yang terbakar",
        "Perbaikan kabel konslet dan ganti kontaktor arah utara",
        "Pasang trafo",
        "As dinamo patah, bongkar dynamo",
        "Tap ulang lubang baut dan pasang dynamo",
        "Trip MCB, cek panel, perbaikan kabel konslet",
        "Sambung kabel power putus 1 phase",
        "Pasang motor samping",
        "Cek dan perbaikan kabel trafo",
        "Perbaikan kabel push button putus",
        "Overhoul motor",
        "Perbaikan kabel push button arah naik ketarik",
        "Pengajuan penggantian roda gigi dan motor traveling",
        "Sambung kabel motor putus; kondisi balak sudah tidak layak",
        "Pemasangan motor traveling",
        "Pengajuan penggantian unit set balak, roda, motor samping",
        "Perbaikan kabel kontrol yang konslet",
        "Ganti kontaktor SC N1 220v",
        "Sambung kabel",
        "Ganti dan pasang push button COB-63",
        "Sambung kabel",
        "On progress",
        "Sambung kembali kabel",
        "Sambung kembali kabel, rakit motor hotdip",
        "Copot motor samping",
        "Persiapan motor baru",
        "Progres lepas motor samping dan dudukan untuk penggantian unit baru",
        "Pengelasan dan pemasangan 2 unit motor samping baru",
        "Perbaikan kabel konslet",
        "Penggantian 20m kabel power 4x4mm²",
        "Penggantian kampas hoist crane",
        "Bongkar dan las ulang dudukan motor",
        "Bongkar dan overhoul di bengkel; menunggu sparepart",
        "Perbaikan kabel kontrol putus dan ganti push button pecah",
        "Perbaikan dan penggantian kabel 5 meter 4x4mm²",
        "Ganti dan pasang power connector KYEC 1 set",
        "Perbaikan kabel konslet",
        "Bongkar dan lepas motor untuk penggantian gear; belum selesai",
        "On progress",
        "Perbaikan kabel overload putus",
        "Perbaikan kabel kontrol konslet",
        "Pengecekan tombol remote dan pengajuan penggantian kabel dan push button",
        "Perbaikan kabel konslet dan setel kampas",
        "Pemasangan set kabel dan push button baru",
    ],
    "Kategori": [
        "Kelistrikan","Kelistrikan","Kelistrikan","Kelistrikan","Kelistrikan",
        "Motor/Dinamo","Motor/Dinamo","Kelistrikan","Kelistrikan","Motor/Dinamo",
        "Kelistrikan","Kelistrikan","Overhaul","Kelistrikan","Mekanik",
        "Motor/Dinamo","Motor/Dinamo","Mekanik","Kelistrikan","Kelistrikan",
        "Motor/Dinamo","Kelistrikan","Motor/Dinamo","Motor/Dinamo","Kelistrikan",
        "Kelistrikan","Motor/Dinamo","Motor/Dinamo","Motor/Dinamo","Motor/Dinamo",
        "Kelistrikan","Kelistrikan","Mekanik","Motor/Dinamo","Motor/Dinamo",
        "Kelistrikan","Kelistrikan","Kelistrikan","Kelistrikan","Motor/Dinamo",
        "Overhaul","Kelistrikan","Kelistrikan","Kelistrikan","Kelistrikan","Overhaul",
    ],
})

KATEGORI_KERUSAKAN = pd.DataFrame({
    "Kategori": ["Sistem Kelistrikan & Kontrol","Sistem Penggerak (Motor/Dinamo)","Sistem Mekanik","Overhaul & Penggantian Unit"],
    "Jumlah": [24, 14, 5, 3],
    "Persentase": [52.2, 30.4, 10.9, 6.5],
})

KOMPONEN = pd.DataFrame({
    "Komponen": ["Kabel listrik (power & kontrol)","Motor listrik (dinamo)","Kontaktor & komponen panel","Sistem mekanik","Push button & pendant"],
    "Jumlah Kasus": [15, 14, 7, 5, 4],
    "Persentase": [32.6, 30.4, 15.2, 10.9, 8.7],
    "Penyebab Dominan": [
        "Tidak ada proteksi routing; tertarik/terjepit komponen bergerak",
        "Baut pengikat longgar; tidak ada PM untuk pengencangan berkala",
        "Frekuensi switching tinggi; beban lebih pada trafo kontrol",
        "Keausan normal tanpa PM; overload berulang",
        "Operator menarik crane melalui kabel pendant (tidak sesuai SOP)",
    ],
})

CORRECTIVE_TYPE = pd.DataFrame({
    "Jenis": ["Immediate (Darurat)", "Deferred (Tertunda/Overhaul)"],
    "Jumlah": [41, 5],
    "Persen": [89.1, 10.9],
})

STRATEGI_PM = pd.DataFrame({
    "Strategi": ["Breakdown/Corrective","Preventive Maintenance","Predictive Maintenance","TPM","RCM"],
    "Skor Biaya (1-5)": [1, 3, 4, 4, 5],
    "Skor Efektivitas (1-5)": [2, 4, 5, 5, 5],
    "Skor Kompleksitas (1-5)": [1, 2, 4, 4, 5],
    "Basis Tindakan": ["Setelah kerusakan","Jadwal berkala","Kondisi aktual","Seluruh organisasi","Analisis FMEA"],
    "Keunggulan": ["Biaya perencanaan rendah; sederhana","Mengurangi downtime; perpanjang umur pakai","Efisien; hanya saat tanda kerusakan terdeteksi","Meningkatkan OEE; operator ikut bertanggung jawab","Terstruktur; berbasis risiko dan keandalan"],
    "Kelemahan": ["Downtime tidak terprediksi; biaya darurat tinggi","Biaya inspeksi rutin; risiko ganti komponen masih layak","Butuh alat monitoring khusus dan SDM terlatih","Perubahan budaya kerja; pelatihan intensif semua lini","Kompleks; butuh data historis lengkap"],
})

HIRARC = pd.DataFrame({
    "No": range(1, 8),
    "Kegiatan Perawatan": [
        "Perbaikan komponen kelistrikan (kontaktor, MCB, kabel, trafo)",
        "Penggantian wire rope pada drum",
        "Inspeksi struktur girder & runway di ketinggian",
        "Penggantian kampas rem (brake pad)",
        "Pelumasan gearbox dan wire rope",
        "Pengujian limit switch & overload protection",
        "Kegiatan perawatan di area produksi (bising)",
    ],
    "Identifikasi Bahaya": [
        "Sengatan listrik (electric shock) 380V","Terpukul/tergores ujung wire rope",
        "Terjatuh dari ketinggian (>5 m)","Paparan debu asbestos; terjepit mekanisme rem",
        "Terpeleset tumpahan oli/grease","Crane bergerak tidak terkendali saat pengujian",
        "Paparan kebisingan mesin produksi (>85 dB)",
    ],
    "Potensi Dampak": [
        "Kematian / luka bakar berat","Luka sayat / amputasi jari",
        "Kematian / cacat permanen","Gangguan pernafasan; cedera tangan",
        "Luka memar / iritasi kulit dan mata","Luka benturan berat / patah tulang",
        "Gangguan pendengaran permanen (NIHL)",
    ],
    "S": [5, 4, 5, 3, 2, 4, 3],
    "L": [3, 3, 2, 3, 4, 2, 5],
    "R": [15, 12, 10, 9, 8, 8, 15],
    "Tingkat Risiko": ["Tinggi","Sedang","Sedang","Sedang","Sedang","Sedang","Tinggi"],
    "Pengendalian Risiko": [
        "LOTO wajib; sarung tangan isolasi 1000V; ukur tegangan sebelum bekerja",
        "Sarung tangan anti-potong; LOTO; dua teknisi saat penggantian",
        "Full body harness; anchor point tersertifikasi; buddy system",
        "Masker respirator N95; LOTO; sarung tangan mekanik",
        "Sarung tangan nitrile; kacamata safety; bersihkan tumpahan segera",
        "Pasang barrier; komunikasi radio antar teknisi",
        "Earplug wajib; rotasi kerja batasi durasi paparan",
    ],
})

DATA_WHY = {
    "Sistem Kelistrikan & Kontrol": [
        ("Kabel listrik sering konslet dan putus", [
            "Kabel tidak terlindungi dan tertarik oleh gerakan crane atau operator",
            "Tidak ada pelindung routing kabel (cable tray/conduit) pada unit hoist crane",
            "Belum ada standar pemasangan dan inspeksi berkala kondisi kabel",
            "Sistem perawatan masih bersifat reaktif, tidak ada PM terjadwal untuk kabel", ""]),
        ("MCB kontrol sering trip", [
            "Terjadi arus lebih akibat kabel konslet atau beban berlebih",
            "Tidak ada pengecekan rutin kondisi kabel dan beban rangkaian kontrol",
            "Tidak ada jadwal PM yang mencakup pemeriksaan sistem kelistrikan", "", ""]),
        ("Kontaktor cepat aus dan terbakar", [
            "Frekuensi switching sangat tinggi akibat operasi jogging oleh operator",
            "Tidak ada SOP yang membatasi frekuensi operasi switching",
            "Operator tidak mendapat pelatihan teknis dampak jogging terhadap kontaktor", "", ""]),
        ("Trafo kontrol 380/220V terbakar", [
            "Trafo menanggung beban berlebih (overload) secara terus-menerus",
            "Kapasitas trafo tidak dievaluasi ulang seiring peningkatan beban",
            "Tidak ada pemantauan suhu dan beban trafo secara berkala", "", ""]),
        ("Push button dan kabel pendant rusak/putus", [
            "Operator menarik posisi crane melalui kabel pendant, bukan melalui tombol",
            "Tidak ada SOP yang melarang penggunaan kabel pendant sebagai pegangan",
            "Pelatihan operator tidak mencakup prosedur penggunaan yang benar", "", ""]),
    ],
    "Sistem Penggerak (Motor/Dinamo)": [
        ("Dinamo/motor lepas dari dudukan", [
            "Baut pengikat dudukan motor longgar akibat getaran operasional",
            "Tidak ada jadwal PM untuk pengecekan dan pengencangan torsi baut dudukan",
            "Belum ada program PM terstruktur untuk seluruh unit hoist crane",
            "Sistem perawatan yang berjalan masih sepenuhnya reaktif", ""]),
        ("Dinamo/motor mati total", [
            "Kabel dinamo putus atau belitan terbakar akibat overload",
            "Kondisi kabel dan belitan motor tidak dipantau secara berkala",
            "Tidak ada jadwal inspeksi kondisi motor sebelum mencapai titik kritis", "", ""]),
        ("Kabel dinamo putus (kehilangan 1 phase)", [
            "Kabel tertarik atau terjepit saat motor bergerak/bergetar",
            "Tidak ada pelindung dan pengikat kabel (strain relief) pada jalur kabel motor",
            "Standar routing kabel motor belum ditetapkan", "", ""]),
        ("Bearing motor aus", [
            "Pelumasan bearing tidak dilakukan secara rutin",
            "Tidak ada jadwal penggantian grease bearing dalam program PM",
            "Komponen ini tidak masuk dalam checklist inspeksi bulanan", "", ""]),
    ],
    "Sistem Mekanik": [
        ("Roda gigi (gearbox) aus", [
            "Pelumasan oli gearbox tidak dilakukan sesuai jadwal",
            "Tidak ada jadwal penggantian oli gearbox yang terdokumentasi",
            "Pemeliharaan sistem mekanik belum masuk dalam program PM terjadwal", "", ""]),
        ("Kampas rem hoist habis → beban melorot", [
            "Kampas rem tidak diperiksa ketebalannya secara berkala",
            "Tidak ada standar minimum ketebalan kampas yang dijadikan acuan penggantian",
            "Pemeriksaan kampas rem tidak tercantum dalam checklist inspeksi rutin", "", ""]),
        ("Roda trolley anjlok dari rel", [
            "Roda mengalami keausan flens sehingga tidak dapat menahan posisi di rel",
            "Kondisi dan diameter roda tidak diperiksa secara berkala",
            "Tidak ada jadwal inspeksi alignment rel dan kondisi roda dalam program PM", "", ""]),
    ],
    "Overhaul & Penggantian Unit": [
        ("Overhaul dinamo diperlukan setelah kerusakan berulang", [
            "Kerusakan berulang pada dinamo menyebabkan keausan komponen internal",
            "Perbaikan hanya bersifat sementara tanpa penanganan akar masalah",
            "Tidak ada evaluasi kondisi keseluruhan dinamo setelah perbaikan berulang",
            "Belum ada program overhaul berkala berdasarkan jam operasi unit", ""]),
        ("Komponen mencapai kondisi tidak layak pakai lebih cepat", [
            "Keausan dipercepat oleh tidak adanya perawatan preventif rutin",
            "Tidak ada pencatatan umur pakai dan riwayat perbaikan per unit crane",
            "Keputusan penggantian tidak didasarkan pada data kondisi yang terstruktur", "", ""]),
        ("Proses penggantian unit membutuhkan waktu lama", [
            "Unit pengganti tidak selalu tersedia di gudang saat dibutuhkan",
            "Tidak ada manajemen stok spare part kritis (critical spare part list)",
            "Pengadaan spare part dilakukan secara reaktif setelah kerusakan terjadi", "", ""]),
    ],
}

# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🏗️ Dashboard KP")
    st.markdown("**Hoist Crane Maintenance**")
    st.markdown("Kerja Praktik – Teknik Industri")
    st.markdown("---")
    halaman = st.selectbox("📂 Navigasi", [
        "🏠 Beranda",
        "📅 Jadwal Kerja",
        "📋 Log Kegiatan",
        "📊 Analisis Kerusakan",
        "🔍 5 Why Analysis",
        "🛡️ K3 & HIRARC",
        "⚙️ Strategi Perawatan",
    ])
    st.markdown("---")
    st.markdown('<span class="info-pill">46 Total Kasus</span>', unsafe_allow_html=True)
    st.markdown('<span class="info-pill">4 Kategori</span>', unsafe_allow_html=True)
    st.markdown('<span class="info-pill">7 Risiko K3</span>', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# HELPER
# ═══════════════════════════════════════════════════════════════════════════════
def chart_defaults(fig, height=360):
    fig.update_layout(
        height=height, margin=dict(t=30, b=20, l=10, r=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#eaecee", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#eaecee", zeroline=False)
    return fig

# ═══════════════════════════════════════════════════════════════════════════════
# HALAMAN: BERANDA
# ═══════════════════════════════════════════════════════════════════════════════
if halaman == "🏠 Beranda":
    st.markdown("""
    <div class="hero-banner">
      <h1>🏗️ Dashboard Kerja Praktik</h1>
      <p>Analisis Perawatan & Perbaikan Hoist Crane &nbsp;|&nbsp; Program Studi Teknik Industri</p>
    </div>""", unsafe_allow_html=True)

    # KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    for col, num, label in zip(
        [k1, k2, k3, k4],
        ["46", "41", "52,2%", "2"],
        ["Total Kasus Kerusakan", "Kasus Perbaikan Darurat", "Dominasi Kelistrikan", "Item Risiko Tinggi K3"],
    ):
        col.markdown(f'<div class="kpi-box"><div class="kpi-num">{num}</div><div class="kpi-label">{label}</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<p class="section-title">📊 Distribusi & Tren Kerusakan</p>', unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1])

    # ── Donut chart distribusi kategori ──────────────────────────────────────
    with col_left:
        fig_donut = go.Figure(go.Pie(
            labels=KATEGORI_KERUSAKAN["Kategori"],
            values=KATEGORI_KERUSAKAN["Jumlah"],
            hole=0.55,
            marker=dict(colors=[C["navy"], C["blue"], C["sky"], C["light"]]),
            textinfo="percent+label",
            hovertemplate="%{label}<br>%{value} kasus (%{percent})<extra></extra>",
        ))
        fig_donut.add_annotation(text="<b>46</b><br>Kasus", x=0.5, y=0.5,
                                  font=dict(size=16, color=C["navy"]), showarrow=False)
        fig_donut.update_layout(title="Distribusi Kategori Kerusakan", showlegend=True,
                                 height=340, margin=dict(t=40,b=10,l=10,r=10),
                                 paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_donut, use_container_width=True)

    # ── Grouped bar: kategori vs komponen utama ───────────────────────────────
    with col_right:
        fig_bar = px.bar(
            KOMPONEN.sort_values("Jumlah Kasus", ascending=True),
            x="Jumlah Kasus", y="Komponen",
            orientation="h",
            text="Jumlah Kasus",
            color="Jumlah Kasus",
            color_continuous_scale=[[0,"#aed6f1"],[1,"#0f2d54"]],
            title="Jumlah Kasus per Komponen",
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_coloraxes(showscale=False)
        chart_defaults(fig_bar, 340)
        st.plotly_chart(fig_bar, use_container_width=True)

    # ── Simulasi tren kasus per 10-kasus periode ──────────────────────────────
    st.markdown('<p class="section-title">📈 Tren Kumulatif Kasus Kerusakan</p>', unsafe_allow_html=True)
    periode = [f"Periode {i}" for i in range(1, 6)]
    kumulatif = [9, 18, 28, 38, 46]
    immediate_kum = [8, 16, 25, 35, 41]
    deferred_kum  = [1,  2,  3,  3,  5]

    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(x=periode, y=kumulatif, name="Total Kumulatif",
        mode="lines+markers", line=dict(color=C["navy"], width=3),
        marker=dict(size=9), fill="tozeroy", fillcolor="rgba(46,134,193,0.08)"))
    fig_trend.add_trace(go.Scatter(x=periode, y=immediate_kum, name="Immediate (Darurat)",
        mode="lines+markers", line=dict(color=C["red"], width=2, dash="dot"),
        marker=dict(size=7)))
    fig_trend.add_trace(go.Scatter(x=periode, y=deferred_kum, name="Deferred (Overhaul)",
        mode="lines+markers", line=dict(color=C["green"], width=2, dash="dot"),
        marker=dict(size=7)))
    chart_defaults(fig_trend, 300)
    fig_trend.update_layout(title="Tren Kumulatif Kasus per Periode")
    st.plotly_chart(fig_trend, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# HALAMAN: JADWAL KERJA
# ═══════════════════════════════════════════════════════════════════════════════
elif halaman == "📅 Jadwal Kerja":
    st.markdown('<div class="hero-banner"><h1>📅 Jadwal Kerja KP</h1><p>Shift Pagi – Hari Senin s.d. Sabtu</p></div>', unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])
    with col1:
        df_display = JAM_KERJA[["No","Hari","Jam Kerja","Status"]].copy()
        st.dataframe(df_display, use_container_width=True, hide_index=True)

    with col2:
        # Bar chart jam kerja per hari
        fig_jam = px.bar(
            JAM_KERJA[JAM_KERJA["Durasi (jam)"] > 0],
            x="Hari", y="Durasi (jam)",
            text="Durasi (jam)",
            color="Durasi (jam)",
            color_continuous_scale=[[0,"#aed6f1"],[1,"#0f2d54"]],
            title="Durasi Kerja per Hari (jam)",
        )
        fig_jam.update_traces(textposition="outside")
        fig_jam.update_coloraxes(showscale=False)
        chart_defaults(fig_jam, 340)
        st.plotly_chart(fig_jam, use_container_width=True)

    st.info("🕐 Total jam kerja aktif per minggu: **Senin–Jumat** 8 jam/hari + **Sabtu** 5 jam = **45 jam/minggu**")

# ═══════════════════════════════════════════════════════════════════════════════
# HALAMAN: LOG KEGIATAN
# ═══════════════════════════════════════════════════════════════════════════════
elif halaman == "📋 Log Kegiatan":
    st.markdown('<div class="hero-banner"><h1>📋 Log Kegiatan & Perbaikan</h1><p>46 Kasus Kerusakan yang Ditangani Selama Kerja Praktik</p></div>', unsafe_allow_html=True)

    # Filter
    col_f1, col_f2 = st.columns([2, 1])
    with col_f1:
        cari = st.text_input("🔍 Cari kegiatan / tindakan:", "")
    with col_f2:
        kat_filter = st.multiselect("Filter Kategori:", LOG_KEGIATAN["Kategori"].unique().tolist(),
                                     default=LOG_KEGIATAN["Kategori"].unique().tolist())

    df_log = LOG_KEGIATAN.copy()
    if cari:
        df_log = df_log[df_log["Kegiatan / Permasalahan"].str.contains(cari, case=False) |
                        df_log["Tindakan"].str.contains(cari, case=False)]
    df_log = df_log[df_log["Kategori"].isin(kat_filter)]

    st.markdown(f"Menampilkan **{len(df_log)}** dari **46** kasus")

    # Diagram distribusi kategori dari log
    fig_kat = px.histogram(df_log, x="Kategori", color="Kategori",
                            color_discrete_sequence=SEQ,
                            title="Distribusi Kasus pada Filter Aktif")
    fig_kat.update_layout(showlegend=False, height=230,
                           margin=dict(t=35,b=10,l=10,r=10),
                           paper_bgcolor="rgba(0,0,0,0)",
                           plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_kat, use_container_width=True)

    st.dataframe(df_log, use_container_width=True, hide_index=True, height=400)

# ═══════════════════════════════════════════════════════════════════════════════
# HALAMAN: ANALISIS KERUSAKAN
# ═══════════════════════════════════════════════════════════════════════════════
elif halaman == "📊 Analisis Kerusakan":
    st.markdown('<div class="hero-banner"><h1>📊 Analisis Kerusakan Hoist Crane</h1><p>Distribusi, Klasifikasi, dan Pola Kegagalan</p></div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📦 Per Kategori", "🔩 Per Komponen", "⚡ Jenis Corrective"])

    # ── TAB 1 ─────────────────────────────────────────────────────────────────
    with tab1:
        c1, c2 = st.columns(2)

        with c1:
            # Horizontal bar
            fig_hbar = px.bar(
                KATEGORI_KERUSAKAN.sort_values("Jumlah"),
                x="Jumlah", y="Kategori",
                orientation="h",
                text="Persentase",
                color="Kategori",
                color_discrete_sequence=[C["light"], C["sky"], C["blue"], C["navy"]],
                title="Jumlah Kasus per Kategori",
            )
            fig_hbar.update_traces(texttemplate="%{text}%", textposition="outside")
            fig_hbar.update_layout(showlegend=False)
            chart_defaults(fig_hbar, 320)
            st.plotly_chart(fig_hbar, use_container_width=True)

        with c2:
            # Treemap
            fig_tree = px.treemap(
                KATEGORI_KERUSAKAN,
                path=["Kategori"],
                values="Jumlah",
                color="Jumlah",
                color_continuous_scale=[[0,"#aed6f1"],[1,"#0f2d54"]],
                title="Treemap Proporsi Kerusakan",
            )
            fig_tree.update_coloraxes(showscale=False)
            fig_tree.update_layout(height=320, margin=dict(t=40,b=10,l=10,r=10))
            st.plotly_chart(fig_tree, use_container_width=True)

        st.dataframe(KATEGORI_KERUSAKAN, use_container_width=True, hide_index=True)

    # ── TAB 2 ─────────────────────────────────────────────────────────────────
    with tab2:
        c1, c2 = st.columns(2)

        with c1:
            fig_pk = px.bar(
                KOMPONEN.sort_values("Jumlah Kasus"),
                x="Jumlah Kasus", y="Komponen",
                orientation="h",
                text="Jumlah Kasus",
                color="Persentase",
                color_continuous_scale=[[0,"#aed6f1"],[1,"#0f2d54"]],
                title="Kasus per Komponen",
            )
            fig_pk.update_coloraxes(showscale=False)
            chart_defaults(fig_pk, 320)
            st.plotly_chart(fig_pk, use_container_width=True)

        with c2:
            # Pareto Chart
            df_pareto = KOMPONEN.sort_values("Jumlah Kasus", ascending=False).reset_index(drop=True)
            df_pareto["Kumulatif %"] = df_pareto["Jumlah Kasus"].cumsum() / df_pareto["Jumlah Kasus"].sum() * 100

            fig_pareto = make_subplots(specs=[[{"secondary_y": True}]])
            fig_pareto.add_trace(go.Bar(
                x=df_pareto["Komponen"], y=df_pareto["Jumlah Kasus"],
                name="Jumlah Kasus", marker_color=C["blue"],
            ), secondary_y=False)
            fig_pareto.add_trace(go.Scatter(
                x=df_pareto["Komponen"], y=df_pareto["Kumulatif %"],
                name="Kumulatif %", mode="lines+markers",
                line=dict(color=C["red"], width=2), marker=dict(size=8),
            ), secondary_y=True)
            fig_pareto.add_hline(y=80, line_dash="dash", line_color=C["orange"],
                                  annotation_text="80%", secondary_y=True)
            fig_pareto.update_yaxes(title_text="Jumlah Kasus", secondary_y=False)
            fig_pareto.update_yaxes(title_text="Kumulatif (%)", range=[0,110], secondary_y=True)
            fig_pareto.update_layout(title="Pareto Chart – Komponen Kerusakan",
                                      height=320, margin=dict(t=40,b=20,l=10,r=10),
                                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_pareto, use_container_width=True)

        st.dataframe(KOMPONEN, use_container_width=True, hide_index=True)

    # ── TAB 3 ─────────────────────────────────────────────────────────────────
    with tab3:
        c1, c2 = st.columns([1, 2])

        with c1:
            fig_pie2 = go.Figure(go.Pie(
                labels=CORRECTIVE_TYPE["Jenis"],
                values=CORRECTIVE_TYPE["Jumlah"],
                hole=0.45,
                marker=dict(colors=[C["red"], C["blue"]]),
                textinfo="percent+label",
            ))
            fig_pie2.update_layout(title="Proporsi Corrective Maintenance",
                                    height=300, margin=dict(t=40,b=10,l=10,r=10),
                                    paper_bgcolor="rgba(0,0,0,0)", showlegend=False)
            st.plotly_chart(fig_pie2, use_container_width=True)

        with c2:
            for _, row in CORRECTIVE_TYPE.iterrows():
                color = "risk-tinggi" if "Immediate" in row["Jenis"] else "risk-sedang"
                st.markdown(f"""<div class="risk-card {color}">
                <strong>{row['Jenis']}</strong> — {row['Jumlah']} kasus ({row['Persen']}%)
                </div>""", unsafe_allow_html=True)
            st.info("📌 **89,1%** kasus bersifat **darurat** → crane berhenti total, produksi terganggu langsung.")

# ═══════════════════════════════════════════════════════════════════════════════
# HALAMAN: 5 WHY
# ═══════════════════════════════════════════════════════════════════════════════
elif halaman == "🔍 5 Why Analysis":
    st.markdown('<div class="hero-banner"><h1>🔍 Analisis 5 Why</h1><p>Root Cause Analysis – Penelusuran Akar Penyebab Kerusakan</p></div>', unsafe_allow_html=True)

    kat_why = st.selectbox("Pilih Kategori:", list(DATA_WHY.keys()))

    # Ringkasan why-depth per masalah (bar kecil)
    items = DATA_WHY[kat_why]
    masalah_list = [m for m, _ in items]
    depth_list   = [sum(1 for w in whys if w) for _, whys in items]

    fig_depth = px.bar(
        x=masalah_list, y=depth_list,
        labels={"x": "", "y": "Kedalaman Why"},
        text=depth_list,
        color=depth_list,
        color_continuous_scale=[[0,"#aed6f1"],[1,"#0f2d54"]],
        title="Kedalaman Analisis per Masalah",
    )
    fig_depth.update_coloraxes(showscale=False)
    fig_depth.update_traces(textposition="outside")
    fig_depth.update_layout(height=210, margin=dict(t=40,b=10,l=10,r=10),
                             paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_depth, use_container_width=True)

    warna = [C["navy"], C["blue"], C["sky"], C["light"], "#d6eaf8"]
    label = ["Why 1","Why 2","Why 3","Why 4","Why 5"]

    for masalah, whys in items:
        with st.expander(f"🔴  {masalah}", expanded=False):
            cols = st.columns(5)
            for col, w, lbl, txt in zip(cols, warna, label, whys):
                with col:
                    if txt:
                        st.markdown(f"""<div style="background:{w};color:{'white' if w!=warna[4] else '#333'};
                        border-radius:10px;padding:0.7rem 0.6rem;font-size:0.77rem;min-height:110px">
                        <strong>{lbl}</strong><br><br>{txt}</div>""", unsafe_allow_html=True)
                    else:
                        st.markdown(f"""<div style="background:#eaecee;color:#aaa;
                        border-radius:10px;padding:0.7rem 0.6rem;font-size:0.77rem;min-height:110px;text-align:center">
                        <strong>{lbl}</strong><br><br>–</div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# HALAMAN: K3 & HIRARC
# ═══════════════════════════════════════════════════════════════════════════════
elif halaman == "🛡️ K3 & HIRARC":
    st.markdown('<div class="hero-banner"><h1>🛡️ K3 & Analisis HIRARC</h1><p>Hazard Identification, Risk Assessment & Risk Control</p></div>', unsafe_allow_html=True)

    # KPI risiko
    tinggi = HIRARC[HIRARC["Tingkat Risiko"]=="Tinggi"]
    sedang = HIRARC[HIRARC["Tingkat Risiko"]=="Sedang"]
    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="kpi-box" style="border-top-color:{C["red"]}"><div class="kpi-num" style="color:{C["red"]}">{len(tinggi)}</div><div class="kpi-label">Item Risiko TINGGI</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="kpi-box" style="border-top-color:{C["orange"]}"><div class="kpi-num" style="color:{C["orange"]}">{len(sedang)}</div><div class="kpi-label">Item Risiko SEDANG</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="kpi-box" style="border-top-color:{C["green"]}"><div class="kpi-num" style="color:{C["green"]}">0</div><div class="kpi-label">Item Risiko RENDAH</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    tab_a, tab_b, tab_c = st.tabs(["📐 Risk Matrix","📋 Tabel HIRARC","📊 Diagram Risiko"])

    # ── Risk Matrix Heatmap ────────────────────────────────────────────────────
    with tab_a:
        sev  = [1,2,3,4,5]
        like = [1,2,3,4,5]
        z = [[s*l for s in sev] for l in like]
        color_scale = [[0,"#c8e6c9"],[0.16,"#c8e6c9"],[0.16,"#fff9c4"],[0.48,"#fff9c4"],[0.48,"#ffcdd2"],[1,"#ffcdd2"]]
        txt = [[f"{s*l}" for s in sev] for l in like]

        fig_hm = go.Figure(go.Heatmap(
            z=z, x=[f"S={s}" for s in sev], y=[f"L={l}" for l in like],
            text=txt, texttemplate="%{text}",
            textfont=dict(size=14, color="black"),
            colorscale=color_scale,
            showscale=False,
            hoverongaps=False,
        ))
        fig_hm.update_layout(title="Risk Matrix (Likelihood × Severity)",
                              height=360, margin=dict(t=50,b=20,l=10,r=10),
                              xaxis=dict(side="top"), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_hm, use_container_width=True)
        st.caption("🟢 Rendah (1–4)  |  🟡 Sedang (5–12)  |  🔴 Tinggi (13–25)")

    # ── Tabel HIRARC ──────────────────────────────────────────────────────────
    with tab_b:
        risk_f = st.multiselect("Filter Risiko:", ["Tinggi","Sedang"], default=["Tinggi","Sedang"])
        df_h = HIRARC[HIRARC["Tingkat Risiko"].isin(risk_f)]

        def style_risk(row):
            if row["Tingkat Risiko"] == "Tinggi":
                return ["background-color:#fdecea"]*len(row)
            elif row["Tingkat Risiko"] == "Sedang":
                return ["background-color:#fef9e7"]*len(row)
            return [""]*len(row)

        st.dataframe(df_h.style.apply(style_risk, axis=1),
                     use_container_width=True, hide_index=True, height=350)

    # ── Diagram Risiko (Bubble / Scatter) ─────────────────────────────────────
    with tab_c:
        col_d1, col_d2 = st.columns(2)

        with col_d1:
            # Scatter S vs L, ukuran = R
            color_map = {"Tinggi": C["red"], "Sedang": C["orange"]}
            fig_sc = px.scatter(
                HIRARC, x="S", y="L", size="R",
                color="Tingkat Risiko",
                color_discrete_map=color_map,
                hover_name="Kegiatan Perawatan",
                text="No",
                title="Pemetaan Risiko (S × L)",
                labels={"S": "Severity", "L": "Likelihood"},
                size_max=50,
            )
            fig_sc.update_traces(textposition="top center")
            # Zona risiko
            fig_sc.add_shape(type="rect", x0=0.5, x1=3, y0=0.5, y1=3,
                              fillcolor="rgba(200,230,200,0.2)", line_color="green", line_dash="dot")
            fig_sc.add_shape(type="rect", x0=3, x1=5.5, y0=3, y1=5.5,
                              fillcolor="rgba(255,200,200,0.2)", line_color="red", line_dash="dot")
            chart_defaults(fig_sc, 340)
            st.plotly_chart(fig_sc, use_container_width=True)

        with col_d2:
            # Bar nilai R per kegiatan
            fig_r = px.bar(
                HIRARC.sort_values("R", ascending=False),
                x="R", y=HIRARC.sort_values("R", ascending=False)["Kegiatan Perawatan"].str[:30]+"…",
                orientation="h",
                color="Tingkat Risiko",
                color_discrete_map=color_map,
                text="R",
                title="Nilai Risiko (R) per Kegiatan",
            )
            fig_r.update_traces(textposition="outside")
            chart_defaults(fig_r, 340)
            fig_r.update_layout(yaxis_title="")
            st.plotly_chart(fig_r, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# HALAMAN: STRATEGI PERAWATAN
# ═══════════════════════════════════════════════════════════════════════════════
elif halaman == "⚙️ Strategi Perawatan":
    st.markdown('<div class="hero-banner"><h1>⚙️ Strategi Perawatan</h1><p>Perbandingan & Rekomendasi Pendekatan Maintenance</p></div>', unsafe_allow_html=True)

    tab_s1, tab_s2 = st.tabs(["📊 Perbandingan Strategi", "💡 Rekomendasi"])

    with tab_s1:
        col_s1, col_s2 = st.columns(2)

        with col_s1:
            # Radar Chart perbandingan
            kategori_radar = ["Biaya", "Efektivitas", "Kompleksitas"]
            fig_radar = go.Figure()
            for _, row in STRATEGI_PM.iterrows():
                fig_radar.add_trace(go.Scatterpolar(
                    r=[row["Skor Biaya (1-5)"], row["Skor Efektivitas (1-5)"], row["Skor Kompleksitas (1-5)"]],
                    theta=kategori_radar,
                    fill="toself",
                    name=row["Strategi"],
                    opacity=0.65,
                ))
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
                title="Radar Chart – Skor Strategi Perawatan",
                height=380, margin=dict(t=50,b=10,l=10,r=10),
                paper_bgcolor="rgba(0,0,0,0)",
                legend=dict(orientation="v", font=dict(size=10)),
            )
            st.plotly_chart(fig_radar, use_container_width=True)

        with col_s2:
            # Grouped bar biaya vs efektivitas
            fig_gbar = go.Figure()
            fig_gbar.add_trace(go.Bar(name="Skor Biaya",
                x=STRATEGI_PM["Strategi"], y=STRATEGI_PM["Skor Biaya (1-5)"],
                marker_color=C["sky"]))
            fig_gbar.add_trace(go.Bar(name="Skor Efektivitas",
                x=STRATEGI_PM["Strategi"], y=STRATEGI_PM["Skor Efektivitas (1-5)"],
                marker_color=C["navy"]))
            fig_gbar.add_trace(go.Bar(name="Skor Kompleksitas",
                x=STRATEGI_PM["Strategi"], y=STRATEGI_PM["Skor Kompleksitas (1-5)"],
                marker_color=C["orange"]))
            fig_gbar.update_layout(barmode="group", title="Perbandingan Skor per Dimensi")
            chart_defaults(fig_gbar, 340)
            st.plotly_chart(fig_gbar, use_container_width=True)

        st.dataframe(STRATEGI_PM[["Strategi","Basis Tindakan","Keunggulan","Kelemahan"]],
                     use_container_width=True, hide_index=True)

    with tab_s2:
        st.success("""
**Berdasarkan analisis 46 kasus kerusakan**, sistem perawatan saat ini masih **sepenuhnya reaktif (Corrective Maintenance)**.

**Rekomendasi Transisi Bertahap:**
1. 🔵 **Jangka Pendek** → Implementasi **Preventive Maintenance (PM)** dengan jadwal inspeksi mingguan/bulanan untuk kabel, baut, kampas rem, dan pelumasan.
2. 🟡 **Jangka Menengah** → Adopsi elemen **TPM** (operator ikut bertanggung jawab atas pengecekan harian unit).
3. 🟢 **Jangka Panjang** → Studi **RCM/Predictive Maintenance** berbasis data riwayat kerusakan yang telah terdokumentasi.
        """)

        # Roadmap diagram sederhana dengan scatter timeline
        timeline = pd.DataFrame({
            "Fase": ["PM – Inspeksi Kabel", "PM – Pelumasan Rutin", "PM – Pengecekan Baut", "TPM – Daily Check Operator", "RCM – Analisis FMEA"],
            "Mulai (bulan)": [0, 1, 1, 4, 9],
            "Selesai (bulan)": [12, 12, 12, 12, 18],
            "Strategi": ["Preventive","Preventive","Preventive","TPM","RCM"],
        })
        color_rmap = {"Preventive": C["blue"], "TPM": C["orange"], "RCM": C["green"]}
        fig_gant = go.Figure()
        for _, row in timeline.iterrows():
            fig_gant.add_trace(go.Bar(
                x=[row["Selesai (bulan)"] - row["Mulai (bulan)"]],
                y=[row["Fase"]],
                base=[row["Mulai (bulan)"]],
                orientation="h",
                marker_color=color_rmap[row["Strategi"]],
                name=row["Strategi"],
                showlegend=False,
                hovertemplate=f"{row['Fase']}<br>Bulan {row['Mulai (bulan)']}–{row['Selesai (bulan)']}<extra></extra>",
            ))
        for strat, col in color_rmap.items():
            fig_gant.add_trace(go.Bar(x=[0], y=[""], marker_color=col, name=strat, showlegend=True))
        fig_gant.update_layout(
            title="Roadmap Implementasi Strategi Perawatan",
            barmode="overlay", height=320,
            margin=dict(t=45,b=20,l=10,r=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(title="Bulan ke-", showgrid=True, gridcolor="#eaecee"),
            legend=dict(orientation="h", yanchor="bottom", y=1.05, x=0),
        )
        st.plotly_chart(fig_gant, use_container_width=True)

        st.info("📌 **Prioritas utama:** Sistem Kelistrikan & Kontrol (52,2% kasus) wajib masuk dalam program PM pertama.")
