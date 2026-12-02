from datetime import datetime, date, time, timedelta
from zoneinfo import ZoneInfo
import streamlit as st

# ==========================================================
# TIME UNTIL - Smart Countdown Planner
# Tugas PTI 12 | Absen 15
# ==========================================================

st.set_page_config(
    page_title="TIME UNTIL | Smart Countdown",
    page_icon="⏳",
    layout="wide",
    initial_sidebar_state="collapsed",
)

JAKARTA_TZ = ZoneInfo("Asia/Jakarta")

# ---------- Styling ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --bg: #080d1b;
        --panel: rgba(19, 28, 51, .78);
        --line: rgba(157, 176, 220, .16);
        --muted: #9aa8c7;
        --white: #f5f7ff;
        --purple: #9b8cff;
        --cyan: #64d8ee;
    }
    .stApp {
        background:
          radial-gradient(circle at 12% 8%, rgba(91, 76, 190, .25), transparent 28%),
          radial-gradient(circle at 90% 20%, rgba(36, 163, 190, .15), transparent 25%),
          linear-gradient(145deg, #080d1b 0%, #10172b 55%, #0a1020 100%);
        color: var(--white);
        font-family: 'DM Sans', sans-serif;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stToolbar"] { right: 1rem; }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1180px; }
    h1, h2, h3, p, label { color: var(--white); }
    h1, h2, h3 { font-family: 'Space Grotesk', sans-serif; }
    .brand {
        display: inline-flex; align-items: center; gap: 9px;
        color: #c9c2ff; font-weight: 700; letter-spacing: 2.5px;
        font-size: .78rem; text-transform: uppercase;
        border: 1px solid rgba(155,140,255,.3);
        background: rgba(155,140,255,.09);
        border-radius: 999px; padding: 8px 14px;
    }
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(2.4rem, 6vw, 4.6rem);
        line-height: 1.02; font-weight: 700; letter-spacing: -2px;
        margin: 18px 0 10px 0;
        background: linear-gradient(95deg, #ffffff 15%, #b8adff 58%, #71dff0 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .hero-sub { color: #aab6d2; font-size: 1.05rem; margin-bottom: 1.7rem; }
    .section-label {
        color: #aebbe0; font-size: .78rem; letter-spacing: 2px;
        font-weight: 700; text-transform: uppercase; margin: 8px 0 12px;
    }
    .glass-card {
        background: linear-gradient(145deg, rgba(28,39,69,.88), rgba(15,23,43,.88));
        border: 1px solid var(--line); border-radius: 22px;
        padding: 22px; box-shadow: 0 18px 50px rgba(0,0,0,.18);
    }
    .event-name { font-family: 'Space Grotesk'; font-size: 1.25rem; font-weight: 700; }
    .event-meta { color: #a3b0ce; font-size: .88rem; margin-top: 4px; }
    .count-wrap { display: flex; gap: 10px; margin-top: 20px; }
    .count-box {
        flex: 1; min-width: 0; text-align: center; padding: 15px 5px;
        border-radius: 15px; background: rgba(8,14,29,.72);
        border: 1px solid rgba(139,157,207,.13);
    }
    .count-number {
        font-family: 'Space Grotesk'; font-size: clamp(1.5rem, 3vw, 2.25rem);
        line-height: 1.1; font-weight: 700;
        background: linear-gradient(180deg, #fff, #a9b7ff);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .count-unit { color: #91a0c2; font-size: .68rem; letter-spacing: 1.2px; margin-top: 7px; }
    .tag {
        display: inline-block; border-radius: 999px; padding: 5px 10px;
        font-size: .72rem; font-weight: 700; letter-spacing: .5px;
        color: #b6f4e1; background: rgba(59,209,158,.12);
        border: 1px solid rgba(59,209,158,.22);
    }
    .tag-past { color: #ffc2cc; background: rgba(255,105,130,.10); border-color: rgba(255,105,130,.2); }
    .empty-state {
        text-align: center; padding: 36px 18px; border-radius: 20px;
        border: 1px dashed rgba(157,176,220,.25);
        background: rgba(19,28,51,.42); color: #aab6d2;
    }
    .stButton > button {
        border-radius: 12px; border: 1px solid rgba(155,140,255,.4);
        background: linear-gradient(100deg, #7566df, #4c9fb9);
        color: white; font-weight: 700; min-height: 44px;
    }
    .stButton > button:hover { border-color: #b9adff; color: white; filter: brightness(1.08); }
    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div,
    [data-testid="stDateInput"] input, [data-testid="stTimeInput"] input {
        background: rgba(9,15,30,.75); border-color: rgba(157,176,220,.25);
        color: white; border-radius: 10px;
    }
    .footer { text-align: center; color: #7583a5; font-size: .8rem; padding-top: 28px; }
    @media (max-width: 640px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .glass-card { padding: 16px; }
        .count-wrap { gap: 5px; }
        .count-box { padding: 12px 2px; }
        .count-unit { font-size: .58rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Session state ----------
if "events" not in st.session_state:
    st.session_state.events = []

if "show_form" not in st.session_state:
    st.session_state.show_form = False


def get_now():
    """Mengambil waktu saat ini berdasarkan zona waktu Jakarta."""
    return datetime.now(JAKARTA_TZ)


def format_event_date(dt):
    months = [
        "Januari", "Februari", "Maret", "April", "Mei", "Juni",
        "Juli", "Agustus", "September", "Oktober", "November", "Desember"
    ]
    return f"{dt.day} {months[dt.month - 1]} {dt.year} • {dt.strftime('%H:%M')} WIB"


def countdown_parts(target, now):
    """Menghitung selisih waktu dan mengubahnya menjadi hari, jam, menit, detik."""
    seconds_left = int((target - now).total_seconds())
    if seconds_left <= 0:
        return None
    days, remainder = divmod(seconds_left, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)
    return days, hours, minutes, seconds


def render_countdown(target, now):
    parts = countdown_parts(target, now)
    if parts is None:
        st.markdown(
            '<div class="count-wrap"><div class="count-box" style="width:100%">'
            '<div class="count-number">🎉</div><div class="count-unit">ACARA TELAH TIBA / BERLALU</div>'
            '</div></div>',
            unsafe_allow_html=True,
        )
        return

    labels = ["HARI", "JAM", "MENIT", "DETIK"]
    boxes = ""
    for value, label in zip(parts, labels):
        boxes += (
            '<div class="count-box">'
            f'<div class="count-number">{value:02d}</div>'
            f'<div class="count-unit">{label}</div>'
            '</div>'
        )
    st.markdown(f'<div class="count-wrap">{boxes}</div>', unsafe_allow_html=True)


# ---------- Header ----------
st.markdown('<div class="brand">⏳ &nbsp; TIME UNTIL <span style="opacity:.55">/</span> SMART COUNTDOWN PLANNER</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Make every<br>moment count.</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Hitung mundur menuju momen penting kamu. '
    'Rencanakan ujian, ulang tahun, liburan, dan target berikutnya.</div>',
    unsafe_allow_html=True,
)

now = get_now()
top1, top2, top3 = st.columns(3)
with top1:
    st.metric("HARI INI", now.strftime("%d %B %Y"))
with top2:
    st.metric("WAKTU SEKARANG", now.strftime("%H:%M:%S WIB"))
with top3:
    st.metric("TOTAL ACARA", len(st.session_state.events))

st.divider()

# ---------- Add event form ----------
left, right = st.columns([1.05, 1.6], gap="large")

with left:
    st.markdown('<div class="section-label">✦ BUAT COUNTDOWN BARU</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("### Tambahkan acara")
        st.caption("Isi nama dan waktu tujuan untuk membuat hitung mundur.")
        with st.form("add_event_form", clear_on_submit=True):
            event_name = st.text_input(
                "Nama acara",
                placeholder="Contoh: Ujian Akhir Semester",
                max_chars=60,
            )
            event_category = st.selectbox(
                "Kategori acara",
                ["Pendidikan", "Ulang Tahun", "Liburan", "Target Pribadi", "Lainnya"],
            )
            event_date = st.date_input(
                "Tanggal acara",
                value=date.today() + timedelta(days=7),
                min_value=date.today(),
                format="DD/MM/YYYY",
            )
            event_time = st.time_input("Waktu acara", value=time(8, 0), step=300)
            submitted = st.form_submit_button("＋  Buat Countdown", use_container_width=True)

            if submitted:
                if not event_name.strip():
                    st.error("Nama acara belum diisi.")
                else:
                    target = datetime.combine(event_date, event_time, tzinfo=JAKARTA_TZ)
                    if target <= get_now():
                        st.error("Pilih tanggal dan waktu yang masih akan datang.")
                    else:
                        st.session_state.events.append(
                            {
                                "id": f"{datetime.now().timestamp()}-{len(st.session_state.events)}",
                                "name": event_name.strip(),
                                "category": event_category,
                                "target": target.isoformat(),
                            }
                        )
                        st.success("Countdown berhasil ditambahkan!")
                        st.rerun()

    st.markdown(
        """
        <div style="color:#8f9dbd;font-size:.82rem;line-height:1.6;margin-top:14px">
        <b>Tips:</b> Gunakan tanggal dan jam yang tepat agar hitung mundur sesuai dengan jadwal acara.
        Waktu aplikasi menggunakan zona WIB (Asia/Jakarta).
        </div>
        """,
        unsafe_allow_html=True,
    )

with right:
    st.markdown('<div class="section-label">✦ COUNTDOWN KAMU</div>', unsafe_allow_html=True)

    # The fragment refreshes the countdown every second without refreshing the whole page.
    @st.fragment(run_every="1s")
    def event_dashboard():
        current_time = get_now()
        events = st.session_state.events

        if not events:
            st.markdown(
                """
                <div class="empty-state">
                    <div style="font-size:2.5rem;margin-bottom:10px">🌙</div>
                    <div style="font-family:'Space Grotesk';font-size:1.2rem;color:#f5f7ff;font-weight:700">
                    Belum ada countdown
                    </div>
                    <div style="margin-top:7px">Tambahkan acara pertama kamu melalui formulir di sebelah kiri.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            return

        # Sort upcoming events first, then past events.
        sorted_events = sorted(
            events,
            key=lambda item: datetime.fromisoformat(item["target"])
        )

        for event in sorted_events:
            target = datetime.fromisoformat(event["target"])
            is_past = target <= current_time
            tag_class = "tag tag-past" if is_past else "tag"
            status_text = "SELESAI" if is_past else "AKAN DATANG"

            st.markdown(
                f"""
                <div class="glass-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
                        <div>
                            <div class="event-name">{event["name"]}</div>
                            <div class="event-meta">{event["category"]} &nbsp;·&nbsp; {format_event_date(target)}</div>
                        </div>
                        <span class="{tag_class}">{status_text}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            render_countdown(target, current_time)

            delete_col, spacer_col = st.columns([1, 3])
            with delete_col:
                if st.button("Hapus acara", key=f"delete_{event['id']}", use_container_width=True):
                    st.session_state.events = [
                        item for item in st.session_state.events if item["id"] != event["id"]
                    ]
                    st.rerun()
            st.write("")

    event_dashboard()

st.markdown(
    '<div class="footer">TIME UNTIL • PTI 12 • Dibuat dengan Python & Streamlit</div>',
    unsafe_allow_html=True,
)
