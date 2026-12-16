import streamlit as st
import pandas as pd
from datetime import datetime, date

# Try Supabase, if no secrets use demo mode
try:
    from supabase import create_client
    SUPABASE_URL = st.secrets["https://pjfxffjktlfuygexnpoj.supabase.co"]
    SUPABASE_KEY = st.secrets["sb_publishable_rtt27KyRg4XbaoXGzj4EZA_S611-t2VY"]
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    HAS_DB = True
except:
    supabase = None
    HAS_DB = False

st.set_page_config(page_title="EggPro SA 🥚", page_icon="🥚", layout="wide")

# ========== BEAUTIFUL CSS ==========
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&display=swap');
* {font-family: 'Poppins', sans-serif;}
.main {background: linear-gradient(180deg, #FFF8E1 0%, #FFFFFF 100%);}
h1 {color: #1B5E20 !important; font-weight: 800 !important; font-size: 42px !important;}
h2 {color: #2E7D32 !important; font-weight: 700 !important;}
h3 {color: #EF6C00 !important;}
.stButton>button {background: linear-gradient(90deg, #FF9800, #F57C00) !important; color: white !important; font-weight: 700 !important; border: none !important; border-radius: 14px !important; height: 50px !important; font-size: 16px !important; box-shadow: 0 4px 12px rgba(245,124,0,0.3);}
.stButton>button:hover {transform: scale(1.02);}
.stSelectbox, .stTextInput {border-radius: 12px;}
div[data-testid="stMetric"] {background: white; padding: 18px; border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); border-top: 4px solid #FF9800;}
.top-banner {background: linear-gradient(90deg, #2E7D32, #66BB6A); padding: 20px; border-radius: 16px; color: white; text-align: center; margin-bottom: 20px;}
.top-banner h1 {color: white !important; margin: 0;}
.card {background: white; padding: 20px; border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); margin-bottom: 15px;}
.job-card {background: #FFF3E0; border-left: 6px solid #FF9800; padding: 16px; border-radius: 12px; margin-bottom: 12px;}
.success-box {background: #E8F5E9; padding: 14px; border-radius: 12px; color: #1B5E20; font-weight: 600;}
</style>
""", unsafe_allow_html=True)

if "user" not in st.session_state: st.session_state.user = None
if "role" not in st.session_state: st.session_state.role = None

# ========== LOGIN ==========
if st.session_state.user is None:
    st.markdown('<div class="top-banner"><h1>🥚 EggPro SA</h1><p style="font-size:18px; margin:0;">Eggs • Chickens • Transport • All In One</p><p style="opacity:0.9; margin:0;">Mshufarmi • Tshabalala • Inkaba | MthethwaTrans • MdluliTrans • SbiyaTrans | Spar • Shoprite • NjabuloSpaza</p></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="card" style="text-align:center;"><h2>👨‍🌾</h2><b>Farmer</b><br>Record eggs, feed, sales</div>', unsafe_allow_html=True)
    c2.markdown('<div class="card" style="text-align:center; border:2px solid #FF9800;"><h2>🚚</h2><b>Transport</b><br>Accept jobs, deliver, earn</div>', unsafe_allow_html=True)
    c3.markdown('<div class="card" style="text-align:center;"><h2>🛒</h2><b>Buyer</b><br>Order eggs, confirm delivery</div>', unsafe_allow_html=True)

    st.markdown("### 🔐 Login")
    role = st.selectbox("Login as", ["Farmer", "Transport", "Buyer"])
    phone = st.text_input("📱 Phone Number", placeholder="e.g. 0761156354")
    pin = st.text_input("🔑 PIN", type="password", placeholder="e.g. 6354")
    col_a, col_b = st.columns(2)
    with col_a:
        login_btn = st.button("🚀 LOGIN", use_container_width=True)
    with col_b:
        st.button("📝 REGISTER - R199 Token", use_container_width=True)

    if login_btn:
        if not phone or not pin:
            st.error("Please enter Phone + PIN")
        elif not HAS_DB:
            st.error("Supabase not connected - Add SUPABASE_URL + SUPABASE_KEY in Streamlit Secrets!")
        else:
            table = {"Farmer": "farmers", "Transport": "transporters", "Buyer": "buyers"}[role]
            try:
                res = supabase.table(table).select("*").eq("phone", phone.strip()).eq("pin", pin.strip()).execute()
                if res.data:
                    st.session_state.user = res.data[0]
                    st.session_state.role = role
                    st.success(f"Welcome {res.data[0]['name']}! 🎉")
                    st.rerun()
                else:
                    st.error("❌ Wrong Phone or PIN - Check with Admin. For Mthethwa: 0761156354 / 6354")
            except Exception as e:
                st.error(f"Login error: {e}")
                st.info("👉 Fix: In Supabase SQL run: GRANT SELECT ON public.transporters TO anon; + ALTER TABLE transporters DISABLE ROW LEVEL SECURITY;")
    st.markdown("---")
    st.caption("Farmer: Mshufarmi | Tshabalala Farming | Inkaba Farming  •  Transport: MthethwaTrans | MdluliTrans | SbiyaTrans  •  Buyer: Spar | Shoprite | NjabuloSpaza")
    st.stop()

# ========== HEADER ==========
user = st.session_state.user
role = st.session_state.role
st.markdown(f'<div class="top-banner"><h1>🥚 EggPro SA - {role}</h1><p style="margin:0;">Welcome {user.get("name","")} • {user.get("phone","")} • {date.today()} | {datetime.now().strftime("%H:%M")}</p></div>', unsafe_allow_html=True)
if st.sidebar.button("🚪 LOGOUT"):
    st.session_state.user = None; st.session_state.role = None; st.rerun()
st.sidebar.title("🥚 EggPro SA")
st.sidebar.write(f"**{user.get('name','')}**")
st.sidebar.write(f"Role: **{role}**")
st.sidebar.write(f"Phone: {user.get('phone','')}")

def get_table(name, filters=None):
    if not HAS_DB: return pd.DataFrame()
    try:
        q = supabase.table(name).select("*")
        if filters:
            for k,v in filters.items(): q = q.eq(k,v)
        res = q.execute()
        return pd.DataFrame(res.data) if res.data else pd.DataFrame()
    except: return pd.DataFrame()

# ========== FARMER ==========
if role == "Farmer":
    fname = user.get("name","")
    eggs_df = get_table("eggs", {"farmer_name": fname})
    sales_df = get_table("sales", {"farmer_name": fname})
    flock_df = get_table("flock", {"farmer_name": fname})
    eggs_today = int(eggs_df["eggs"].sum()) if not eggs_df.empty and "eggs" in eggs_df.columns else 0
    sales_total = float(sales_df["total"].sum()) if not sales_df.empty and "total" in sales_df.columns else 0
    alive = int(flock_df["alive"].sum()) if not flock_df.empty and "alive" in flock_df.columns else 0
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("🥚 EGGS TOTAL", eggs_today); c2.metric("🐔 CHICKENS ALIVE", alive); c3.metric("💰 SALES", f"R{sales_total:.2f}"); c4.metric("📦 TRAYS", eggs_today//30)
    tabs = st.tabs(["🥚 EGGS","🐔 FLOCK","🌾 FEED","💉 HEALTH","🛒 SALES","🚚 TRANSPORT","🖨️ PRINT"])
    with tabs[0]:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Record Eggs Today"); n = st.number_input("How many eggs today?", min_value=0, step=1)
        if st.button("💾 SAVE EGGS"): supabase.table("eggs").insert({"farmer_name": fname, "eggs": n, "date": str(date.today())}).execute(); st.success(f"Saved {n} eggs!"); st.rerun()
        if not eggs_df.empty: st.dataframe(eggs_df, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with tabs[1]:
        batch = st.text_input("Batch Name", placeholder="Batch 1"); tot = st.number_input("Total Birds", min_value=0); al = st.number_input("Alive", min_value=0)
        if st.button("💾 SAVE FLOCK"): supabase.table("flock").insert({"farmer_name": fname, "batch": batch, "total": tot, "alive": al}).execute(); st.success("Flock saved!"); st.rerun()
        if not flock_df.empty: st.dataframe(flock_df, use_container_width=True)
    with tabs[2]:
        kg = st.number_input("Feed given today (kg)", min_value=0.0)
        if st.button("💾 SAVE FEED"): supabase.table("feed").insert({"farmer_name": fname, "feed_kg": kg, "date": str(date.today())}).execute(); st.success("Feed saved!"); st.rerun()
    with tabs[3]:
        died = st.number_input("Died today", min_value=0); reason = st.text_input("Why?")
        if st.button("💾 SAVE HEALTH"): supabase.table("health").insert({"farmer_name": fname, "died": died, "reason": reason, "date": str(date.today())}).execute(); st.success("Health saved!"); st.rerun()
    with tabs[4]:
        buyer = st.selectbox("Buyer", ["Spar","Shoprite","NjabuloSpaza","Other"]); trays = st.number_input("Trays Sold", min_value=0); price = st.number_input("Price per Tray R", min_value=0.0, value=55.0); st.write(f"**Total: R{trays*price:.2f}**")
        if st.button("💾 SAVE SALE"): supabase.table("sales").insert({"farmer_name": fname, "buyer_name": buyer, "trays": trays, "price": price, "total": trays*price, "date": str(date.today())}).execute(); st.success("Sale saved!"); st.rerun()
        if not sales_df.empty: st.dataframe(sales_df, use_container_width=True)
    with tabs[5]:
        st.subheader("🚚 Request Transport")
        bname = st.selectbox("Deliver To", ["Spar","Shoprite","NjabuloSpaza"]); tt = st.number_input("Trays to Transport", min_value=0); pr = st.number_input("Transport Price R", min_value=0.0, value=250.0)
        if st.button("📦 REQUEST TRANSPORT"):
            supabase.table("transport_jobs").insert({"farmer_name": fname, "buyer_name": bname, "trays": tt, "pickup_location": fname, "delivery_location": bname, "price": pr, "status": "REQUESTED"}).execute(); st.success("Transport Requested! Driver will see it!"); st.rerun()
        st.dataframe(get_table("transport_jobs", {"farmer_name": fname}), use_container_width=True)
    with tabs[6]:
        st.subheader("🖨️ Print Centre"); st.write(f"Daily Report - {fname} - {date.today()} - Eggs: {eggs_today} - Sales: R{sales_total:.2f} - Alive: {alive}")

# ========== TRANSPORT ==========
elif role == "Transport":
    tname = user.get("name","")
    jobs_df = get_table("transport_jobs")
    if not jobs_df.empty:
        total_jobs = len(jobs_df); delivered = len(jobs_df[jobs_df["status"]=="DELIVERED"]) if "status" in jobs_df.columns else 0
        earned = float(jobs_df[jobs_df["status"]=="DELIVERED"]["price"].sum()) if delivered>0 and "price" in jobs_df.columns else 0
    else: total_jobs=0; delivered=0; earned=0
    c1,c2,c3 = st.columns(3); c1.metric("📦 TOTAL JOBS", total_jobs); c2.metric("✅ DELIVERED", delivered); c3.metric("💰 EARNED", f"R{earned:.2f}")
    st.markdown("### 🟠 Available Jobs - REQUESTED")
    if not jobs_df.empty and "status" in jobs_df.columns:
        req = jobs_df[jobs_df["status"]=="REQUESTED"]
        if not req.empty:
            for _, row in req.iterrows():
                st.markdown(f'<div class="job-card"><b>Job #{row.get("id")} - {row.get("farmer_name")} → {row.get("buyer_name")}</b><br>📦 {row.get("trays")} trays • 💰 R{row.get("price")} • 📍 Pickup: {row.get("pickup_location")} • 🏁 Deliver: {row.get("delivery_location")}</div>', unsafe_allow_html=True)
                ca, cb = st.columns(2)
                with ca:
                    if st.button(f"✅ ACCEPT Job {row.get('id')}", key=f"a{row.get('id')}"): supabase.table("transport_jobs").update({"transporter_name": tname, "status": "ACCEPTED"}).eq("id", row.get("id")).execute(); st.rerun()
                with cb:
                    if st.button(f"📦 PICKED UP Job {row.get('id')}", key=f"p{row.get('id')}"): supabase.table("transport_jobs").update({"status": "PICKED UP"}).eq("id", row.get("id")).execute(); st.rerun()
        else: st.info("No REQUESTED jobs right now - Farmer must request first")
        st.markdown("### 🚚 My Jobs")
        my = jobs_df[jobs_df["transporter_name"]==tname] if "transporter_name" in jobs_df.columns else pd.DataFrame()
        if not my.empty:
            for _, row in my.iterrows():
                st.write(f"Job #{row.get('id')} - {row.get('farmer_name')} → {row.get('buyer_name')} - {row.get('trays')} trays - Status: **{row.get('status')}** - R{row.get('price')}")
                if row.get("status") in ["ACCEPTED","PICKED UP"]:
                    if st.button(f"🎉 MARK DELIVERED Job {row.get('id')}", key=f"d{row.get('id')}"): supabase.table("transport_jobs").update({"status": "DELIVERED"}).eq("id", row.get("id")).execute(); st.success("Delivered!"); st.rerun()
        st.markdown("### 📜 All Jobs History"); st.dataframe(jobs_df, use_container_width=True)
    else: st.info("No jobs yet - Farmer must request transport first. Test: Login as Farmer Mshufarmi, request transport, then come back here!")

# ========== BUYER ==========
elif role == "Buyer":
    bname = user.get("name","")
    jobs_df = get_table("transport_jobs", {"buyer_name": bname})
    st.subheader("📦 Your Deliveries")
    if not jobs_df.empty:
        for _, row in jobs_df.iterrows():
            st.markdown(f'<div class="job-card"><b>Job #{row.get("id")} - From: {row.get("farmer_name")}</b><br>Trays: {row.get("trays")} • Driver: {row.get("transporter_name","Not assigned")} • Status: {row.get("status")} • R{row.get("price")}</div>', unsafe_allow_html=True)
            if row.get("status")=="DELIVERED":
                if st.button(f"✅ CONFIRM RECEIVED Job {row.get('id')}", key=f"r{row.get('id')}"): supabase.table("transport_jobs").update({"status": "RECEIVED"}).eq("id", row.get("id")).execute(); st.success("Received!"); st.rerun()
    else: st.info("No deliveries yet")
    st.subheader("🛒 Order Eggs")
    fchoice = st.selectbox("Order From", ["Mshufarmi","Tshabalala Farming","Inkaba Farming"]); tq = st.number_input("Trays Needed", min_value=0)
    if st.button("📦 PLACE ORDER"): supabase.table("transport_jobs").insert({"farmer_name": fchoice, "buyer_name": bname, "trays": tq, "pickup_location": fchoice, "delivery_location": bname, "price": 250.0, "status": "REQUESTED"}).execute(); st.success("Order placed!"); st.rerun()
