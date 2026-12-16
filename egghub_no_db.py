import streamlit as st
import pandas as pd
from datetime import datetime, date

st.set_page_config(page_title="EggPro SA 🥚", page_icon="🥚", layout="wide")

# ========== SUPABASE FROM YOUR SECRETS - DO NOT HARDCODE ==========
supabase = None
HAS_DB = False
ADMIN_PASSWORD = ""
try:
    from supabase import create_client
    SUPABASE_URL = st.secrets["sb_publishable_rtt27KyRg4XbaoXGzj4EZA_S611-t2V"]
    SUPABASE_KEY = st.secrets["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBqZnhmZmprdGxmdXlnZXhucG9qIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTYwNTA4MzQsImV4cCI6MjExMTYyNjgzNH0.qGNHIkmjh583zadcpszlKr4ZKms4BmHFKMtoBp3qZkE"]
    ADMIN_PASSWORD = st.secrets.get("ADMIN_PASSWORD", "")
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    HAS_DB = True
except Exception as e:
    supabase = None
    HAS_DB = False

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&display=swap');
* {font-family: 'Poppins', sans-serif;}
h1 {color: #1B5E20 !important; font-weight: 800 !important;}
.stButton>button {background: linear-gradient(90deg, #FF9800, #F57C00) !important; color: white !important; font-weight: 700 !important; border: none !important; border-radius: 14px !important; height: 50px !important; box-shadow: 0 4px 12px rgba(245,124,0,0.3);}
div[data-testid="stMetric"] {background: white; padding: 18px; border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); border-top: 4px solid #FF9800;}
.top-banner {background: linear-gradient(90deg, #2E7D32, #66BB6A); padding: 20px; border-radius: 16px; color: white; text-align: center; margin-bottom: 20px;}
.top-banner h1 {color: white !important; margin: 0;}
.card {background: white; padding: 20px; border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); margin-bottom: 15px;}
.job-card {background: #FFF3E0; border-left: 6px solid #FF9800; padding: 16px; border-radius: 12px; margin-bottom: 12px;}
</style>
""", unsafe_allow_html=True)

if "user" not in st.session_state: st.session_state.user = None
if "role" not in st.session_state: st.session_state.role = None

# ========== LOGIN ==========
if st.session_state.user is None:
    st.markdown('<div class="top-banner"><h1>🥚 EggPro SA</h1><p style="font-size:18px; margin:0;">Eggs • Chickens • Transport • All In One</p><p style="margin:0; opacity:0.9;">Mshufarmi • Tshabalala • Inkaba | MthethwaTrans • MdluliTrans • SbiyaTrans | Spar • Shoprite • NjabuloSpaza</p></div>', unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)
    c1.markdown('<div class="card" style="text-align:center;"><h2>👨‍🌾</h2><b>Farmer</b><br>Eggs, Feed, Sales</div>', unsafe_allow_html=True)
    c2.markdown('<div class="card" style="text-align:center; border:2px solid #FF9800;"><h2>🚚</h2><b>Transport</b><br>Jobs, Deliver, Earn</div>', unsafe_allow_html=True)
    c3.markdown('<div class="card" style="text-align:center;"><h2>🛒</h2><b>Buyer</b><br>Order, Receive</div>', unsafe_allow_html=True)
    c4.markdown('<div class="card" style="text-align:center; border:2px solid #2E7D32;"><h2>👑</h2><b>Admin (You)</b><br>Add People Who Paid</div>', unsafe_allow_html=True)
    if not HAS_DB:
        st.error("❌ Supabase not connected - Check Secrets in Streamlit Cloud, then REBOOT!")
    role = st.selectbox("Login as", ["Farmer", "Transport", "Buyer", "Admin"])
    phone = st.text_input("📱 Phone", placeholder="e.g. 0761156354")
    pin = st.text_input("🔑 PIN / Password", type="password", placeholder="Transport: 6354 | Admin: Your ADMIN_PASSWORD")
    if st.button("🚀 LOGIN", use_container_width=True):
        if role == "Admin":
            # Admin uses ADMIN_PASSWORD from Secrets - Phone can be your phone, PIN must match secret
            if pin.strip() == ADMIN_PASSWORD and ADMIN_PASSWORD != "":
                st.session_state.user = {"name": "Admin (You)", "phone": phone}
                st.session_state.role = "Admin"
                st.rerun()
            else:
                st.error("❌ Wrong Admin Password - Must match ADMIN_PASSWORD in Secrets!")
        else:
            if not HAS_DB: st.error("Connect Supabase first!")
            elif not phone or not pin: st.error("Enter Phone + PIN")
            else:
                table = {"Farmer":"farmers","Transport":"transporters","Buyer":"buyers"}[role]
                try:
                    res = supabase.table(table).select("*").eq("phone", phone.strip()).eq("pin", pin.strip()).execute()
                    if res.data:
                        st.session_state.user = res.data[0]; st.session_state.role = role; st.rerun()
                    else: st.error("❌ Wrong Phone/PIN - Ask Admin to register you. Mthethwa: 0761156354 / 6354")
                except Exception as e:
                    st.error(f"Login error: {e}")
                    st.info("Fix in Supabase SQL: GRANT SELECT ON public.transporters TO anon; + ALTER TABLE transporters DISABLE ROW LEVEL SECURITY;")
    st.info("💡 Farmer paid R199? Admin must add you! Contact Admin to register.")
    st.stop()

user = st.session_state.user; role = st.session_state.role
st.markdown(f'<div class="top-banner"><h1>🥚 EggPro SA - {role}</h1><p style="margin:0;">Welcome {user.get("name","")} • {date.today()} | {datetime.now().strftime("%H:%M")}</p></div>', unsafe_allow_html=True)
if st.sidebar.button("🚪 LOGOUT"):
    st.session_state.user=None; st.session_state.role=None; st.rerun()

def get_table(name, filters=None):
    if not HAS_DB: return pd.DataFrame()
    try:
        q = supabase.table(name).select("*")
        if filters:
            for k,v in filters.items(): q=q.eq(k,v)
        res=q.execute(); return pd.DataFrame(res.data) if res.data else pd.DataFrame()
    except: return pd.DataFrame()

# ========== ADMIN ==========
if role == "Admin":
    st.title("👑 Admin Panel - YOU Control Everything")
    st.write("Farmer paid R199? Add him here! Then send him his Phone + PIN!")
    farmers_df=get_table("farmers"); trans_df=get_table("transporters"); buyers_df=get_table("buyers"); jobs_df=get_table("transport_jobs")
    c1,c2,c3,c4=st.columns(4); c1.metric("👨‍🌾 Farmers",len(farmers_df)); c2.metric("🚚 Transporters",len(trans_df)); c3.metric("🛒 Buyers",len(buyers_df)); c4.metric("📦 Jobs",len(jobs_df))
    tabs=st.tabs(["➕ ADD FARMER","➕ ADD TRANSPORT","➕ ADD BUYER","📋 ALL PEOPLE","📦 ALL JOBS"])
    with tabs[0]:
        st.subheader("Add Farmer - After he paid R199")
        n=st.text_input("Farmer Name",key="fn"); p=st.text_input("Phone",key="fp"); pi=st.text_input("PIN to give him",value="1234",key="fpin")
        if st.button("✅ REGISTER FARMER"):
            supabase.table("farmers").insert({"name":n,"phone":p,"pin":pi}).execute(); st.success(f"Farmer {n} registered! Login: {p} / {pi}"); st.rerun()
        st.dataframe(farmers_df,use_container_width=True)
    with tabs[1]:
        st.subheader("Add Transporter / Driver")
        n=st.text_input("Driver Name",key="tn"); p=st.text_input("Phone",key="tp"); pi=st.text_input("PIN",value="6354",key="tpin"); v=st.text_input("Vehicle",value="Bakkie",key="tv"); a=st.text_input("Area",value="Burgersfort",key="ta")
        if st.button("✅ REGISTER TRANSPORTER"):
            supabase.table("transporters").insert({"name":n,"phone":p,"pin":pi,"vehicle":v,"area":a}).execute(); st.success(f"Driver {n} registered! Login: {p} / {pi}"); st.rerun()
        st.dataframe(trans_df,use_container_width=True)
    with tabs[2]:
        st.subheader("Add Buyer")
        n=st.text_input("Buyer Name",key="bn"); p=st.text_input("Phone",key="bp"); pi=st.text_input("PIN",value="1234",key="bpin")
        if st.button("✅ REGISTER BUYER"):
            supabase.table("buyers").insert({"name":n,"phone":p,"pin":pi,"type":"Shop"}).execute(); st.success(f"Buyer {n} registered!"); st.rerun()
        st.dataframe(buyers_df,use_container_width=True)
    with tabs[3]:
        st.write("Farmers"); st.dataframe(farmers_df,use_container_width=True); st.write("Transporters"); st.dataframe(trans_df,use_container_width=True); st.write("Buyers"); st.dataframe(buyers_df,use_container_width=True)
    with tabs[4]:
        st.dataframe(jobs_df,use_container_width=True)

elif role == "Farmer":
    fname=user.get("name",""); eggs_df=get_table("eggs",{"farmer_name":fname}); sales_df=get_table("sales",{"farmer_name":fname}); flock_df=get_table("flock",{"farmer_name":fname})
    eggs_today=int(eggs_df["eggs"].sum()) if not eggs_df.empty and "eggs" in eggs_df.columns else 0
    sales_total=float(sales_df["total"].sum()) if not sales_df.empty and "total" in sales_df.columns else 0
    alive=int(flock_df["alive"].sum()) if not flock_df.empty and "alive" in flock_df.columns else 0
    c1,c2,c3,c4=st.columns(4); c1.metric("🥚 EGGS",eggs_today); c2.metric("🐔 ALIVE",alive); c3.metric("💰 SALES",f"R{sales_total:.2f}"); c4.metric("📦 TRAYS",eggs_today//30)
    tabs=st.tabs(["🥚 EGGS","🐔 FLOCK","🌾 FEED","💉 HEALTH","🛒 SALES","🚚 TRANSPORT"])
    with tabs[0]:
        n=st.number_input("Eggs today?",min_value=0)
        if st.button("💾 SAVE EGGS"): supabase.table("eggs").insert({"farmer_name":fname,"eggs":n,"date":str(date.today())}).execute(); st.success("Saved!"); st.rerun()
        if not eggs_df.empty: st.dataframe(eggs_df,use_container_width=True)
    with tabs[1]:
        b=st.text_input("Batch"); tot=st.number_input("Total",min_value=0); al=st.number_input("Alive",min_value=0)
        if st.button("💾 SAVE FLOCK"): supabase.table("flock").insert({"farmer_name":fname,"batch":b,"total":tot,"alive":al}).execute(); st.rerun()
        if not flock_df.empty: st.dataframe(flock_df,use_container_width=True)
    with tabs[2]:
        kg=st.number_input("Feed kg",min_value=0.0)
        if st.button("💾 SAVE FEED"): supabase.table("feed").insert({"farmer_name":fname,"feed_kg":kg,"date":str(date.today())}).execute(); st.rerun()
    with tabs[3]:
        d=st.number_input("Died",min_value=0); r=st.text_input("Why?")
        if st.button("💾 SAVE HEALTH"): supabase.table("health").insert({"farmer_name":fname,"died":d,"reason":r,"date":str(date.today())}).execute(); st.rerun()
    with tabs[4]:
        buyer=st.selectbox("Buyer",["Spar","Shoprite","NjabuloSpaza"]); trays=st.number_input("Trays",min_value=0); price=st.number_input("Price/Tray",value=55.0)
        if st.button("💾 SAVE SALE"): supabase.table("sales").insert({"farmer_name":fname,"buyer_name":buyer,"trays":trays,"price":price,"total":trays*price,"date":str(date.today())}).execute(); st.success("Sale saved!"); st.rerun()
        if not sales_df.empty: st.dataframe(sales_df,use_container_width=True)
    with tabs[5]:
        bn=st.selectbox("Deliver To",["Spar","Shoprite","NjabuloSpaza"]); tt=st.number_input("Trays to Transport",min_value=0); pr=st.number_input("Transport Price R",value=250.0)
        if st.button("📦 REQUEST TRANSPORT"): supabase.table("transport_jobs").insert({"farmer_name":fname,"buyer_name":bn,"trays":tt,"pickup_location":fname,"delivery_location":bn,"price":pr,"status":"REQUESTED"}).execute(); st.success("Requested!"); st.rerun()
        st.dataframe(get_table("transport_jobs",{"farmer_name":fname}),use_container_width=True)

elif role == "Transport":
    tname=user.get("name",""); jobs_df=get_table("transport_jobs")
    c1,c2,c3=st.columns(3); c1.metric("📦 JOBS",len(jobs_df)); c2.metric("✅ DELIVERED",len(jobs_df[jobs_df["status"]=="DELIVERED"]) if not jobs_df.empty and "status" in jobs_df.columns else 0); c3.metric("💰 EARNED",f"R{float(jobs_df[jobs_df['status']=='DELIVERED']['price'].sum()):.2f}" if not jobs_df.empty and "status" in jobs_df.columns and len(jobs_df[jobs_df['status']=='DELIVERED'])>0 else "R0")
    st.markdown("### 🟠 Available Jobs")
    if not jobs_df.empty and "status" in jobs_df.columns:
        req=jobs_df[jobs_df["status"]=="REQUESTED"]
        if not req.empty:
            for _,row in req.iterrows():
                st.markdown(f'<div class="job-card"><b>Job #{row.get("id")} - {row.get("farmer_name")} → {row.get("buyer_name")}</b><br>📦 {row.get("trays")} trays • 💰 R{row.get("price")} • 📍 {row.get("pickup_location")} → {row.get("delivery_location")}</div>', unsafe_allow_html=True)
                ca,cb=st.columns(2)
                with ca:
                    if st.button(f"✅ ACCEPT Job {row.get('id')}", key=f"a{row.get('id')}"): supabase.table("transport_jobs").update({"transporter_name":tname,"status":"ACCEPTED"}).eq("id",row.get("id")).execute(); st.rerun()
                with cb:
                    if st.button(f"📦 PICKED UP {row.get('id')}", key=f"p{row.get('id')}"): supabase.table("transport_jobs").update({"status":"PICKED UP"}).eq("id",row.get("id")).execute(); st.rerun()
        else: st.info("No REQUESTED jobs - Farmer must request first")
        st.markdown("### 🚚 My Jobs")
        my=jobs_df[jobs_df["transporter_name"]==tname] if "transporter_name" in jobs_df.columns else pd.DataFrame()
        if not my.empty:
            for _,row in my.iterrows():
                st.write(f"Job #{row.get('id')} - {row.get('farmer_name')} → {row.get('buyer_name')} - {row.get('status')}")
                if row.get("status") in ["ACCEPTED","PICKED UP"]:
                    if st.button(f"🎉 DELIVERED {row.get('id')}", key=f"d{row.get('id')}"): supabase.table("transport_jobs").update({"status":"DELIVERED"}).eq("id",row.get("id")).execute(); st.rerun()
        st.dataframe(jobs_df,use_container_width=True)
    else: st.info("No jobs yet")

elif role == "Buyer":
    bname=user.get("name",""); jobs_df=get_table("transport_jobs",{"buyer_name":bname})
    st.subheader("📦 Your Deliveries")
    if not jobs_df.empty:
        for _,row in jobs_df.iterrows():
            st.markdown(f'<div class="job-card"><b>Job #{row.get("id")} - From {row.get("farmer_name")}</b><br>Trays: {row.get("trays")} • Driver: {row.get("transporter_name","Not assigned")} • Status: {row.get("status")}</div>', unsafe_allow_html=True)
            if row.get("status")=="DELIVERED":
                if st.button(f"✅ RECEIVED {row.get('id')}", key=f"r{row.get('id')}"): supabase.table("transport_jobs").update({"status":"RECEIVED"}).eq("id",row.get("id")).execute(); st.rerun()
    else: st.info("No deliveries yet")
    fchoice=st.selectbox("Order From",["Mshufarmi","Tshabalala Farming","Inkaba Farming"]); tq=st.number_input("Trays",min_value=0)
    if st.button("📦 PLACE ORDER"): supabase.table("transport_jobs").insert({"farmer_name":fchoice,"buyer_name":bname,"trays":tq,"pickup_location":fchoice,"delivery_location":bname,"price":250.0,"status":"REQUESTED"}).execute(); st.success("Order placed!"); st.rerun()
