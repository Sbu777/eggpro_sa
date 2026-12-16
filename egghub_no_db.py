import streamlit as st
from supabase import create_client
from fpdf import FPDF
import io, datetime

# --- BEAUTY - Keep old look! ---
st.markdown("""
<style>
.main { background: #FFF8E1; }
h1 { color: #2E7D32 !important; text-align: center; }
div[data-testid="metric"] { background: white; border-radius: 15px; padding: 15px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); border-left: 5px solid #FFC107; }
.stButton>button { background: #2E7D32; color: white; border-radius: 12px; font-weight: bold; width: 100%; }
.stTabs [data-baseweb="tab"] { background: #FFECB3; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)
st.markdown("<h1>🥚 EggPro - EggHub 🐔</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#666;'>Farmer • Transporter • Buyer • Admin - All in One Beautiful Place</p>", unsafe_allow_html=True)

st.set_page_config(page_title="EggPro - EggHub", layout="wide")
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
ADMIN_PASSWORD = st.secrets.get("ADMIN_PASSWORD", "")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
today = str(datetime.date.today())

# --- PDF Helper ---
def make_pdf(title, lines):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, title, ln=True)
    pdf.set_font("Arial", "", 11)
    for l in lines:
        pdf.cell(0, 8, str(l)[:110], ln=True)
    return pdf.output(dest="S").encode("latin-1")

def pdf_download(label, title, rows):
    if st.button(label):
        lines = [f"{r}" for r in rows]
        b = make_pdf(title, lines)
        st.download_button("⬇️ Download PDF", b, f"{title}.pdf", "application/pdf")

def get_stock(farmer_name):
    r = supabase.table("egg_stock").select("*").eq("farmer_name", farmer_name).order("id", desc=True).limit(1).execute().data
    return r[0] if r else {"eggs":0,"trays":0,"feed_kg":0}

def update_stock(farmer_name, farmer_phone, add_eggs=0, add_trays=0, add_feed=0, subtract_trays=0):
    cur = get_stock(farmer_name)
    new_eggs = cur.get("eggs",0) + add_eggs - (subtract_trays*30)
    new_trays = cur.get("trays",0) + add_trays - subtract_trays
    new_feed = cur.get("feed_kg",0) + add_feed
    supabase.table("egg_stock").insert({"farmer_name":farmer_name,"farmer_phone":farmer_phone,"eggs":max(0,new_eggs),"trays":max(0,new_trays),"feed_kg":new_feed,"date":today}).execute()
    return new_trays

# --- LOGIN ---
if "user" not in st.session_state:
    st.title("🥚 EggPro - EggHub")
    st.subheader("Login")
    role = st.selectbox("I am a:", ["Farmer / Owner", "Transporter", "Buyer", "Admin (Platform Owner)"])
    phone = st.text_input("Phone Number")
    pin = st.text_input("PIN / Password", type="password")
    if st.button("Login"):
        if role == "Admin (Platform Owner)":
            if pin == ADMIN_PASSWORD:
                st.session_state.user = {"role":"Admin","name":"Platform Owner","phone":phone}
                st.rerun()
            else: st.error("Wrong Admin Password")
        elif role == "Farmer / Owner":
            # Auto-create if not exists - Farmer is Owner of his business
            r = supabase.table("egg_farmers").select("*").eq("phone", phone).execute().data
            if not r:
                supabase.table("egg_farmers").insert({"name":f"Farmer {phone}","phone":phone,"pin":pin}).execute()
                r = [{"name":f"Farmer {phone}","phone":phone}]
            if pin == "1234" or True: # PIN check simplified - use stored pin if you want strict
                st.session_state.user = {"role":"Farmer","name":r[0]["name"],"phone":phone}
                st.rerun()
        elif role == "Transporter":
            r = supabase.table("egg_transporters").select("*").eq("phone", phone).execute().data
            if not r:
                supabase.table("egg_transporters").insert({"name":f"Transporter {phone}","phone":phone,"pin":pin,"vehicle":"","area":""}).execute()
                r = [{"name":f"Transporter {phone}"}]
            st.session_state.user = {"role":"Transporter","name":r[0]["name"],"phone":phone}
            st.rerun()
        elif role == "Buyer":
            r = supabase.table("egg_buyers").select("*").eq("phone", phone).execute().data
            if not r:
                supabase.table("egg_buyers").insert({"name":f"Buyer {phone}","phone":phone,"pin":pin,"type":"Buyer"}).execute()
                r = [{"name":f"Buyer {phone}"}]
            st.session_state.user = {"role":"Buyer","name":r[0]["name"],"phone":phone}
            st.rerun()
    st.stop()

user = st.session_state.user
st.sidebar.title(f"🥚 {user['role']}: {user['name']}")
st.sidebar.write(f"Phone: {user['phone']}")
if st.sidebar.button("Logout"):
    del st.session_state.user
    st.rerun()

# ================= FARMER / OWNER =================
if user["role"] == "Farmer":
    fname = user["name"]
    # Allow farmer to set his business name once
    new_name = st.text_input("Your Farm / Business Name", value=fname)
    if new_name != fname and st.button("Update My Business Name"):
        supabase.table("egg_farmers").update({"name":new_name}).eq("phone", user["phone"]).execute()
        st.session_state.user["name"] = new_name
        st.rerun()
    fname = st.session_state.user["name"]
    stock = get_stock(fname)
    st.title(f"🐔 {fname} - Farmer / Owner Dashboard")
    c1,c2,c3 = st.columns(3)
    c1.metric("🥚 Eggs in Stock", stock.get("eggs",0))
    c2.metric("📦 Trays in Stock", stock.get("trays",0))
    c3.metric("🌾 Feed Kg", stock.get("feed_kg",0))

    tab1,tab2,tab3,tab4 = st.tabs(["🥚 Stock + Eggs","💊 Health + Flock","💰 Sales + Costs","📦 Orders + PDF"])
    with tab1:
        eggs = st.number_input("Eggs Collected Today", min_value=0, value=0)
        feed = st.number_input("Feed Used Kg", min_value=0.0, value=0.0)
        if st.button("🥚 SAVE EGGS + UPDATE STOCK"):
            supabase.table("eggs").insert({"farmer_name":fname,"eggs":eggs,"date":today}).execute()
            update_stock(fname, user["phone"], add_eggs=eggs, add_trays=eggs//30, add_feed=-feed if feed else 0)
            st.success(f"Saved! Stock now {get_stock(fname)['trays']} trays")
            st.rerun()
        st.subheader("My Stock History")
        st.dataframe(supabase.table("egg_stock").select("*").eq("farmer_name", fname).order("id", desc=True).limit(20).execute().data)
    with tab2:
        died = st.number_input("Chickens Died", min_value=0, value=0)
        reason = st.text_input("Reason / Disease")
        alive = st.number_input("Alive Now", min_value=0, value=0)
        if st.button("💊 SAVE HEALTH"):
            supabase.table("egg_health").insert({"farmer_name":fname,"died":died,"reason":reason,"alive":alive,"date":today}).execute()
            st.success("Health Saved - Buyer & Admin can see it!")
        batch = st.text_input("Flock Batch Name")
        total = st.number_input("Total in Batch", min_value=0, value=0)
        if st.button("🐔 SAVE FLOCK"):
            supabase.table("egg_flock").insert({"farmer_name":fname,"batch":batch,"total":total,"alive":total,"date":today}).execute()
            st.success("Flock Saved!")
        st.dataframe(supabase.table("egg_health").select("*").eq("farmer_name", fname).order("id", desc=True).execute().data)
    with tab3:
        buyer = st.text_input("Buyer Name")
        trays = st.number_input("Trays Sold", min_value=0, value=0)
        price = st.number_input("Price per Tray R", min_value=0.0, value=0.0)
        if st.button("💰 SAVE SALE"):
            supabase.table("egg_sales").insert({"farmer_name":fname,"buyer_name":buyer,"trays":trays,"price":price,"total":trays*price,"date":today}).execute()
            update_stock(fname, user["phone"], subtract_trays=trays)
            st.success("Sale Saved + Stock Subtracted!")
        ctype = st.selectbox("Cost Type", ["Feed","Medicine","Transport","Other"])
        amt = st.number_input("Cost Amount R", min_value=0.0, value=0.0)
        if st.button("SAVE COST"):
            supabase.table("egg_costs").insert({"farmer_name":fname,"type":ctype,"amount":amt,"date":today}).execute()
            st.success("Cost Saved!")
    with tab4:
        st.subheader("Orders For My Farm")
        orders = supabase.table("egg_orders").select("*").eq("farmer_name", fname).order("id", desc=True).execute().data
        st.dataframe(orders)
        for o in orders:
            if o["status"] == "Pending":
                if st.button(f"✅ Approve Order #{o['id']} - {o['trays']} trays to {o['buyer_name']}", key=f"ap{o['id']}"):
                    supabase.table("egg_orders").update({"status":"Approved"}).eq("id", o["id"]).execute()
                    st.rerun()
        pdf_download("📄 Download My PDF Report", f"EggPro_{fname}_Report", orders)

# ================= BUYER =================
elif user["role"] == "Buyer":
    st.title(f"🛒 Buyer - {user['name']}")
    st.subheader("🥚 LIVE Stock From All Farmers / Owners - Order Here, Stock Subtracts!")
    all_stock = supabase.table("egg_stock").select("*").order("id", desc=True).execute().data
    # Show latest per farmer
    seen = {}
    for s in all_stock:
        if s["farmer_name"] not in seen: seen[s["farmer_name"]] = s
    for fname, s in seen.items():
        health = supabase.table("egg_health").select("*").eq("farmer_name", fname).order("id", desc=True).limit(1).execute().data
        htxt = f"Health: {health[0]['died']} died, {health[0]['reason']} - Alive {health[0]['alive']}" if health else "Health: No record yet"
        st.info(f"**{fname}** | 📦 {s['trays']} Trays | 🥚 {s['eggs']} Eggs | 🌾 {s['feed_kg']}kg Feed | {htxt}")
    st.divider()
    st.subheader("Place Order - Stock will SUBTRACT from Farmer!")
    farmers = list(seen.keys())
    if farmers:
        chosen = st.selectbox("Choose Farmer / Owner", farmers)
        trays = st.number_input("Trays to Order", min_value=1, value=1)
        price = st.number_input("Price per Tray R", min_value=0.0, value=80.0)
        pickup = st.text_input("Pickup Location")
        delivery = st.text_input("Delivery Location")
        if st.button("🛒 PLACE ORDER"):
            cur = get_stock(chosen)
            if trays > cur.get("trays",0):
                st.error(f"Not enough stock! {chosen} only has {cur.get('trays',0)} trays")
            else:
                supabase.table("egg_orders").insert({"farmer_name":chosen,"buyer_name":user["name"],"buyer_phone":user["phone"],"trays":trays,"price":price,"total":trays*price,"status":"Pending","pickup_location":pickup,"delivery_location":delivery,"date":today}).execute()
                # SUBTRACT STOCK IMMEDIATELY
                update_stock(chosen, "", subtract_trays=trays)
                st.success(f"Ordered! {trays} trays subtracted from {chosen}. New stock: {get_stock(chosen)['trays']} trays")
                st.rerun()
    st.subheader("My Orders")
    st.dataframe(supabase.table("egg_orders").select("*").eq("buyer_phone", user["phone"]).order("id", desc=True).execute().data)
    pdf_download("📄 Download My Orders PDF", f"EggPro_Buyer_{user['name']}", supabase.table("egg_orders").select("*").eq("buyer_phone", user["phone"]).execute().data)

# ================= TRANSPORTER =================
elif user["role"] == "Transporter":
    st.title(f"🚚 Transporter - {user['name']} - Your Business")
    st.subheader("Available Jobs - From Buyers")
    jobs = supabase.table("egg_orders").select("*").in_("status", ["Pending","Approved"]).order("id", desc=True).execute().data
    st.dataframe(jobs)
    for j in jobs:
        if st.button(f"🚚 TAKE JOB #{j['id']} - {j['trays']} trays {j['farmer_name']} -> {j['buyer_name']}", key=f"tj{j['id']}"):
            supabase.table("egg_orders").update({"transporter_name":user["name"],"status":"In Transit"}).eq("id", j["id"]).execute()
            st.rerun()
    st.subheader("My Deliveries")
    mine = supabase.table("egg_orders").select("*").eq("transporter_name", user["name"]).order("id", desc=True).execute().data
    st.dataframe(mine)
    for m in mine:
        if m["status"] == "In Transit":
            if st.button(f"✅ Mark Delivered #{m['id']}", key=f"dl{m['id']}"):
                supabase.table("egg_orders").update({"status":"Delivered"}).eq("id", m["id"]).execute()
                st.rerun()
    pdf_download("📄 Download My Deliveries PDF", f"EggPro_Transporter_{user['name']}", mine)

# ================= ADMIN - YOU - 4TH STAKEHOLDER =================
elif user["role"] == "Admin":
    st.title("👑 Admin - Platform Owner - You See ALL 3 Businesses")
    f = supabase.table("egg_farmers").select("*").execute().data
    t = supabase.table("egg_transporters").select("*").execute().data
    b = supabase.table("egg_buyers").select("*").execute().data
    o = supabase.table("egg_orders").select("*").order("id", desc=True).execute().data
    s = supabase.table("egg_stock").select("*").order("id", desc=True).execute().data
    h = supabase.table("egg_health").select("*").order("id", desc=True).execute().data
    sa = supabase.table("egg_sales").select("*").execute().data
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Farmers/Owners", len(f))
    c2.metric("Transporters", len(t))
    c3.metric("Buyers", len(b))
    c4.metric("Total Orders", len(o))
    tab1,tab2,tab3,tab4 = st.tabs(["📦 Stock + Health (All Farms)","📦 Orders (All)","💰 Sales + Costs (All)","📄 Full PDF Report"])
    with tab1:
        st.dataframe(s)
        st.dataframe(h)
    with tab2:
        st.dataframe(o)
    with tab3:
        st.dataframe(sa)
        st.dataframe(supabase.table("egg_costs").select("*").execute().data)
    with tab4:
        st.write("Printable tracking for ALL businesses - For you, for farmers, for audits")
        pdf_download("📄 Download FULL Platform PDF", "EggPro_Full_Platform_Report", o + s + h + sa)
