from datetime import datetime, date, time, timedelta
from zoneinfo import ZoneInfo
from uuid import uuid4
from html import escape
import streamlit as st

st.set_page_config(page_title="TIME UNTIL | Smart Countdown", page_icon="⏳", layout="wide")
JAKARTA_TZ = ZoneInfo("Asia/Jakarta")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
.stApp{background:radial-gradient(circle at 12% 8%,rgba(91,76,190,.23),transparent 28%),radial-gradient(circle at 90% 20%,rgba(36,163,190,.14),transparent 25%),linear-gradient(145deg,#080d1b 0%,#10172b 55%,#0a1020 100%);color:#f5f7ff;font-family:'DM Sans',sans-serif}
[data-testid="stHeader"]{background:transparent}.block-container{max-width:1180px;padding-top:2rem;padding-bottom:3rem}
h1,h2,h3,p,label{color:#f5f7ff}h1,h2,h3{font-family:'Space Grotesk',sans-serif}
.brand{display:inline-block;color:#c9c2ff;font-weight:700;letter-spacing:2px;font-size:.76rem;text-transform:uppercase;border:1px solid rgba(155,140,255,.3);background:rgba(155,140,255,.09);border-radius:999px;padding:8px 14px}
.hero-title{font-family:'Space Grotesk',sans-serif;font-size:clamp(2.35rem,6vw,4.5rem);line-height:1.03;font-weight:700;letter-spacing:-2px;margin:18px 0 10px;background:linear-gradient(95deg,#fff 15%,#b8adff 58%,#71dff0 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hero-sub{color:#aab6d2;font-size:1rem;margin-bottom:1.4rem}
.section-label{color:#aebbe0;font-size:.76rem;letter-spacing:1.8px;font-weight:700;text-transform:uppercase;margin:8px 0 12px}
.event-card{background:linear-gradient(145deg,rgba(28,39,69,.92),rgba(15,23,43,.92));border:1px solid rgba(157,176,220,.18);border-radius:20px;padding:20px;margin:8px 0 10px;box-shadow:0 14px 38px rgba(0,0,0,.16)}
.event-title{font-family:'Space Grotesk';font-size:1.18rem;font-weight:700;color:#fff}.event-meta{color:#a3b0ce;font-size:.84rem;margin-top:5px}
.status-upcoming,.status-past{display:inline-block;border-radius:999px;padding:5px 10px;font-size:.68rem;font-weight:700;letter-spacing:.5px}
.status-upcoming{color:#b6f4e1;background:rgba(59,209,158,.12);border:1px solid rgba(59,209,158,.22)}
.status-past{color:#ffc2cc;background:rgba(255,105,130,.10);border:1px solid rgba(255,105,130,.2)}
.count-wrap{display:flex;gap:8px;margin:12px 0 14px}.count-box{flex:1;min-width:0;text-align:center;padding:13px 4px;border-radius:14px;background:rgba(8,14,29,.78);border:1px solid rgba(139,157,207,.14)}
.count-number{font-family:'Space Grotesk';font-size:clamp(1.35rem,3vw,2rem);line-height:1.1;font-weight:700;color:#d8d4ff}.count-unit{color:#91a0c2;font-size:.62rem;letter-spacing:1px;margin-top:6px}
.empty-state{text-align:center;padding:35px 18px;border-radius:18px;border:1px dashed rgba(157,176,220,.28);background:rgba(19,28,51,.42);color:#aab6d2}
.hint{color:#98a6c5;font-size:.82rem;line-height:1.6}.footer{text-align:center;color:#7583a5;font-size:.78rem;padding-top:28px}
.stButton>button,.stFormSubmitButton>button{border-radius:11px;border:1px solid rgba(155,140,255,.42);background:linear-gradient(100deg,#7566df,#4c9fb9);color:white;font-weight:700;min-height:43px}
.stButton>button:hover,.stFormSubmitButton>button:hover{border-color:#b9adff;color:white;filter:brightness(1.08)}
div[data-baseweb="input"]>div,div[data-baseweb="select"]>div,[data-testid="stDateInput"] input,[data-testid="stTimeInput"] input{background:rgba(9,15,30,.78);border-color:rgba(157,176,220,.28);color:white;border-radius:10px}
@media(max-width:640px){.block-container{padding-left:1rem;padding-right:1rem}.event-card{padding:15px}.count-wrap{gap:5px}.count-box{padding:11px 2px}.count-unit{font-size:.54rem}}
</style>
""", unsafe_allow_html=True)

if "events" not in st.session_state:
    st.session_state.events = []
if "last_added_message" not in st.session_state:
    st.session_state.last_added_message = ""

def now_jakarta():
    return datetime.now(JAKARTA_TZ)

def format_date_id(value):
    months = ["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
    return f"{value.day} {months[value.month-1]} {value.year}"

def countdown_values(target, current):
    total = int((target-current).total_seconds())
    if total <= 0:
        return None
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, seconds = divmod(rem, 60)
    return days, hours, minutes, seconds

def render_countdown(target, current):
    values = countdown_values(target, current)
    if values is None:
        st.markdown('<div class="count-wrap"><div class="count-box" style="width:100%"><div class="count-number">🎉</div><div class="count-unit">ACARA TELAH TIBA / BERLALU</div></div></div>', unsafe_allow_html=True)
        return
    labels = ["HARI","JAM","MENIT","DETIK"]
    boxes = "".join(f'<div class="count-box"><div class="count-number">{v:02d}</div><div class="count-unit">{label}</div></div>' for v,label in zip(values,labels))
    st.markdown(f'<div class="count-wrap">{boxes}</div>', unsafe_allow_html=True)

st.markdown('<div class="brand">⏳ &nbsp; TIME UNTIL / SMART COUNTDOWN PLANNER</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Make every<br>moment count.</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Hitung mundur menuju momen penting kamu. Rencanakan ujian, ulang tahun, liburan, dan target berikutnya.</div>', unsafe_allow_html=True)

current_time = now_jakarta()
c1,c2,c3 = st.columns(3)
with c1: st.metric("TANGGAL HARI INI", format_date_id(current_time.date()))
with c2: st.metric("WAKTU WIB", current_time.strftime("%H:%M:%S"))
with c3: st.metric("TOTAL ACARA", len(st.session_state.events))
st.divider()

form_col, events_col = st.columns([1,1.55], gap="large")
with form_col:
    st.markdown('<div class="section-label">✦ BUAT COUNTDOWN BARU</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("### Tambahkan acara")
        st.caption("Lengkapi detail acara, lalu tekan tombol buat countdown.")
        with st.form("create_event_form", clear_on_submit=False):
            event_name = st.text_input("Nama acara", placeholder="Contoh: Ujian Akhir Semester", max_chars=60, key="event_name_input")
            event_category = st.selectbox("Kategori acara", ["Pendidikan","Ulang Tahun","Liburan","Target Pribadi","Lainnya"], key="event_category_input")
            # Intentionally no min_value: Streamlit must not silently clamp the chosen day.
            event_date = st.date_input("Tanggal acara", value=date.today()+timedelta(days=7), format="DD/MM/YYYY", help="Pilih tanggal melalui kalender. Tanggal lampau akan dicek saat disimpan.", key="event_date_input")
            event_time = st.time_input("Waktu acara (WIB)", value=time(8,0), step=60, key="event_time_input")
            submitted = st.form_submit_button("＋  Buat Countdown", use_container_width=True)

    if submitted:
        name = event_name.strip()
        if not name:
            st.error("Nama acara belum diisi. Silakan masukkan nama acara.")
        else:
            target = datetime.combine(event_date,event_time).replace(tzinfo=JAKARTA_TZ)
            if target <= now_jakarta():
                st.error("Tanggal dan waktu acara harus lebih besar dari waktu sekarang. Silakan pilih tanggal atau jam yang akan datang.")
            else:
                st.session_state.events.append({"id":str(uuid4()),"name":name,"category":event_category,"target":target.isoformat()})
                st.session_state.last_added_message = f"Countdown untuk '{name}' berhasil ditambahkan."
                st.rerun()

    if st.session_state.last_added_message:
        st.success(st.session_state.last_added_message)
    st.markdown('<div class="hint"><b>Catatan:</b> Waktu menggunakan zona WIB (Asia/Jakarta). Kamu bisa menambahkan beberapa acara. Data tersimpan selama sesi aplikasi aktif.</div>', unsafe_allow_html=True)

with events_col:
    st.markdown('<div class="section-label">✦ COUNTDOWN KAMU</div>', unsafe_allow_html=True)

    @st.fragment(run_every="1s")
    def show_events():
        current = now_jakarta()
        items = list(st.session_state.events)
        if not items:
            st.markdown('<div class="empty-state"><div style="font-size:2.4rem;margin-bottom:10px">🌙</div><div style="font-family:Space Grotesk;font-size:1.15rem;color:#f5f7ff;font-weight:700">Belum ada countdown</div><div style="margin-top:7px">Isi formulir di sebelah kiri untuk menambahkan acara pertama kamu.</div></div>', unsafe_allow_html=True)
            return
        items.sort(key=lambda item: datetime.fromisoformat(item["target"]))
        for event in items:
            target = datetime.fromisoformat(event["target"])
            upcoming = target > current
            status_class = "status-upcoming" if upcoming else "status-past"
            status_text = "AKAN DATANG" if upcoming else "SELESAI"
            safe_name = escape(event["name"])
            safe_category = escape(event["category"])
            meta = f"{safe_category} · {format_date_id(target)} · {target.strftime('%H:%M')} WIB"
            st.markdown(f'<div class="event-card"><div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap"><div><div class="event-title">{safe_name}</div><div class="event-meta">{meta}</div></div><span class="{status_class}">{status_text}</span></div></div>', unsafe_allow_html=True)
            render_countdown(target,current)
            delete_col,_ = st.columns([1,2])
            with delete_col:
                if st.button("🗑 Hapus acara", key=f"delete_{event['id']}", use_container_width=True):
                    st.session_state.events = [item for item in st.session_state.events if item["id"] != event["id"]]
                    st.rerun()

    show_events()

st.markdown('<div class="footer">TIME UNTIL • PTI 12 • Dibuat menggunakan Python & Streamlit</div>', unsafe_allow_html=True)
