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

# ===== BEAUTY =====
st.markdown("""
<style>
.stApp { background: linear-gradient(180deg, #FFF9C4 0%, #FFFDE7 30%, #E8F5E9 100%); }
h1,h2,h3 { color: #1B5E20 !important; }
div[data-testid="metric"] { background: white !important; border-radius: 18px !important; padding: 18px !important; box-shadow: 0 6px 20px rgba(0,0,0,0.08); border-top: 6px solid #FFB300 !important; }
.stButton>button { background: linear-gradient(90deg, #2E7D32, #66BB6A) !important; color: white !important; border: none !important; border-radius: 14px !important; font-weight: 800 !important; padding: 12px !important; }
.stButton>button:hover { background: linear-gradient(90deg, #FF8F00, #FFB300) !important; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #1B5E20, #2E7D32) !important; }
section[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stTabs"] button { background: #FFE082 !important; border-radius: 12px 12px 0 0 !important; font-weight: 700 !important; color: #1B5E20 !important; }
[data-testid="stTabs"] button[aria-selected="true"] { background: #2E7D32 !important; color: white !important; }
.stTextInput input, .stNumberInput input { border-radius: 12px !important; border: 2px solid #FFE082 !important; background: white !important; }
.login-card { background: white; padding: 28px; border-radius: 22px; box-shadow: 0 10px 30px rgba(0,0,0,0.12); border-top: 8px solid #FFB300; }
.demand-card { background: #FFF3E0; padding: 14px; border-radius: 14px; border-left: 6px solid #FF8F00; margin: 8px 0; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style='text-align:center;'>
<div style='font-size:52px;'>🥚</div>
<div style='font-size:38px; font-weight:900; color:#1B5E20;'>EggPro <span style='color:#FF8F00;'>•</span> EggHub 🐔</div>
<div style='color:#5D4037;'>Farmer / Owner • Transporter • Buyer • Admin</div>
<div style='background:linear-gradient(90deg,#FFB300,#2E7D32); height:5px; border-radius:10px; margin:14px auto; width:220px;'></div>
</div>
""", unsafe_allow_html=True)

def make_pdf(title, lines):
    pdf=FPDF(); pdf.add_page(); pdf.set_font("Arial","B",16); pdf.cell(0,10,title,ln=True); pdf.set_font("Arial","",11)
    for l in lines: pdf.cell(0,8,str(l)[:110],ln=True)
    return pdf.output(dest="S").encode("latin-1")
def pdf_download(label,title,rows):
    if st.button(label):
        b=make_pdf(title,[f"{r}" for r in rows]); st.download_button("⬇️ Download PDF",b,f"{title}.pdf","application/pdf")
def get_stock(fname):
    r=supabase.table("egg_stock").select("*").eq("farmer_name",fname).order("id",desc=True).limit(1).execute().data
    return r[0] if r else {"eggs":0,"trays":0,"feed_kg":0}
def update_stock(fname,fphone,add_eggs=0,add_trays=0,add_feed=0,subtract_trays=0):
    cur=get_stock(fname); new_eggs=cur.get("eggs",0)+add_eggs-(subtract_trays*30); new_trays=cur.get("trays",0)+add_trays-subtract_trays; new_feed=cur.get("feed_kg",0)+add_feed
    supabase.table("egg_stock").insert({"farmer_name":fname,"farmer_phone":fphone,"eggs":max(0,new_eggs),"trays":max(0,new_trays),"feed_kg":new_feed,"date":today}).execute()
    return new_trays

