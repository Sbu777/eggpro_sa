import streamlit as st
from supabase import create_client
from fpdf import FPDF
import datetime

st.set_page_config(page_title="EggPro - EggHub", layout="wide", page_icon="🥚")
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
ADMIN_PASSWORD = st.secrets.get("ADMIN_PASSWORD", "")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
today = str(datetime.date.today())

# ===== BEAUTY - ATTRACTIVE COLOURS - ONLY ONE HEADER =====
st.markdown("""
<style>
.stApp { background: linear-gradient(180deg, #FFF9C4 0%, #FFFDE7 30%, #E8F5E9 100%); }
h1, h2, h3 { color: #1B5E20 !important; }
div[data-testid="metric"] { background: white !important; border-radius: 18px !important; padding: 18px !important; box-shadow: 0 6px 20px rgba(0,0,0,0.08); border-top: 6px solid #FFB300 !important; }
div[data-testid="metric"] label { color: #FF8F00 !important; font-weight: 700 !important; }
div[data-testid="metric"] div { color: #1B5E20 !important; }
.stButton>button { background: linear-gradient(90deg, #2E7D32, #66BB6A) !important; color: white !important; border: none !important; border-radius: 14px !important; font-weight: 800 !important; padding: 12px !important; box-shadow: 0 4px 12px rgba(46,125,50,0.3); }
.stButton>button:hover { background: linear-gradient(90deg, #FF8F00, #FFB300) !important; color: white !important; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #1B5E20, #2E7D32) !important; }
section[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stTabs"] button { background: #FFE082 !important; border-radius: 12px 12px 0 0 !important; font-weight: 700 !important; color: #1B5E20 !important; }
[data-testid="stTabs"] button[aria-selected="true"] { background: #2E7D32 !important; color: white !important; }
.stTextInput input, .stNumberInput input, .stSelectbox div { border-radius: 12px !important; border: 2px solid #FFE082 !important; background: white !important; }
.login-card { background: white; padding: 28px; border-radius: 22px; box-shadow: 0 10px 30px rgba(0,0,0,0.12); border-top: 8px solid #FFB300; }
</style>
""", unsafe_allow_html=True)

# ONE HEADER ONLY - Never use st.title again after this!
st.markdown("""
<div style='text-align:center; padding:10px 0 0 0;'>
<div style='font-size:52px;'>🥚</div>
<div style='font-size:38px; font-weight:900; color:#1B5E20; line-height:1;'>EggPro <span style='color:#FF8F00;'>•</span> EggHub 🐔</div>
<div style='color:#5D4037; font-size:15px; margin-top:6px;'>Farmer / Owner &nbsp;•&nbsp; Transporter &nbsp;•&nbsp; Buyer &nbsp;•&nbsp; Admin - All in One Beautiful Place</div>
<div style='background:linear-gradient(90deg,#FFB300,#2E7D32); height:5px; border-radius:10px; margin:14px auto; width:220px;'></div>
</div>
""", unsafe_allow_html=True)

def make_pdf(title, lines):
    pdf = FPDF(); pdf.add_page(); pdf.set_font("Arial","B",16); pdf.cell(0,10,title,ln=True); pdf.set_font("Arial","",11)
    for l in lines: pdf.cell(0,8,str(l)[:110],ln=True)
    return pdf.output(dest="S").encode("latin-1")
def pdf_download(label, title, rows):
    if st.button(label):
        b = make_pdf(title, [f"{r}" for r in rows])
        st.download_button("⬇️ Download PDF", b, f"{title}.pdf", "application/pdf")
def get_stock(fname):
    r = supabase.table("egg_stock").select("*").eq("farmer_name", fname).order("id", desc=True).limit(1).execute().data
    return r[0] if r else {"eggs":0,"trays":0,"feed_kg":0}
