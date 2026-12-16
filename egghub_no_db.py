import streamlit as st
import pandas as pd
from datetime import datetime, date
from supabase import create_client

# ================= CONFIG =================
st.set_page_config(page_title="EggPro SA", page_icon="🥚", layout="wide")

SUPABASE_URL = "https://pjfxffjktlfuygexnpoj.supabase.co"
SUPABASE_KEY = "sb_publishable_rtt27KyRg4XbaoXGzj4EZA_S611-t2V"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# ================= CSS =================
st.markdown("""
<style>
.main {background-color: #FFF8E1;}
h1, h2, h3 {color: #2E7D32;}
.stButton>button {background-color: #FF9800; color: white; font-weight: bold; border-radius: 10px; height: 45px; width: 100%;}
.metric-card {background: white; padding: 15px; border-radius: 12px; border-left: 5px solid #FF9800; box-shadow: 0 2px 5px rgba(0,0,0,0.1);}
</style>
""", unsafe_allow_html=True)

# ================= SESSION =================
if "user" not in st.session_state:
    st.session_state.user = None
if "role" not in st.session_state:
    st.session_state.role = None

# ================= LOGIN =================
if st.session_state.user is None:
    st.title("🥚 EggPro SA")
    st.subheader("Eggs | Chickens | Transport - All In One")
    st.markdown("---")

    role = st.selectbox("Login as", ["Farmer", "Transport", "Buyer"])
    phone = st.text_input("Phone Number", placeholder="e.g. 0761156354")
    pin = st.text_input("PIN", type="password", placeholder="e.g. 6354")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("LOGIN"):
            if not phone or not pin:
                st.error("Enter Phone + PIN")
            else:
                if role == "Farmer":
                    table = "farmers"
                elif role == "Transport":
                    table = "transporters"
                else:
                    table = "buyers"
                try:
                    res = supabase.table(table).select("*").eq("phone", phone).eq("pin", pin).execute()
                    if res.data:
                        st.session_state.user = res.data[0]
                        st.session_state.role = role
                        st.success(f"Welcome {res.data[0]['name']}!")
                        st.rerun()
                    else:
                        st.error("Wrong Phone or PIN - Try again")
                except Exception as e:
                    st.error(f"Login error: {e}")
    with col2:
        if st.button("REGISTER - R199 Token"):
            st.info("Contact Admin on WhatsApp to get Token, then Register.")

    st.markdown("---")
    st.caption("Farmer: Mshufarmi | Tshabalala Farming | Inkaba Farming")
    st.caption("Transport: MthethwaTrans | MdluliTrans | SbiyaTrans")
    st.caption("Buyer: Spar | Shoprite | NjabuloSpaza")
    st.stop()

# ================= LOGGED IN HEADER =================
user = st.session_state.user
role = st.session_state.role
st.sidebar.title(f"🥚 EggPro SA")
st.sidebar.write(f"**Name:** {user.get('name','')}")
st.sidebar.write(f"**Role:** {role}")
st.sidebar.write(f"**Phone:** {user.get('phone','')}")
st.sidebar.write(f"**Date:** {date.today()} | {datetime.now().strftime('%H:%M')}")
if st.sidebar.button("LOGOUT"):
    st.session_state.user = None
    st.session_state.role = None
    st.rerun()

