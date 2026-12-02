from datetime import datetime, date, time, timezone
from zoneinfo import ZoneInfo
from uuid import uuid4
from html import escape
import streamlit as st
from supabase import create_client

st.set_page_config(page_title="TIME UNTIL", page_icon="⏳", layout="wide")
WIB = ZoneInfo("Asia/Jakarta")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
.stApp{background:radial-gradient(circle at 10% 5%,rgba(111,91,230,.24),transparent 30%),radial-gradient(circle at 90% 12%,rgba(36,163,190,.16),transparent 26%),linear-gradient(145deg,#080d1b,#111a31 58%,#0a1020);color:#f5f7ff;font-family:'DM Sans',sans-serif}
[data-testid="stHeader"]{background:transparent}.block-container{max-width:1160px;padding-top:2rem;padding-bottom:3rem}
h1,h2,h3,p,label{color:#f5f7ff}h1,h2,h3{font-family:'Space Grotesk',sans-serif}
.brand{display:inline-block;color:#d1cbff;font-weight:700;letter-spacing:2px;font-size:.74rem;border:1px solid #514b8a;background:#211e43;border-radius:999px;padding:8px 14px}
.hero{font-family:'Space Grotesk';font-size:clamp(2.5rem,6vw,4.5rem);line-height:1.02;font-weight:700;letter-spacing:-2px;margin:18px 0 10px;background:linear-gradient(95deg,#fff 10%,#b8adff 60%,#71dff0);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.sub{color:#aab6d2;max-width:700px;margin-bottom:1.5rem}.muted{color:#9ba9c8;font-size:.82rem}.event{background:linear-gradient(145deg,rgba(31,43,75,.96),rgba(14,23,43,.96));border:1px solid rgba(157,176,220,.2);border-radius:18px;padding:18px;margin:8px 0 14px}.event-name{font-family:'Space Grotesk';font-size:1.12rem;font-weight:700;color:white}.meta{color:#a8b5d2;font-size:.82rem;margin-top:5px}.pill{display:inline-block;border-radius:99px;padding:5px 10px;font-size:.68rem;font-weight:700;color:#b6f4e1;background:#153d3b;border:1px solid #28665d}.pill.done{color:#ffd0d7;background:#492432;border-color:#713447}
.count{display:flex;gap:8px;margin:12px 0 16px}.unit{flex:1;min-width:0;text-align:center;padding:14px 4px;border-radius:13px;background:#0a1225;border:1px solid rgba(139,157,207,.17)}.num{font-family:'Space Grotesk';font-size:clamp(1.45rem,3vw,2.2rem);font-weight:700;color:#d8d4ff;font-variant-numeric:tabular-nums}.lbl{color:#91a0c2;font-size:.62rem;letter-spacing:1px;margin-top:5px}.empty{padding:30px;text-align:center;border-radius:18px;border:1px dashed #596487;background:#151f38;color:#aab6d2}
.stButton>button{border-radius:11px;border:1px solid #8275e8;background:linear-gradient(100deg,#7566df,#4c9fb9);color:white;font-weight:700;min-height:42px}.stButton>button:hover{color:white;border-color:#b9adff;filter:brightness(1.08)}
div[data-baseweb="input"]>div,div[data-baseweb="select"]>div,[data-testid="stDateInput"] input,[data-testid="stTimeInput"] input{background:#0b1429;border-color:#455273;color:white;border-radius:10px}
@media(max-width:640px){.block-container{padding-left:1rem;padding-right:1rem}.count{gap:4px}.unit{padding:11px 2px}.lbl{font-size:.53rem}}
</style>
""", unsafe_allow_html=True)

# Supabase is required so schedules are not stored on Streamlit's temporary disk.
def db_client():
    cfg = st.secrets.get("supabase", {})
    url = cfg.get("url")
    key = cfg.get("service_role_key")
    if not url or not key:
        raise RuntimeError("Koneksi database belum diatur. Tambahkan URL dan service_role_key Supabase di Streamlit → Settings → Secrets.")
    return create_client(url, key)

def get_events():
    return db_client().table("countdown_events").select("*").order("target_at").execute().data or []

def add_event(row):
    db_client().table("countdown_events").insert(row).execute()

def remove_event(event_id):
    db_client().table("countdown_events").delete().eq("id", event_id).execute()

def target_time(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(WIB)

def date_text(dt):
    months = ["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
    return f"{dt.day} {months[dt.month-1]} {dt.year}"

def countdown_html(target, now):
    left = int((target-now).total_seconds())
    if left <= 0:
        return '<div class="count"><div class="unit" style="width:100%"><div class="num">🎉</div><div class="lbl">WAKTUNYA TIBA</div></div></div>'
    d, rem = divmod(left, 86400); h, rem = divmod(rem, 3600); m, s = divmod(rem, 60)
    values = [(d,"HARI"),(h,"JAM"),(m,"MENIT"),(s,"DETIK")]
    cells = ''.join(f'<div class="unit"><div class="num">{v:02d}</div><div class="lbl">{label}</div></div>' for v,label in values)
    return f'<div class="count">{cells}</div>'

now = datetime.now(WIB)
st.markdown('<div class="brand">⏳ TIME UNTIL · COUNTDOWN PLANNER</div>', unsafe_allow_html=True)
st.markdown('<div class="hero">Make every<br>moment count.</div>', unsafe_allow_html=True)
st.markdown('<div class="sub">Hitung mundur menuju ujian, ulang tahun, liburan, dan target penting. Waktu diperbarui otomatis setiap detik.</div>', unsafe_allow_html=True)

# Read database and clearly report connection problems; never silently save locally.
try:
    initial_events = get_events()
    db_ready = True
except Exception as exc:
    initial_events = []
    db_ready = False
    st.error(f"Database belum terhubung: {exc}")

c1,c2,c3 = st.columns(3)
with c1: st.metric("HARI INI · WIB", date_text(now))
with c2: st.metric("JAM SEKARANG · WIB", now.strftime("%H:%M:%S"))
with c3: st.metric("TOTAL JADWAL", len(initial_events))
if db_ready:
    st.success("Database online aktif. Jadwal tersimpan di Supabase dan tidak bergantung pada refresh atau restart aplikasi.")
else:
    st.info("Sambungkan Supabase terlebih dahulu agar jadwal bisa disimpan permanen.")

st.divider()
left,right = st.columns([1,1.55], gap="large")
with left:
    st.markdown("### ✦ Tambah jadwal")
    with st.container(border=True):
        name = st.text_input("Nama jadwal", placeholder="Contoh: Ujian Akhir Semester", max_chars=70, key="event_name")
        category = st.selectbox("Kategori", ["Pendidikan","Ulang Tahun","Liburan","Target Pribadi","Pekerjaan","Lainnya"])
        picked_date = st.date_input("Tanggal", value=date.today(), format="DD/MM/YYYY", key="event_date")
        picked_time = st.time_input("Jam (WIB)", value=time(10,0), step=60, key="event_time")
        st.caption("Zona waktu: WIB · Asia/Jakarta")
        if st.button("＋ Simpan jadwal", use_container_width=True, disabled=not db_ready):
            clean = name.strip()
            target = datetime.combine(picked_date,picked_time).replace(tzinfo=WIB)
            if not clean:
                st.error("Nama jadwal belum diisi.")
            elif target <= datetime.now(WIB):
                st.error("Pilih tanggal dan jam yang masih akan datang.")
            else:
                payload = {"id":str(uuid4()),"name":clean,"category":category,"target_at":target.astimezone(timezone.utc).isoformat(),"created_at":datetime.now(timezone.utc).isoformat()}
                try:
                    add_event(payload)
                    st.success("Jadwal berhasil disimpan permanen!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Jadwal gagal disimpan: {exc}")
    st.markdown('<p class="muted">Jadwal yang sudah tersimpan akan tetap ada meskipun halaman di-refresh atau aplikasi dibuka kembali.</p>', unsafe_allow_html=True)

with right:
    st.markdown("### ✦ Jadwal countdown")
    @st.fragment(run_every="1s")
    def live_list():
        try:
            events = get_events()
        except Exception as exc:
            st.error(f"Tidak bisa membaca database: {exc}")
            return
        current = datetime.now(WIB)
        events.sort(key=lambda item:item.get("target_at", ""))
        if not events:
            st.markdown('<div class="empty"><div style="font-size:2rem">🌙</div><b>Belum ada jadwal</b><br>Tambahkan jadwal pertama di sebelah kiri.</div>', unsafe_allow_html=True)
            return
        if "notified_ids" not in st.session_state:
            st.session_state.notified_ids = []
        for event in events:
            target = target_time(event["target_at"])
            arrived = target <= current
            if arrived and event["id"] not in st.session_state.notified_ids:
                st.toast(f"⏰ Waktunya tiba: {event['name']}", icon="🔔")
                st.session_state.notified_ids.append(event["id"])
            status = "WAKTUNYA TIBA" if arrived else "AKAN DATANG"
            pill = "pill done" if arrived else "pill"
            st.markdown(f'<div class="event"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap"><div><div class="event-name">{escape(event["name"])}</div><div class="meta">{escape(event["category"])} · {date_text(target)} · {target.strftime("%H:%M")} WIB</div></div><span class="{pill}">{status}</span></div></div>', unsafe_allow_html=True)
            st.markdown(countdown_html(target,current), unsafe_allow_html=True)
            if arrived:
                st.info(f"🔔 Pengingat: jadwal **{event['name']}** sudah tiba.")
            col,_ = st.columns([1,2])
            with col:
                if st.button("🗑 Hapus", key=f"delete_{event['id']}", use_container_width=True):
                    try:
                        remove_event(event["id"])
                        st.session_state.notified_ids = [x for x in st.session_state.notified_ids if x != event["id"]]
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Gagal menghapus jadwal: {exc}")
    live_list()

st.markdown('<div style="text-align:center;color:#7583a5;font-size:.77rem;padding-top:28px">TIME UNTIL · PTI 12 · Python + Streamlit · WIB</div>', unsafe_allow_html=True)