# ===== ADD NEW MEMBER - LIKE INKABI FARM! =====
def add_member_form():
    st.markdown("### ➕ Add New Member - Like Inkabi Farm!")
    with st.form("add_member"):
        mtype = st.selectbox("Member Type", ["Farmer / Owner","Transporter","Buyer"])
        mname = st.text_input("Full Name / Farm Name - e.g. Inkabi Farm")
        mphone = st.text_input("Phone - e.g. 0761156354")
        mpin = st.text_input("PIN - e.g. 6354", type="password")
        mvehicle = st.text_input("Vehicle (Transporter only)")
        marea = st.text_input("Area / Location")
        submit = st.form_submit_button("➕ ADD MEMBER")
        if submit:
            if not mname or not mphone: st.error("Name + Phone needed!")
            else:
                if mtype=="Farmer / Owner":
                    supabase.table("egg_farmers").insert({"name":mname,"phone":mphone,"pin":mpin}).execute()
                elif mtype=="Transporter":
                    supabase.table("egg_transporters").insert({"name":mname,"phone":mphone,"pin":mpin,"vehicle":mvehicle,"area":marea}).execute()
                else:
                    supabase.table("egg_buyers").insert({"name":mname,"phone":mphone,"pin":mpin,"type":marea}).execute()
                st.success(f"✅ {mname} added as {mtype}! They can now login with Phone {mphone} + PIN {mpin}")
    # Show all members
    st.markdown("**All Members:**")
    st.write("🐔 Farmers:", supabase.table("egg_farmers").select("*").execute().data)
    st.write("🚚 Transporters:", supabase.table("egg_transporters").select("*").execute().data)
    st.write("🛒 Buyers:", supabase.table("egg_buyers").select("*").execute().data)

# ===== LOGIN =====
if "user" not in st.session_state:
    c1,c2,c3=st.columns([1,2,1])
    with c2:
        st.markdown("<div class='login-card'>", unsafe_allow_html=True)
        st.markdown("### 🔐 Welcome Back!")
        role=st.selectbox("I am a:", ["Farmer / Owner","Transporter","Buyer","Admin (Platform Owner)"])
        phone=st.text_input("📱 Phone Number"); pin=st.text_input("🔑 PIN / Password", type="password")
        if st.button("🚀 Login"):
            if role=="Admin (Platform Owner)":
                if pin==ADMIN_PASSWORD: st.session_state.user={"role":"Admin","name":"Platform Owner","phone":phone}; st.rerun()
                else: st.error("Wrong Admin Password")
            elif role=="Farmer / Owner":
                r=supabase.table("egg_farmers").select("*").eq("phone",phone).execute().data
                if not r: st.error("Not found! Ask Admin to Add You as Member first!")
                else: st.session_state.user={"role":"Farmer","name":r[0]["name"],"phone":phone}; st.rerun()
            elif role=="Transporter":
                r=supabase.table("egg_transporters").select("*").eq("phone",phone).execute().data
                if not r: st.error("Not found! Ask Admin to Add You!")
                else: st.session_state.user={"role":"Transporter","name":r[0]["name"],"phone":phone}; st.rerun()
            else:
                r=supabase.table("egg_buyers").select("*").eq("phone",phone).execute().data
                if not r: st.error("Not found! Ask Admin to Add You!")
                else: st.session_state.user={"role":"Buyer","name":r[0]["name"],"phone":phone}; st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("**New here?** Ask Admin to Add You as Member - Like Inkabi Farm!")
    st.stop()

user=st.session_state.user
st.sidebar.markdown(f"### 🥚 {user['role']}\n**{user['name']}**\n📱 {user['phone']}")
if st.sidebar.button("Logout"): del st.session_state.user; st.rerun()