# ================= FARMER DASHBOARD =================
if role == "Farmer":
    st.title(f"👨‍🌾 Welcome {user.get('name','')}")
    farmer_name = user.get('name','')

    # Fetch farmer data
    try:
        eggs_res = supabase.table("eggs").select("*").eq("farmer_name", farmer_name).execute()
        eggs_df = pd.DataFrame(eggs_res.data) if eggs_res.data else pd.DataFrame()
        sales_res = supabase.table("sales").select("*").eq("farmer_name", farmer_name).execute()
        sales_df = pd.DataFrame(sales_res.data) if sales_res.data else pd.DataFrame()
        flock_res = supabase.table("flock").select("*").eq("farmer_name", farmer_name).execute()
        flock_df = pd.DataFrame(flock_res.data) if flock_res.data else pd.DataFrame()
    except:
        eggs_df = pd.DataFrame(); sales_df = pd.DataFrame(); flock_df = pd.DataFrame()

    eggs_today = int(eggs_df['eggs'].sum()) if not eggs_df.empty and 'eggs' in eggs_df.columns else 0
    sales_today = float(sales_df['total'].sum()) if not sales_df.empty and 'total' in sales_df.columns else 0
    chickens_alive = int(flock_df['alive'].sum()) if not flock_df.empty and 'alive' in flock_df.columns else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🥚 EGGS TOTAL", eggs_today)
    c2.metric("🐔 CHICKENS ALIVE", chickens_alive)
    c3.metric("💰 SALES TOTAL", f"R{sales_today:.2f}")
    c4.metric("📦 TRAYS (30 eggs)", eggs_today // 30)

    tabs = st.tabs(["🥚 EGGS", "🐔 FLOCK", "🌾 FEED", "💉 HEALTH", "🛒 SALES", "💰 COSTS", "🚚 TRANSPORT", "🖨️ PRINT"])

    with tabs[0]:
        st.subheader("Record Eggs Today")
        eggs_input = st.number_input("How many eggs today?", min_value=0, step=1)
        if st.button("SAVE EGGS"):
            supabase.table("eggs").insert({"farmer_name": farmer_name, "eggs": eggs_input, "date": str(date.today())}).execute()
            st.success(f"Saved {eggs_input} eggs!")
            st.rerun()
        if not eggs_df.empty:
            st.dataframe(eggs_df)
            st.line_chart(eggs_df.set_index("date")["eggs"] if "date" in eggs_df.columns and "eggs" in eggs_df.columns else eggs_df)

    with tabs[1]:
        st.subheader("Flock")
        batch = st.text_input("Batch Name", placeholder="Batch 1")
        total_birds = st.number_input("Total Birds", min_value=0)
        alive = st.number_input("Alive", min_value=0)
        if st.button("SAVE FLOCK"):
            supabase.table("flock").insert({"farmer_name": farmer_name, "batch": batch, "total": total_birds, "alive": alive}).execute()
            st.success("Flock saved!")
            st.rerun()
        if not flock_df.empty:
            st.dataframe(flock_df)

    with tabs[2]:
        st.subheader("Feed")
        feed_kg = st.number_input("Feed given today (kg)", min_value=0.0)
        if st.button("SAVE FEED"):
            supabase.table("feed").insert({"farmer_name": farmer_name, "feed_kg": feed_kg, "date": str(date.today())}).execute()
            st.success(f"Saved {feed_kg}kg feed")
            st.rerun()

    with tabs[3]:
        st.subheader("Health / Mortality")
        died = st.number_input("Died today", min_value=0)
        reason = st.text_input("Why? Cold / Disease / Other")
        if st.button("SAVE HEALTH"):
            supabase.table("health").insert({"farmer_name": farmer_name, "died": died, "reason": reason, "date": str(date.today())}).execute()
            st.success("Health saved!")
            st.rerun()

    with tabs[4]:
        st.subheader("Sales")
        buyer = st.selectbox("Buyer", ["Spar", "Shoprite", "NjabuloSpaza", "Other"])
        trays = st.number_input("Trays Sold (30 eggs = 1 tray)", min_value=0)
        price_per_tray = st.number_input("Price per Tray R", min_value=0.0, value=55.0)
        total = trays * price_per_tray
        st.write(f"**Total: R{total:.2f}**")
        if st.button("SAVE SALE"):
            supabase.table("sales").insert({"farmer_name": farmer_name, "buyer_name": buyer, "trays": trays, "price": price_per_tray, "total": total, "date": str(date.today())}).execute()
            st.success(f"Sale saved R{total:.2f}")
            st.rerun()
        if not sales_df.empty:
            st.dataframe(sales_df)

    with tabs[5]:
        st.subheader("Costs")
        cost_type = st.selectbox("Cost Type", ["Feed", "Chicks", "Medicine", "Transport", "Other"])
        cost_amt = st.number_input("Amount R", min_value=0.0)
        if st.button("SAVE COST"):
            supabase.table("costs").insert({"farmer_name": farmer_name, "type": cost_type, "amount": cost_amt, "date": str(date.today())}).execute()
            st.success("Cost saved!")
            st.rerun()

    with tabs[6]:
        st.subheader("🚚 Request Transport")
        st.write("Farmer requests transport - Driver sees it in Transport tab")
        buyer_name = st.selectbox("Deliver To", ["Spar", "Shoprite", "NjabuloSpaza"])
        trays_trans = st.number_input("Trays to Transport", min_value=0)
        pickup = st.text_input("Pickup Location", value=farmer_name)
        delivery = st.text_input("Delivery Location", value=buyer_name)
        price_trans = st.number_input("Transport Price R", min_value=0.0, value=250.0)
        if st.button("REQUEST TRANSPORT"):
            supabase.table("transport_jobs").insert({
                "farmer_name": farmer_name,
                "buyer_name": buyer_name,
                "trays": trays_trans,
                "pickup_location": pickup,
                "delivery_location": delivery,
                "price": price_trans,
                "status": "REQUESTED"
            }).execute()
            st.success("Transport Requested! Driver will see it!")
            st.rerun()
        # Show my jobs
        try:
            jobs = supabase.table("transport_jobs").select("*").eq("farmer_name", farmer_name).execute()
            if jobs.data:
                st.dataframe(pd.DataFrame(jobs.data))
        except Exception as e:
            st.write("No transport jobs yet")

    with tabs[7]:
        st.subheader("Print Centre")
        if st.button("PRINT DAILY REPORT"):
            st.write(f"Daily Report - {farmer_name} - {date.today()} - Eggs: {eggs_today} - Sales: R{sales_today:.2f} - Chickens Alive: {chickens_alive}")

# ================= TRANSPORT DASHBOARD =================
elif role == "Transport":
    st.title(f"🚚 Welcome {user.get('name','')}")
    st.subheader("Transport Jobs - Accept, Pickup, Deliver")

    try:
        jobs_res = supabase.table("transport_jobs").select("*").order("id", desc=True).execute()
        jobs_df = pd.DataFrame(jobs_res.data) if jobs_res.data else pd.DataFrame()
    except:
        jobs_df = pd.DataFrame()

    # Stats
    if not jobs_df.empty:
        total_jobs = len(jobs_df)
        delivered = len(jobs_df[jobs_df['status'] == 'DELIVERED']) if 'status' in jobs_df.columns else 0
        total_earned = float(jobs_df[jobs_df['status'] == 'DELIVERED']['price'].sum()) if 'price' in jobs_df.columns and delivered > 0 else 0
    else:
        total_jobs = 0; delivered = 0; total_earned = 0

    c1, c2, c3 = st.columns(3)
    c1.metric("📦 TOTAL JOBS", total_jobs)
    c2.metric("✅ DELIVERED", delivered)
    c3.metric("💰 EARNED", f"R{total_earned:.2f}")

    st.markdown("---")
    st.subheader("Available Jobs - REQUESTED")

    if not jobs_df.empty:
        # Show REQUESTED jobs first
        requested = jobs_df[jobs_df['status'] == 'REQUESTED'] if 'status' in jobs_df.columns else pd.DataFrame()
        if not requested.empty:
            for idx, row in requested.iterrows():
                with st.container():
                    st.write(f"**Job #{row.get('id')}** - {row.get('farmer_name')} -> {row.get('buyer_name')} - {row.get('trays')} trays - R{row.get('price')} - Pickup: {row.get('pickup_location')} - Deliver: {row.get('delivery_location')}")
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button(f"ACCEPT Job {row.get('id')}", key=f"acc_{row.get('id')}"):
                            supabase.table("transport_jobs").update({"transporter_name": user.get('name',''), "status": "ACCEPTED"}).eq("id", row.get('id')).execute()
                            st.success("Accepted!")
                            st.rerun()
                    with col_b:
                        if st.button(f"PICKED UP Job {row.get('id')}", key=f"pick_{row.get('id')}"):
                            supabase.table("transport_jobs").update({"status": "PICKED UP"}).eq("id", row.get('id')).execute()
                            st.success("Picked Up!")
                            st.rerun()
                    st.markdown("---")
        else:
            st.info("No REQUESTED jobs right now - Check again later")

        st.subheader("My Jobs - ACCEPTED / PICKED UP")
        my_jobs = jobs_df[jobs_df['transporter_name'] == user.get('name','')] if 'transporter_name' in jobs_df.columns else pd.DataFrame()
        if not my_jobs.empty:
            for idx, row in my_jobs.iterrows():
                st.write(f"Job #{row.get('id')} - {row.get('farmer_name')} -> {row.get('buyer_name')} - {row.get('trays')} trays - Status: {row.get('status')} - R{row.get('price')}")
                if row.get('status') in ['ACCEPTED', 'PICKED UP']:
                    if st.button(f"MARK DELIVERED Job {row.get('id')}", key=f"del_{row.get('id')}"):
                        supabase.table("transport_jobs").update({"status": "DELIVERED"}).eq("id", row.get('id')).execute()
                        st.success("Delivered!")
                        st.rerun()
        else:
            st.info("You have no jobs yet")

        st.subheader("All Jobs History")
        st.dataframe(jobs_df)
    else:
        st.info("No jobs yet - Farmer must request transport first")

# ================= BUYER DASHBOARD =================
elif role == "Buyer":
    st.title(f"🛒 Welcome {user.get('name','')}")
    buyer_name = user.get('name','')
    try:
        jobs_res = supabase.table("transport_jobs").select("*").eq("buyer_name", buyer_name).order("id", desc=True).execute()
        jobs_df = pd.DataFrame(jobs_res.data) if jobs_res.data else pd.DataFrame()
    except:
        jobs_df = pd.DataFrame()

    st.subheader("Your Deliveries")
    if not jobs_df.empty:
        for idx, row in jobs_df.iterrows():
            st.write(f"Job #{row.get('id')} - From: {row.get('farmer_name')} - Trays: {row.get('trays')} - Driver: {row.get('transporter_name','Not assigned')} - Status: {row.get('status')} - Price: R{row.get('price')}")
            if row.get('status') == 'DELIVERED':
                if st.button(f"CONFIRM RECEIVED Job {row.get('id')}", key=f"rec_{row.get('id')}"):
                    supabase.table("transport_jobs").update({"status": "RECEIVED"}).eq("id", row.get('id')).execute()
                    st.success("Received Confirmed! Thank you!")
                    st.rerun()
            st.markdown("---")
        st.dataframe(jobs_df)
    else:
        st.info("No deliveries yet")

    st.subheader("Order Eggs")
    farmer_choice = st.selectbox("Order From Farmer", ["Mshufarmi", "Tshabalala Farming", "Inkaba Farming"])
    trays_order = st.number_input("Trays Needed", min_value=0)
    if st.button("PLACE ORDER"):
        supabase.table("transport_jobs").insert({
            "farmer_name": farmer_choice,
            "buyer_name": buyer_name,
            "trays": trays_order,
            "pickup_location": farmer_choice,
            "delivery_location": buyer_name,
            "price": 250.0,
            "status": "REQUESTED"
        }).execute()
        st.success(f"Order placed! {trays_order} trays from {farmer_choice}")
        st.rerun()