def update_stock(fname, fphone, add_eggs=0, add_trays=0, add_feed=0, subtract_trays=0):
    cur = get_stock(fname)
    new_eggs = cur.get("eggs",0)+add_eggs-(subtract_trays*30)
    new_trays = cur.get("trays",0)+add_trays-subtract_trays
    new_feed = cur.get("feed_kg",0)+add_feed
    supabase.table("egg_stock").insert({"farmer_name":fname,"farmer_phone":fphone,"eggs":max(0,new_eggs),"trays":max(0,new_trays),"feed_kg":new_feed,"date":today}).execute()
    return new_trays

# ===== LOGIN - IN BEAUTIFUL CARD =====
if "user" not in st.session_state:
    col1,col2,col3 = st.columns([1,2,1])
    with col2:
        st.markdown("<div class='login-card'>", unsafe_allow_html=True)
        st.markdown("### 🔐 Welcome Back!")
        st.markdown("Login to your business")
        role = st.selectbox("I am a:", ["Farmer / Owner", "Transporter", "Buyer", "Admin (Platform Owner)"])
        phone = st.text_input("📱 Phone Number")
        pin = st.text_input("🔑 PIN / Password", type="password")
        if st.button("🚀 Login"):
            if role == "Admin (Platform Owner)":
                if pin == ADMIN_PASSWORD:
                    st.session_state.user = {"role":"Admin","name":"Platform Owner","phone":phone}; st.rerun()
                else: st.error("Wrong Admin Password")
            elif role == "Farmer / Owner":
                r = supabase.table("egg_farmers").select("*").eq("phone", phone).execute().data
                if not r:
                    supabase.table("egg_farmers").insert({"name":f"Farmer {phone}","phone":phone,"pin":pin}).execute()
                    r=[{"name":f"Farmer {phone}"}]
                st.session_state.user={"role":"Farmer","name":r[0]["name"],"phone":phone}; st.rerun()
            elif role == "Transporter":
                r = supabase.table("egg_transporters").select("*").eq("phone", phone).execute().data
                if not r:
                    supabase.table("egg_transporters").insert({"name":f"Transporter {phone}","phone":phone,"pin":pin,"vehicle":"","area":""}).execute()
                    r=[{"name":f"Transporter {phone}"}]
                st.session_state.user={"role":"Transporter","name":r[0]["name"],"phone":phone}; st.rerun()
            else:
                r = supabase.table("egg_buyers").select("*").eq("phone", phone).execute().data
                if not r:
                    supabase.table("egg_buyers").insert({"name":f"Buyer {phone}","phone":phone,"pin":pin,"type":"Buyer"}).execute()
                    r=[{"name":f"Buyer {phone}"}]
                st.session_state.user={"role":"Buyer","name":r[0]["name"],"phone":phone}; st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

user = st.session_state.user
st.sidebar.markdown(f"### 🥚 {user['role']}\n**{user['name']}**\n📱 {user['phone']}")
if st.sidebar.button("Logout"):
    del st.session_state.user; st.rerun()