# ===== FARMER =====
if user["role"]=="Farmer":
    fname=user["name"]; stock=get_stock(fname)
    st.markdown(f"### 🐔 {fname} - Farmer / Owner Dashboard")
    c1,c2,c3=st.columns(3); c1.metric("🥚 Eggs", stock.get("eggs",0)); c2.metric("📦 Trays", stock.get("trays",0)); c3.metric("🌾 Feed Kg", stock.get("feed_kg",0))
    # DEMAND - Farmer sees what Buyers want even if no stock!
    st.markdown("### 🔥 BUYER DEMAND - What Buyers Want Right Now!")
    demands=supabase.table("egg_demand").select("*").eq("status","Open").order("id",desc=True).execute().data
    if not demands: st.info("No demand yet. Buyers will post here when they want eggs!")
    for d in demands:
        st.markdown(f"<div class='demand-card'>🛒 <b>{d['buyer_name']}</b> wants <b>{d['trays_wanted']} trays</b> at R{d['price_offer']}/tray - 📍 {d['location']} - {d['date']} </div>", unsafe_allow_html=True)
        if st.button(f"✅ I Can Supply - {d['trays_wanted']} trays to {d['buyer_name']}", key=f"sup{d['id']}"):
            supabase.table("egg_demand").update({"status":"Supplied"}).eq("id", d["id"]).execute(); st.success("You accepted demand! Contact buyer!"); st.rerun()
    tab1,tab2,tab3,tab4,tab5=st.tabs(["🥚 Stock","💊 Health","💰 Sales","📦 Orders","➕ Add Member"])
    with tab1:
        eggs=st.number_input("Eggs Collected", min_value=0, value=0); feed=st.number_input("Feed Used Kg", min_value=0.0, value=0.0)
        if st.button("🥚 SAVE EGGS"):
            supabase.table("eggs").insert({"farmer_name":fname,"eggs":eggs,"date":today}).execute()
            update_stock(fname,user["phone"],add_eggs=eggs,add_trays=eggs//30,add_feed=-feed if feed else 0); st.success("Saved!"); st.rerun()
        st.dataframe(supabase.table("egg_stock").select("*").eq("farmer_name",fname).order("id",desc=True).limit(20).execute().data)
    with tab2:
        died=st.number_input("Died", min_value=0, value=0); reason=st.text_input("Reason"); alive=st.number_input("Alive", min_value=0, value=0)
        if st.button("💊 SAVE HEALTH"):
            supabase.table("egg_health").insert({"farmer_name":fname,"died":died,"reason":reason,"alive":alive,"date":today}).execute(); st.success("Health Saved!")
        st.dataframe(supabase.table("egg_health").select("*").eq("farmer_name",fname).order("id",desc=True).execute().data)
    with tab3:
        buyer=st.text_input("Buyer Name"); trays=st.number_input("Trays Sold", min_value=0, value=0); price=st.number_input("Price R", min_value=0.0, value=0.0)
        if st.button("💰 SAVE SALE"):
            supabase.table("egg_sales").insert({"farmer_name":fname,"buyer_name":buyer,"trays":trays,"price":price,"total":trays*price,"date":today}).execute()
            update_stock(fname,user["phone"],subtract_trays=trays); st.success("Sale + Stock Subtracted!")
    with tab4:
        orders=supabase.table("egg_orders").select("*").eq("farmer_name",fname).order("id",desc=True).execute().data; st.dataframe(orders)
        for o in orders:
            if o["status"]=="Pending":
                if st.button(f"✅ Approve #{o['id']} - {o['trays']} trays to {o['buyer_name']}", key=f"ap{o['id']}"):
                    supabase.table("egg_orders").update({"status":"Approved"}).eq("id",o["id"]).execute(); st.rerun()
        pdf_download("📄 Download My PDF", f"EggPro_{fname}", orders)
    with tab5: add_member_form()

# ===== BUYER - BEAUTIFUL WITH PIC =====
elif user["role"]=="Buyer":
    # NICE PIC BANNER
    st.image("https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=1200&q=80", caption="🥚 Fresh Farm Eggs - Direct From Farmers!", use_container_width=True)
    st.markdown(f"### 🛒 Welcome {user['name']} - Fresh Eggs Market!")
    st.markdown("**Buy direct from farmers. Your order subtracts stock. If no stock, post DEMAND and farmers will supply you!**")
    # DEMAND FORM - Works even if NO stock!
    st.markdown("### 🔥 Post DEMAND - Even If No Stock! Farmers Will See You!")
    with st.form("demand"):
        tw=st.number_input("How many Trays do you want?", min_value=1, value=10)
        po=st.number_input("Price you will pay per Tray R", min_value=0.0, value=80.0)
        loc=st.text_input("Your Location")
        if st.form_submit_button("📢 POST DEMAND"):
            supabase.table("egg_demand").insert({"buyer_name":user["name"],"buyer_phone":user["phone"],"trays_wanted":tw,"price_offer":po,"location":loc,"status":"Open","date":today}).execute()
            st.success(f"Demand Posted! All farmers can now see you want {tw} trays!"); st.rerun()
    st.markdown("### 🥚 LIVE Stock From Farmers")
    all_stock=supabase.table("egg_stock").select("*").order("id",desc=True).execute().data
    seen={}
    for s in all_stock:
        if s["farmer_name"] not in seen: seen[s["farmer_name"]]=s
    if not seen: st.warning("No stock right now - But post DEMAND above! Farmers will see it and supply you!")
    for fname,s in seen.items():
        health=supabase.table("egg_health").select("*").eq("farmer_name",fname).order("id",desc=True).limit(1).execute().data
        htxt=f"💊 {health[0]['died']} died, {health[0]['reason']} - Alive {health[0]['alive']}" if health else "💊 No health yet"
        st.success(f"**{fname}** | 📦 {s['trays']} Trays | 🥚 {s['eggs']} Eggs | {htxt}")
        # Small farm pic per farmer
        st.image("https://images.unsplash.com/photo-1548550023-2bdb3c5beed7?w=800&q=60", width=300)
    farmers=list(seen.keys())
    if farmers:
        chosen=st.selectbox("Choose Farmer", farmers); trays=st.number_input("Trays to Order", min_value=1, value=1); price=st.number_input("Price R", min_value=0.0, value=80.0)
        pickup=st.text_input("Pickup"); delivery=st.text_input("Delivery")
        if st.button("🛒 PLACE ORDER - Stock Will Subtract"):
            cur=get_stock(chosen)
            if trays>cur.get("trays",0): st.error(f"Only {cur.get('trays',0)} trays left! Post DEMAND for more!")
            else:
                supabase.table("egg_orders").insert({"farmer_name":chosen,"buyer_name":user["name"],"buyer_phone":user["phone"],"trays":trays,"price":price,"total":trays*price,"status":"Pending","pickup_location":pickup,"delivery_location":delivery,"date":today}).execute()
                update_stock(chosen,"",subtract_trays=trays); st.success(f"Ordered! Stock now {get_stock(chosen)['trays']} trays"); st.rerun()
    st.markdown("### My Orders + My Demands")
    st.dataframe(supabase.table("egg_orders").select("*").eq("buyer_phone",user["phone"]).order("id",desc=True).execute().data)
    st.dataframe(supabase.table("egg_demand").select("*").eq("buyer_phone",user["phone"]).order("id",desc=True).execute().data)
    pdf_download("📄 Download My PDF", f"Buyer_{user['name']}", supabase.table("egg_orders").select("*").eq("buyer_phone",user["phone"]).execute().data)

# ===== TRANSPORTER =====
elif user["role"]=="Transporter":
    st.markdown(f"### 🚚 Transporter - {user['name']}")
    jobs=supabase.table("egg_orders").select("*").in_("status",["Pending","Approved"]).order("id",desc=True).execute().data; st.dataframe(jobs)
    for j in jobs:
        if st.button(f"🚚 TAKE JOB #{j['id']} - {j['trays']} trays {j['farmer_name']} -> {j['buyer_name']}", key=f"tj{j['id']}"):
            supabase.table("egg_orders").update({"transporter_name":user["name"],"status":"In Transit"}).eq("id",j["id"]).execute(); st.rerun()
    mine=supabase.table("egg_orders").select("*").eq("transporter_name",user["name"]).order("id",desc=True).execute().data
    st.markdown("### My Deliveries"); st.dataframe(mine)
    for m in mine:
        if m["status"]=="In Transit":
            if st.button(f"✅ Delivered #{m['id']}", key=f"dl{m['id']}"):
                supabase.table("egg_orders").update({"status":"Delivered"}).eq("id",m["id"]).execute(); st.rerun()
    pdf_download("📄 My PDF", f"Transporter_{user['name']}", mine)

# ===== ADMIN - YOU - 4TH =====
elif user["role"]=="Admin":
    st.markdown("### 👑 Admin - Platform Owner - All 3 Businesses")
    f=supabase.table("egg_farmers").select("*").execute().data; t=supabase.table("egg_transporters").select("*").execute().data; b=supabase.table("egg_buyers").select("*").execute().data; o=supabase.table("egg_orders").select("*").order("id",desc=True).execute().data; s=supabase.table("egg_stock").select("*").order("id",desc=True).execute().data; h=supabase.table("egg_health").select("*").order("id",desc=True).execute().data; d=supabase.table("egg_demand").select("*").order("id",desc=True).execute().data
    c1,c2,c3,c4=st.columns(4); c1.metric("🐔 Farmers",len(f)); c2.metric("🚚 Transporters",len(t)); c3.metric("🛒 Buyers",len(b)); c4.metric("🔥 Demands",len(d))
    tab1,tab2,tab3,tab4=st.tabs(["➕ Add Member","📦 Stock + Demand","📦 Orders","📄 Full PDF"])
    with tab1: add_member_form()
    with tab2: st.dataframe(s); st.markdown("### Demands"); st.dataframe(d)
    with tab3: st.dataframe(o); st.dataframe(h)
    with tab4: pdf_download("📄 Download FULL PDF", "EggPro_Full_Report", o+s+h+d)
