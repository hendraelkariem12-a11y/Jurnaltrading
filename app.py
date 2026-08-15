from fpdf import FPDF
import pandas as pd
import requests
import streamlit as st

# ==========================================
# ⚙️ KONFIGURASI BOT TELEGRAM
# ==========================================
TOKEN_BOT = "8954780200:AAEojJdL86_v_8ohBMdxCAjwAQJcq9_SNec"
CHAT_ID = "7597996831"


def kirim_notif_telegram(status, lot, pips, usc, equity_baru):
    url = f"https://api.telegram.org/bot{TOKEN_BOT}/sendMessage"
    pesan_teks = (
        f"🚨 LAPORAN ENTRY TRADING BARU 🚨\n\n"
        f"📌 Status Trade : {status}\n"
        f"📊 Ukuran Lot    : {lot:.2f}\n"
        f"📏 Jarak Pips    : {pips:.1f} pips\n"
        f"💰 Profit / Loss : {usc:+.2f} USC\n"
        f"📈 Equity Terbaru: {equity_baru:,.2f} USC\n\n"
        f"Tetap jaga Risk Management & disiplin Rule Trading! 🚀"
    )
    payload = {"chat_id": CHAT_ID, "text": pesan_teks}
    try:
        res = requests.post(url, json=payload)
        return res.status_code == 200
    except Exception:
        return False