# ===== FARMER / OWNER =====
if user["role"]=="Farmer":
    fname = user["name"]
    new_name = st.text_input("🏡 Your Farm / Business Name", value=fname)
    if new_name!=fname and st.button("Update My Business Name"):
        supabase.table("egg_farmers").update({"name":new_name}).eq("phone", user["phone"]).execute()
        st.session_state.user["name"]=new_name; st.rerun()
    fname = st.session_state.user["name"]
    stock = get_stock(fname)
    st.markdown(f"### 🐔 {fname} - Farmer / Owner Dashboard")
    c1,c2,c3 = st.columns(3)
    c1.metric("🥚 Eggs in Stock", stock.get("eggs",0)); c2.metric("📦 Trays in Stock", stock.get("trays",0)); c3.metric("🌾 Feed Kg", stock.get("feed_kg",0))
    tab1,tab2,tab3,tab4 = st.tabs(["🥚 Stock + Eggs","💊 Health + Flock","💰 Sales + Costs","📦 Orders + PDF"])
    with tab1:
        eggs = st.number_input("Eggs Collected Today", min_value=0, value=0)
        feed = st.number_input("Feed Used Kg", min_value=0.0, value=0.0)
        if st.button("🥚 SAVE EGGS + UPDATE STOCK"):
            supabase.table("eggs").insert({"farmer_name":fname,"eggs":eggs,"date":today}).execute()
            update_stock(fname, user["phone"], add_eggs=eggs, add_trays=eggs//30, add_feed=-feed if feed else 0)
            st.success(f"Saved! Stock now {get_stock(fname)['trays']} trays"); st.rerun()
        st.dataframe(supabase.table("egg_stock").select("*").eq("farmer_name", fname).order("id", desc=True).limit(20).execute().data)
    with tab2:
        died = st.number_input("Chickens Died", min_value=0, value=0); reason = st.text_input("Reason / Disease"); alive = st.number_input("Alive Now", min_value=0, value=0)
        if st.button("💊 SAVE HEALTH"):
            supabase.table("egg_health").insert({"farmer_name":fname,"died":died,"reason":reason,"alive":alive,"date":today}).execute(); st.success("Health Saved - Buyer & Admin can see it!")
        batch = st.text_input("Flock Batch Name"); total = st.number_input("Total in Batch", min_value=0, value=0)
        if st.button("🐔 SAVE FLOCK"):
            supabase.table("egg_flock").insert({"farmer_name":fname,"batch":batch,"total":total,"alive":total,"date":today}).execute(); st.success("Flock Saved!")
        st.dataframe(supabase.table("egg_health").select("*").eq("farmer_name", fname).order("id", desc=True).execute().data)
    with tab3:
        buyer = st.text_input("Buyer Name"); trays = st.number_input("Trays Sold", min_value=0, value=0); price = st.number_input("Price per Tray R", min_value=0.0, value=0.0)
        if st.button("💰 SAVE SALE"):
            supabase.table("egg_sales").insert({"farmer_name":fname,"buyer_name":buyer,"trays":trays,"price":price,"total":trays*price,"date":today}).execute()
            update_stock(fname, user["phone"], subtract_trays=trays); st.success("Sale Saved + Stock Subtracted!")
        ctype = st.selectbox("Cost Type", ["Feed","Medicine","Transport","Other"]); amt = st.number_input("Cost Amount R", min_value=0.0, value=0.0)
        if st.button("SAVE COST"):
            supabase.table("egg_costs").insert({"farmer_name":fname,"type":ctype,"amount":amt,"date":today}).execute(); st.success("Cost Saved!")
    with tab4:
        orders = supabase.table("egg_orders").select("*").eq("farmer_name", fname).order("id", desc=True).execute().data
        st.dataframe(orders)
        for o in orders:
            if o["status"]=="Pending":
                if st.button(f"✅ Approve Order #{o['id']} - {o['trays']} trays to {o['buyer_name']}", key=f"ap{o['id']}"):
                    supabase.table("egg_orders").update({"status":"Approved"}).eq("id", o["id"]).execute(); st.rerun()
        pdf_download("📄 Download My PDF Report", f"EggPro_{fname}_Report", orders)

# ===== BUYER =====
elif user["role"]=="Buyer":
    st.markdown(f"### 🛒 Buyer - {user['name']}")
    st.markdown("**🥚 LIVE Stock From All Farmers / Owners - Order Here, Stock Subtracts!**")
    all_stock = supabase.table("egg_stock").select("*").order("id", desc=True).execute().data
    seen={}
    for s in all_stock:
        if s["farmer_name"] not in seen: seen[s["farmer_name"]]=s
    for fname,s in seen.items():
        health = supabase.table("egg_health").select("*").eq("farmer_name", fname).order("id", desc=True).limit(1).execute().data
        htxt = f"💊 {health[0]['died']} died, {health[0]['reason']} - Alive {health[0]['alive']}" if health else "💊 No health record yet"
        st.success(f"**{fname}** | 📦 {s['trays']} Trays | 🥚 {s['eggs']} Eggs | 🌾 {s['feed_kg']}kg | {htxt}")
    st.divider()
    farmers=list(seen.keys())
    if farmers:
        chosen = st.selectbox("Choose Farmer / Owner", farmers)
        trays = st.number_input("Trays to Order", min_value=1, value=1)
        price = st.number_input("Price per Tray R", min_value=0.0, value=80.0)
        pickup = st.text_input("Pickup Location"); delivery = st.text_input("Delivery Location")
        if st.button("🛒 PLACE ORDER"):
            cur=get_stock(chosen)
            if trays>cur.get("trays",0): st.error(f"Not enough stock! {chosen} only has {cur.get('trays',0)} trays")
            else:
                supabase.table("egg_orders").insert({"farmer_name":chosen,"buyer_name":user["name"],"buyer_phone":user["phone"],"trays":trays,"price":price,"total":trays*price,"status":"Pending","pickup_location":pickup,"delivery_location":delivery,"date":today}).execute()
                update_stock(chosen, "", subtract_trays=trays)
                st.success(f"Ordered! {trays} trays subtracted from {chosen}. New stock: {get_stock(chosen)['trays']} trays"); st.rerun()
    st.dataframe(supabase.table("egg_orders").select("*").eq("buyer_phone", user["phone"]).order("id", desc=True).execute().data)
    pdf_download("📄 Download My Orders PDF", f"EggPro_Buyer_{user['name']}", supabase.table("egg_orders").select("*").eq("buyer_phone", user["phone"]).execute().data)

# ===== TRANSPORTER =====
elif user["role"]=="Transporter":
    st.markdown(f"### 🚚 Transporter - {user['name']} - Your Business")
    jobs = supabase.table("egg_orders").select("*").in_("status", ["Pending","Approved"]).order("id", desc=True).execute().data
    st.dataframe(jobs)
    for j in jobs:
        if st.button(f"🚚 TAKE JOB #{j['id']} - {j['trays']} trays {j['farmer_name']} -> {j['buyer_name']}", key=f"tj{j['id']}"):
            supabase.table("egg_orders").update({"transporter_name":user["name"],"status":"In Transit"}).eq("id", j["id"]).execute(); st.rerun()
    mine = supabase.table("egg_orders").select("*").eq("transporter_name", user["name"]).order("id", desc=True).execute().data
    st.markdown("### My Deliveries"); st.dataframe(mine)
    for m in mine:
        if m["status"]=="In Transit":
            if st.button(f"✅ Mark Delivered #{m['id']}", key=f"dl{m['id']}"):
                supabase.table("egg_orders").update({"status":"Delivered"}).eq("id", m["id"]).execute(); st.rerun()
    pdf_download("📄 Download My Deliveries PDF", f"EggPro_Transporter_{user['name']}", mine)

# ===== ADMIN - YOU =====
elif user["role"]=="Admin":
    st.markdown("### 👑 Admin - Platform Owner - You See ALL 3 Businesses")
    f=supabase.table("egg_farmers").select("*").execute().data; t=supabase.table("egg_transporters").select("*").execute().data; b=supabase.table("egg_buyers").select("*").execute().data; o=supabase.table("egg_orders").select("*").order("id", desc=True).execute().data; s=supabase.table("egg_stock").select("*").order("id", desc=True).execute().data; h=supabase.table("egg_health").select("*").order("id", desc=True).execute().data; sa=supabase.table("egg_sales").select("*").execute().data
    c1,c2,c3,c4=st.columns(4); c1.metric("🐔 Farmers/Owners", len(f)); c2.metric("🚚 Transporters", len(t)); c3.metric("🛒 Buyers", len(b)); c4.metric("📦 Total Orders", len(o))
    tab1,tab2,tab3,tab4=st.tabs(["📦 Stock + Health","📦 Orders","💰 Sales + Costs","📄 Full PDF"])
    with tab1: st.dataframe(s); st.dataframe(h)
    with tab2: st.dataframe(o)
    with tab3: st.dataframe(sa); st.dataframe(supabase.table("egg_costs").select("*").execute().data)
    with tab4: pdf_download("📄 Download FULL Platform PDF", "EggPro_Full_Platform_Report", o+s+h+sa)