# ==========================================
# 📄 FUNGSI PEMBUAT FILE PDF
# ==========================================
def buat_pdf(modal_awal, equity_akhir, total_profit, growth, data_jurnal):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(
        0,
        10,
        "LAPORAN JURNAL TRADING MINGGUAN",
        new_x="LMARGIN",
        new_y="NEXT",
        align="C",
    )
    pdf.ln(5)

    pdf.set_font("Helvetica", "", 11)
    pdf.cell(
        0,
        7,
        f"Modal Awal      : {modal_awal:,.2f} USC",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.cell(
        0,
        7,
        f"Equity Akhir    : {equity_akhir:,.2f} USC",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.cell(
        0,
        7,
        f"Net Profit/Loss : {total_profit:+,.2f} USC",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.cell(
        0, 7, f"Growth (%)      : {growth:+.2f}%", new_x="LMARGIN", new_y="NEXT"
    )
    pdf.ln(8)

    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(230, 230, 230)
    pdf.cell(15, 8, "No", border=1, align="C", fill=True)
    pdf.cell(30, 8, "Status", border=1, align="C", fill=True)
    pdf.cell(30, 8, "Lot", border=1, align="C", fill=True)
    pdf.cell(35, 8, "Pips", border=1, align="C", fill=True)
    pdf.cell(40, 8, "USC", border=1, align="C", fill=True)
    pdf.cell(
        40,
        8,
        "Equity",
        border=1,
        new_x="LMARGIN",
        new_y="NEXT",
        align="C",
        fill=True,
    )

    pdf.set_font("Helvetica", "", 10)
    for idx, item in enumerate(data_jurnal, 1):
        status_clean = "TP" if "TP" in item["Status"] else "SL"
        pdf.cell(15, 7, str(idx), border=1, align="C")
        pdf.cell(30, 7, status_clean, border=1, align="C")
        pdf.cell(30, 7, f"{item['Lot']:.2f}", border=1, align="C")
        pdf.cell(35, 7, f"{item['Pips']:.1f}", border=1, align="C")
        pdf.cell(40, 7, f"{item['Net Profit (USC)']:+.2f}", border=1, align="C")
        pdf.cell(
            40,
            7,
            f"{item['Equity Akhir (USC)']:,.2f}",
            border=1,
            new_x="LMARGIN",
            new_y="NEXT",
            align="C",
        )

    return bytes(pdf.output())


# ==========================================
# 🌐 APLIKASI WEB STREAMLIT
# ==========================================
st.set_page_config(
    page_title="Jurnal Trading & Growth", page_icon="📈", layout="centered"
)

st.title("📈 Jurnal Trading & Account Growth")
st.caption(
    "Aplikasi pemantau perkembangan akun trading (USC) & pengelolaan risiko"
)
st.divider()

if "jurnal" not in st.session_state:
    st.session_state.jurnal = []

modal_awal = st.number_input(
    "Masukkan Modal Awal Mingguan (USC):",
    min_value=1.0,
    value=10000.0,
    step=100.0,
)

st.subheader("📝 Input Entry Trade Baru")

col1, col2 = st.columns(2)
with col1:
    status = st.selectbox("Hasil Trade:", ["TP 🎯", "SL ⚠️"])
    usc = st.number_input(
        "Profit / Loss (USC):",
        value=150.0,
        help="Gunakan angka positif untuk TP (misal: 150) dan negatif untuk SL (misal: -100)",
    )

with col2:
    lot = st.number_input("Ukuran Lot:", min_value=0.01, value=0.10, step=0.01)
    pips = st.number_input("Jarak Pips:", min_value=0.1, value=20.0, step=1.0)

if st.button("➕ Tambahkan ke Jurnal", type="primary"):
    equity_sebelumnya = (
        modal_awal
        if len(st.session_state.jurnal) == 0
        else st.session_state.jurnal[-1]["Equity Akhir (USC)"]
    )
    equity_baru = equity_sebelumnya + usc

    trade_baru = {
        "Status": status,
        "Lot": lot,
        "Pips": pips,
        "Net Profit (USC)": usc,
        "Equity Akhir (USC)": equity_baru,
    }
    st.session_state.jurnal.append(trade_baru)

    berhasil = kirim_notif_telegram(status, lot, pips, usc, equity_baru)

    if berhasil:
        st.success(
            "Transaksi berhasil ditambahkan & Notifikasi terkirim ke Telegram!"
        )
    else:
        st.warning(
            "Transaksi berhasil ditambahkan, tetapi gagal mengirim ke Telegram."
        )

st.divider()

st.subheader("📊 Laporan Perkembangan Akun")

if len(st.session_state.jurnal) > 0:
    equity_akhir = st.session_state.jurnal[-1]["Equity Akhir (USC)"]
    total_profit = equity_akhir - modal_awal
    growth = (total_profit / modal_awal) * 100

    m_col1, m_col2, m_col3 = st.columns(3)
    m_col1.metric("Equity Saat Ini", f"{equity_akhir:,.2f} USC")
    m_col2.metric("Total Net Profit/Loss", f"{total_profit:+,.2f} USC")
    m_col3.metric("Growth (%)", f"{growth:+.2f}%")

    st.write("### 📜 Rincian Transaksi")
    df = pd.DataFrame(st.session_state.jurnal)
    df.index = df.index + 1
    st.dataframe(df, use_container_width=True)

    st.write("### 💾 Simpan Data Jurnal")
    csv_data = df.to_csv(index=True, index_label="No").encode("utf-8")
    pdf_bytes = buat_pdf(
        modal_awal, equity_akhir, total_profit, growth, st.session_state.jurnal
    )

    col_btn1, col_btn2, col_btn3 = st.columns(3)
    with col_btn1:
        st.download_button(
            label="📥 Download CSV",
            data=csv_data,
            file_name="jurnal_trading_mingguan.csv",
            mime="text/csv",
        )
    with col_btn2:
        st.download_button(
            label="📄 Download PDF",
            data=pdf_bytes,
            file_name="laporan_jurnal_trading.pdf",
            mime="application/pdf",
        )
    with col_btn3:
        if st.button("🔄 Reset Jurnal"):
            st.session_state.jurnal = []
            st.rerun()
else:
    st.info(
        "Belum ada transaksi yang dicatat. Silakan isi form di atas dan klik 'Tambahkan ke Jurnal'."
    )
