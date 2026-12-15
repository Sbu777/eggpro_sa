import streamlit as st
import pandas as pd
from datetime import date, datetime
import streamlit.components.v1 as components

# ===== NO REQUIREMENTS - NO SUPABASE - NO SECRETS - JUST RUN =====
# Data lives in session_state - No setup needed!

st.set_page_config(page_title="EggHub SA", page_icon="🥚", layout="wide")

def now_str():
    return datetime.now().strftime("%A, %d %b %Y | %H:%M:%S")
def vat_breakdown(total):
    ex=total/1.15; return ex, total-ex
def grade_from_weight(g):
    if g < 51: return "Small"
    if g < 60: return "Medium"
    if g < 69: return "Large"
    if g < 77: return "Extra Large"
    return "Jumbo"

# ===== DEMO DATA - So it looks alive on first open =====
if "farmers" not in st.session_state:
    st.session_state.farmers = [
        {"name":"Thandi Farm","owner":"Thandi","phone":"0711111111","area":"White River","hens":500,"breed":"Brown - Lohmann","pin":"1234","rating":5,"warnings":0,"active":True},
        {"name":"Sbusiso Farm","owner":"Sbusiso","phone":"0665509853","area":"Mbombela","hens":800,"breed":"Brown - Lohmann","pin":"1234","rating":5,"warnings":0,"active":True},
        {"name":"Maria Farm","owner":"Maria","phone":"0722222222","area":"Barberton","hens":300,"breed":"White - Leghorn","pin":"1234","rating":4,"warnings":1,"active":True},
    ]
if "buyers" not in st.session_state:
    st.session_state.buyers = [
        {"name":"Spar White River","owner":"Manager","phone":"0733333333","type":"Spar / Shoprite / Retail","area":"White River","pin":"1234","active":True},
        {"name":"Mama Bakery","owner":"Mama","phone":"0744444444","type":"Bakery","area":"Mbombela","pin":"1234","active":True},
    ]
if "listings" not in st.session_state:
    st.session_state.listings = [
        {"farm":"Thandi Farm","area":"White River","trays":15,"grade":"Large","farmer_price":50.0,"buyer_price":55.0,"date":str(date.today()),"status":"Available"},
        {"farm":"Sbusiso Farm","area":"Mbombela","trays":20,"grade":"Large","farmer_price":50.0,"buyer_price":55.0,"date":str(date.today()),"status":"Available"},
        {"farm":"Maria Farm","area":"Barberton","trays":10,"grade":"Medium","farmer_price":48.0,"buyer_price":53.0,"date":str(date.today()),"status":"Available"},
    ]
if "orders" not in st.session_state:
    st.session_state.orders = [
        {"id":1,"buyer":"Spar White River","farm":"Thandi Farm","trays":15,"price":55.0,"total":825.0,"order_date":str(date.today()),"delivery_date":str(date.today()),"status":"Delivered"},
    ]
if "quality" not in st.session_state:
    st.session_state.quality = [
        {"farm":"Thandi Farm","trays":15,"sample":10,"cracks":0,"dirty":0,"weight":62.0,"grade":"Large","candle":"Clear - Good","result":"PASS","date":str(date.today())},
    ]
if "farmer" not in st.session_state: st.session_state.farmer=None
if "buyer" not in st.session_state: st.session_state.buyer=None
if "is_admin" not in st.session_state: st.session_state.is_admin=False
if "next_order_id" not in st.session_state: st.session_state.next_order_id=2

# ===== STYLE - BRIGHT WHITE/GOLD ON BLACK - NO DARK TEXT BUG =====
st.markdown("""
<style>
.stApp { background-color: #121212 !important; }
.main .block-container { padding-top: 8px; max-width: 1100px; }
.stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown div, div[data-testid="stMarkdownContainer"] p { color: #FFFFFF !important; }
h1, h2, h3, h4 { color: #FFC107 !important; }
.stButton > button { background-color: #FF6D00 !important; color: #FFFFFF !important; font-size: 18px !important; font-weight: 800 !important; padding: 14px 18px !important; border-radius: 14px !important; border: none !important; width: 100%; }
div[data-testid="stButton"] > button[kind="primary"] { background-color: #00C853 !important; }
.stTextInput input, .stNumberInput input { background-color: #FFFFFF !important; color: #000000 !important; font-size: 18px !important; border-radius: 12px !important; min-height: 52px !important; -webkit-text-fill-color: #000000 !important; }
.stTextInput label, .stNumberInput label, .stSelectbox label, .stDateInput label { color: #FFD54F !important; font-weight: 800 !important; font-size: 16px !important; }
div[data-baseweb="select"] { background-color: #FFFFFF !important; } div[data-baseweb="select"] * { color: #000000 !important; }
div[data-baseweb="popover"], div[data-baseweb="menu"], div[data-baseweb="option"] { background-color: #FFFFFF !important; color: #000000 !important; }
.stTabs [data-baseweb="tab"] { font-size: 16px !important; font-weight: 800 !important; color: #FFD54F !important; }
.stTabs [aria-selected="true"] { background-color: #FF6D00 !important; color: #FFFFFF !important; border-radius: 12px 12px 0 0 !important; }
section[data-testid="stSidebar"] { background-color: #000000 !important; }
section[data-testid="stSidebar"] label { color: #FFD54F !important; }
pre { background-color: #FFFFFF !important; } pre code, pre span { color: #000000 !important; }
div[data-testid="stAlert"] p, div[data-testid="stAlert"] span { color: #000000 !important; }
</style>
""", unsafe_allow_html=True)

def W(text, size=16, color="#FFFFFF", bold=False):
    b="font-weight:900;" if bold else "font-weight:600;"
    st.markdown(f"<p style='color:{color} !important;font-size:{size}px;{b}margin:6px 0'>{text}</p>", unsafe_allow_html=True)
def TITLE(text):
    st.markdown(f"<h2 style='color:#FFC107 !important;font-size:22px;font-weight:900;margin:10px 0'>{text}</h2>", unsafe_allow_html=True)
def SUBTITLE(text):
    st.markdown(f"<h3 style='color:#FFD54F !important;font-size:18px;font-weight:800;margin:8px 0'>{text}</h3>", unsafe_allow_html=True)
def KPI(label, value, color="#FFC107", sub=""):
    st.markdown(f"""<div style="background-color:#000000;border:2px solid {color};border-radius:18px;padding:16px 12px;text-align:center"><div style="color:#FFD54F;font-size:13px;font-weight:800">{label}</div><div style="color:#FFFFFF;font-size:34px;font-weight:900;margin:6px 0">{value}</div><div style="color:#BBBBBB;font-size:12px">{sub}</div></div>""", unsafe_allow_html=True)
def BIG(label, value, bg="#00C853"):
    st.markdown(f"""<div style="background-color:{bg};border-radius:16px;padding:16px;text-align:center"><div style="color:#FFFFFF;font-size:14px;font-weight:800">{label}</div><div style="color:#FFFFFF;font-size:34px;font-weight:900">{value}</div></div>""", unsafe_allow_html=True)
def CARD(text):
    st.markdown(f"<div style='background-color:#1E1E1E;border:1px solid #444;border-radius:12px;padding:12px;margin:6px 0;color:#FFFFFF'><span style='color:#FFFFFF'>{text}</span></div>", unsafe_allow_html=True)
def YELLOW_ALERT(text):
    st.markdown(f"<div style='background-color:#FFD600 !important;border-radius:12px;padding:14px;color:#000000 !important;font-size:16px;font-weight:900'><span style='color:#000000 !important'>{text}</span></div>", unsafe_allow_html=True)
def BLUE_ALERT(text):
    st.markdown(f"<div style='background-color:#90CAF9 !important;border-radius:12px;padding:14px;color:#000000 !important;font-size:16px;font-weight:700'><span style='color:#000000 !important'>{text}</span></div>", unsafe_allow_html=True)
def GREEN_ALERT(text):
    st.markdown(f"<div style='background-color:#A5D6A7 !important;border-radius:12px;padding:14px;color:#000000 !important;font-size:16px;font-weight:800'><span style='color:#000000 !important'>{text}</span></div>", unsafe_allow_html=True)
def RED_ALERT(text):
    st.markdown(f"<div style='background-color:#FF8A80 !important;border-radius:12px;padding:14px;color:#000000 !important;font-size:16px;font-weight:900'><span style='color:#000000 !important'>{text}</span></div>", unsafe_allow_html=True)

def print_generic(title, html_content, key, btn_text):
    btn=f"""<div style="text-align:center"><button onclick="printX_{key}()" style="background:#FF6D00;color:#FFFFFF;font-size:19px;font-weight:900;padding:16px 24px;border:none;border-radius:14px;cursor:pointer;width:100%">{btn_text}</button><p style="color:#FFFFFF;font-size:13px">{now_str()}</p><div id="px-{key}" style="display:none">{html_content}</div></div><script>function printX_{key}(){{var c=document.getElementById('px-{key}').innerHTML;var w=window.open('','_blank','width=800,height=800');w.document.write('<html><head><title>{title}</title><style>body{{font-family:Arial;color:#000;background:#fff;padding:20px}}</style></head><body>'+c+'<br><button onclick="window.print()">PRINT / SAVE PDF</button></body></html>');w.document.close();setTimeout(function(){{w.print();}},500);}}</script>"""
    components.html(btn,height=115)

st.markdown(f"""<div style="background-color:#000000;border:2px solid #FFC107;border-radius:16px;padding:12px;text-align:center;margin-bottom:10px"><div style="font-size:30px;font-weight:900;color:#FFC107">🥚 EGGHUB <span style="color:#FFFFFF">SA</span></div><div style="color:#FFFFFF;font-size:14px;font-weight:700">📅 {now_str()} &nbsp;|&nbsp; SMALL FARMERS TOGETHER = BIG SUPPLIER &nbsp;•&nbsp; NO DATABASE NEEDED</div><div style="margin-top:8px"><span style="background:#00C853;color:#fff;padding:6px 12px;border-radius:20px;font-size:13px;font-weight:800">✅ FARMER: LIST EGGS</span> <span style="background:#fff;color:#111;padding:6px 12px;border-radius:20px;font-size:13px;font-weight:800">🛒 BUYER: ORDER TRAYS</span> <span style="background:#FFD600;color:#111;padding:6px 12px;border-radius:20px;font-size:13px;font-weight:800">✅ QUALITY: CHECKED</span></div></div>""", unsafe_allow_html=True)
W("Demo Logins - Try Now: Farmer Phone 0711111111 PIN 1234 | Buyer Phone 0733333333 PIN 1234 | Admin Password: admin123",13,"#BBBBBB")

if st.session_state.farmer: menu=st.sidebar.selectbox("Menu",["Farmer Dashboard","Logout"])
elif st.session_state.buyer: menu=st.sidebar.selectbox("Menu",["Buyer Dashboard","Logout"])
else: menu=st.sidebar.selectbox("Menu",["Register Farmer","Register Buyer","Farmer Login","Buyer Login","Admin Login"])
if menu=="Logout":
    st.session_state.farmer=None; st.session_state.buyer=None; st.session_state.is_admin=False; st.rerun()

if menu=="Register Farmer":
    TITLE("🐔 Register as Egg Farmer - FREE DEMO, No Token Needed")
    BLUE_ALERT("No payment, no token, no Supabase - Just register and start! Later you can add R199 payment.")
    fname=st.text_input("Farm Name"); owner=st.text_input("Owner Name"); phone=st.text_input("Phone"); area=st.selectbox("Area",["White River","Mbombela","Barberton","Nelspruit","Malelane","Hazyview","Sabie","Graskop","Other Mpumalanga","Gauteng","Limpopo"])
    hens=st.number_input("How many hens?",min_value=10,value=500); breed=st.selectbox("Breed",["Brown - Lohmann","White - Leghorn","Mixed","Other"]); pin=st.text_input("Create 4-digit PIN",type="password",max_chars=4)
    if st.button("Register Farmer",type="primary"):
        if not fname or not phone or not pin: st.error("Fill Farm Name + Phone + PIN!")
        else:
            st.session_state.farmers.append({"name":fname,"owner":owner,"phone":phone,"area":area,"hens":hens,"breed":breed,"pin":pin,"rating":5,"warnings":0,"active":True})
            st.success(f"Welcome {fname}! Login with Phone {phone} + PIN {pin}")
if menu=="Register Buyer":
    TITLE("🛒 Register as Buyer - FREE")
    BLUE_ALERT("Spar, Spaza, Bakery, School - FREE to join. Pay only when you order.")
    bname=st.text_input("Business Name"); bowner=st.text_input("Contact Person"); bphone=st.text_input("Phone"); btype=st.selectbox("Buyer Type",["Spar / Shoprite / Retail","Spaza / Tuckshop","Bakery","School / Creche","Restaurant / Takeaway","Other"]); barea=st.text_input("Delivery Area"); bpin=st.text_input("Create 4-digit PIN",type="password",max_chars=4)
    if st.button("Register Buyer - FREE",type="primary"):
        if not bname or not bphone or not bpin: st.error("Fill ALL fields!")
        else:
            st.session_state.buyers.append({"name":bname,"owner":bowner,"phone":bphone,"type":btype,"area":barea,"pin":bpin,"active":True})
            st.success(f"Welcome {bname}! Login with Phone + PIN.")
if menu=="Farmer Login":
    TITLE("🐔 Farmer Login")
    BLUE_ALERT(f"Farmer Login | {now_str()} | Try Demo: 0711111111 / 1234")
    phone=st.text_input("Phone"); pin=st.text_input("PIN",type="password")
    if st.button("Login",type="primary"):
        found=None
        for f in st.session_state.farmers:
            if f["phone"]==phone and f["pin"]==pin: found=f; break
        if not found: st.error("Wrong phone / PIN - Try Demo: 0711111111 / 1234")
        else: st.session_state.farmer=found; st.rerun()
if menu=="Buyer Login":
    TITLE("🛒 Buyer Login")
    BLUE_ALERT(f"Buyer Login | {now_str()} | Try Demo: 0733333333 / 1234")
    phone=st.text_input("Phone"); pin=st.text_input("PIN",type="password")
    if st.button("Login",type="primary"):
        found=None
        for b in st.session_state.buyers:
            if b["phone"]==phone and b["pin"]==pin: found=b; break
        if not found: st.error("Wrong phone / PIN - Try Demo: 0733333333 / 1234")
        else: st.session_state.buyer=found; st.rerun()
if menu=="Admin Login":
    TITLE("👑 Admin - EggHub Boss")
    W("Admin Password for Demo: admin123",14,"#FFD54F")
    pw=st.text_input("Admin Password",type="password")
    if st.button("Admin Login",type="primary"):
        if pw=="admin123": st.session_state.is_admin=True; st.rerun()
        else: st.error("Wrong password - Demo: admin123")
    if st.session_state.is_admin:
        TITLE("💰 EGGHUB MONEY BOARD - ALL")
        listings=st.session_state.listings; orders=st.session_state.orders; farmers=st.session_state.farmers; buyers=st.session_state.buyers; quals=st.session_state.quality
        total_trays=sum(int(x["trays"]) for x in listings); total_sales=sum(float(x["total"]) for x in orders); commission=total_sales*5/55
        today_orders=[x for x in orders if x["order_date"]==str(date.today())]; today_sales=sum(float(x["total"]) for x in today_orders)
        c1,c2,c3,c4=st.columns(4)
        with c1: KPI("🥚 TRAYS LISTED",str(total_trays),"#FFC107","All farmers")
        with c2: KPI("💰 TOTAL SALES",f"R{total_sales:.2f}","#00C853","All time")
        with c3: KPI("📅 TODAY SALES",f"R{today_sales:.2f}","#FF6D00","Today")
        with c4: KPI("🏆 YOUR COMMISSION",f"R{commission:.2f}","#00BCD4","R5/tray")
        TITLE("🗺️ LIVE STOCK BOARD - Eggs Available NOW")
        for l in listings:
            if int(l["trays"])>0: CARD(f"<b>{l['farm']}</b> | Area: {l['area']} | Grade: {l['grade']} | Trays: <b>{l['trays']}</b> | Buyer Price: R{l['buyer_price']}/tray | Date: {l['date']} | Status: {l['status']}")
        TITLE("✅ QUALITY CHECKS")
        for q in quals: CARD(f"Farm: {q['farm']} | Trays: {q['trays']} | Candle: {q['candle']} | Cracks: {q['cracks']}/10 | Weight: {q['weight']}g | Grade: {q['grade']} | Result: <b>{q['result']}</b> | Date: {q['date']}")
        TITLE("📦 ALL ORDERS")
        for o in orders:
            CARD(f"Order #{o['id']} | Buyer: {o['buyer']} | Farm: {o['farm']} | Trays: {o['trays']} | Total: R{o['total']} | Date: {o['order_date']} | Status: {o['status']}")
            if st.button(f"Mark Delivered - Order {o['id']}",key=f"del_{o['id']}"):
                o["status"]="Delivered"; st.rerun()
        TITLE("🏪 All Farmers")
        for f in farmers: CARD(f"{f['name']} | {f['owner']} | {f['phone']} | {f['area']} | Hens: {f['hens']} | Rating: {f['rating']}⭐ | Warnings: {f['warnings']}")
        TITLE("🖨️ PRINT CENTRE - Admin")
        rows=""
        for o in today_orders: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{o['buyer']}</td><td style='border:1px solid #000;padding:6px;color:#000'>{o['trays']}</td><td style='border:1px solid #000;padding:6px;color:#000'>R{float(o['total']):.2f}</td></tr>"
        hc=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">🥚 EggHub SA - DAILY REPORT</h2><p style="text-align:center;color:#000"><b>Date & Time:</b> {now_str()}</p><p style="color:#000">Total Trays: {total_trays} | Sales Today: R{today_sales:.2f} | Commission: R{commission:.2f}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Buyer</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Trays</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Total</th></tr>{rows}</table><p style="text-align:center;color:#000">© 2026 EggHub SA by Sbusiso Malambe</p></div>"""
        print_generic("Daily Report",hc,"admin_day","🖨️ PRINT TODAY'S EGGHUB REPORT - PDF")

if menu=="Farmer Dashboard" and st.session_state.farmer:
    f=st.session_state.farmer
    TITLE(f"Welcome {f['name']} - Egg Farmer 🐔")
    W(f"📅 {now_str()} | Farm: {f['name']} | Owner: {f['owner']} | Area: {f['area']} | Hens: {f['hens']} | Rating: {f['rating']}⭐",14,"#FFFFFF")
    my_listings=[x for x in st.session_state.listings if x["farm"]==f["name"]]; my_orders=[x for x in st.session_state.orders if x["farm"]==f["name"]]
    total_trays=sum(int(x["trays"]) for x in my_listings); today_trays=sum(int(x["trays"]) for x in my_listings if x["date"]==str(date.today())); my_sales=sum(float(x["total"]) for x in my_orders)
    a,b,c,d=st.columns(4)
    with a: KPI("🥚 TRAYS TODAY",str(today_trays),"#FFC107","Listed today")
    with b: KPI("📦 TRAYS TOTAL",str(total_trays),"#FF6D00","All listed")
    with c: KPI("💰 MY SALES",f"R{my_sales:.2f}","#00C853","All time")
    with d: KPI("🐔 HENS",str(f["hens"]),"#00BCD4","Layers")
    TITLE("📊 GRAPHS - See Your Eggs")
    if my_listings:
        df=pd.DataFrame(my_listings); SUBTITLE("Trays Listed per Day"); st.bar_chart(df.groupby("date")["trays"].sum()); SUBTITLE("Trays by Grade"); st.bar_chart(df.groupby("grade")["trays"].sum())
    else: W("No listings yet - List your eggs below!",14,"#FFFFFF")
    tab1,tab2,tab3,tab4=st.tabs(["🥚 LIST EGGS","✅ QUALITY CHECK","📦 MY ORDERS","💰 PAYMENTS"])
    with tab1:
        TITLE("🥚 LIST EGGS - I Have Eggs Today")
        BLUE_ALERT("List eggs in the morning. Buyer will see them. EggHub will split big orders to you.")
        trays=st.number_input("How many trays today? (1 tray = 30 eggs)",min_value=1,value=15); grade=st.selectbox("Grade / Size",["Large","Medium","Extra Large","Small","Mixed"]); price=st.number_input("Your Price per Tray (You get this) - R",min_value=30.0,value=50.0,step=1.0); buyer_price=price+5
        W(f"Buyer will pay: R{buyer_price:.2f}/tray (You get R{price:.2f} + EggHub keeps R5)",14,"#FFD54F")
        coll_date=st.date_input("Collection Date",value=date.today())
        if st.button("✅ LIST MY EGGS - READY",type="primary"):
            st.session_state.listings.append({"farm":f["name"],"area":f["area"],"trays":trays,"grade":grade,"farmer_price":price,"buyer_price":buyer_price,"date":str(coll_date),"status":"Available"}); st.success(f"Listed! {trays} trays, {grade}, R{price}/tray. Buyers can see you now!"); st.rerun()
        TITLE("My Listings")
        for l in my_listings: CARD(f"{l['date']} | {l['trays']} trays | Grade: {l['grade']} | Price: R{l['farmer_price']} | Status: {l['status']}")
    with tab2:
        TITLE("✅ QUALITY CHECK - Do This Before Delivery")
        YELLOW_ALERT("Check 10 eggs per tray: Candle + Weigh + Look + Smell. If 9/10 pass, you PASS.")
        W("How to Candle: Dark room, torch through egg. Good = Clear, small air cell. Bad = Dark spots, big air cell, cracks glow.",14,"#FFFFFF")
        qc_trays=st.number_input("Trays to Check",min_value=1,value=15); sample=st.number_input("How many eggs did you check? (Sample)",min_value=1,value=10); cracks=st.number_input("How many cracked?",min_value=0,value=0); dirty=st.number_input("How many dirty / bloody?",min_value=0,value=0); avg_w=st.number_input("Average Weight (g) - Weigh 10 eggs, divide by 10",min_value=30.0,value=62.0); candle=st.selectbox("Candling Result",["Clear - Good","Some dark spots","Many dark spots - Rotten"]); grade2=grade_from_weight(avg_w)
        W(f"Auto Grade from Weight {avg_w}g = **{grade2}**",16,"#FFD54F",True)
        passed = (sample - cracks - dirty) >= 9 and candle=="Clear - Good"
        if st.button("✅ SUBMIT QUALITY CHECK",type="primary"):
            result="PASS" if passed else "FAIL"
            st.session_state.quality.append({"farm":f["name"],"trays":qc_trays,"sample":sample,"cracks":cracks,"dirty":dirty,"weight":avg_w,"grade":grade2,"candle":candle,"result":result,"date":str(date.today())})
            if result=="PASS": GREEN_ALERT(f"✅ PASS! Your eggs are GOOD. Grade: {grade2}. You can deliver!")
            else: RED_ALERT(f"❌ FAIL! Too many bad eggs. Cracks: {cracks}, Dirty: {dirty}, Candle: {candle}. Don't deliver!")
            st.rerun()
        TITLE("My Quality History")
        quals=[x for x in st.session_state.quality if x["farm"]==f["name"]]
        for q in quals: CARD(f"{q['date']} | Trays: {q['trays']} | Cracks: {q['cracks']}/10 | Weight: {q['weight']}g | Grade: {q['grade']} | Candle: {q['candle']} | Result: **{q['result']}**")
    with tab3:
        TITLE("📦 MY ORDERS - Who Ordered My Eggs?")
        for o in my_orders: CARD(f"Order #{o['id']} | Buyer: {o['buyer']} | Trays: {o['trays']} | Total for you: R{float(o['total'])*50/55:.2f} (EggHub keeps R5/tray) | Date: {o['order_date']} | Status: {o['status']}")
        W("Tip: Deliver on time, good quality = 5 stars = More orders next week!",14,"#FFD54F")
    with tab4:
        TITLE("💰 MY PAYMENTS")
        W(f"Total Sales (Gross): R{my_sales:.2f} | Your Share (R50/R55): R{my_sales*50/55:.2f} | EggHub Commission: R{my_sales*5/55:.2f}",15,"#FFFFFF")
        W("Payments are made by EggHub every Wednesday.",14,"#FFFFFF")
    st.divider(); TITLE("🖨️ PRINT CENTRE - Farmer")
    rows=""
    for l in my_listings: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{l['date']}</td><td style='border:1px solid #000;padding:6px;color:#000'>{l['trays']}</td><td style='border:1px solid #000;padding:6px;color:#000'>{l['grade']}</td><td style='border:1px solid #000;padding:6px;color:#000'>R{l['farmer_price']}</td></tr>"
    hc=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">🥚 {f['name']} - FARMER REPORT</h2><p style="text-align:center;color:#000"><b>Date & Time:</b> {now_str()}<br>Owner: {f['owner']} | Area: {f['area']} | Hens: {f['hens']}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Trays</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Grade</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Price</th></tr>{rows}</table><p style="color:#000"><b>Total Sales:</b> R{my_sales:.2f}</p><p style="text-align:center;color:#000">© 2026 EggHub SA by Sbusiso Malambe</p></div>"""
    print_generic("Farmer Report",hc,"farmer_rep","🖨️ PRINT MY FARMER REPORT - PDF")

if menu=="Buyer Dashboard" and st.session_state.buyer:
    b=st.session_state.buyer
    TITLE(f"Welcome {b['name']} - Buyer 🛒")
    W(f"📅 {now_str()} | Business: {b['name']} | Type: {b['type']} | Area: {b['area']}",14,"#FFFFFF")
    listings=st.session_state.listings; my_orders=[x for x in st.session_state.orders if x["buyer"]==b["name"]]
    avail=[x for x in listings if x["status"]=="Available" and int(x["trays"])>0]; total_avail=sum(int(x["trays"]) for x in avail); my_total=sum(float(x["total"]) for x in my_orders)
    a,b2,c=st.columns(3)
    with a: KPI("🥚 TRAYS AVAILABLE",str(total_avail),"#FFC107","In Mpumalanga + SA")
    with b2: KPI("📦 MY ORDERS",str(len(my_orders)),"#FF6D00","All time")
    with c: KPI("💰 MY SPEND",f"R{my_total:.2f}","#00C853","All time")
    TITLE("📊 GRAPHS - Egg Availability")
    if avail:
        df=pd.DataFrame(avail); SUBTITLE("Trays Available by Area"); st.bar_chart(df.groupby("area")["trays"].sum()); SUBTITLE("Trays by Grade"); st.bar_chart(df.groupby("grade")["trays"].sum())
    tab1,tab2,tab3=st.tabs(["🛒 ORDER EGGS","📦 MY ORDERS","🧾 INVOICE + VAT"])
    with tab1:
        TITLE("🛒 ORDER EGGS - One Order, One Invoice, One Delivery")
        BLUE_ALERT("Pick eggs from list. EggHub will collect, check quality, deliver in ONE delivery.")
        for l in avail: CARD(f"<b>{l['farm']}</b> | Area: {l['area']} | Grade: {l['grade']} | Trays: {l['trays']} | Buyer Price: R{l['buyer_price']}/tray | Date: {l['date']}")
        if avail:
            sel=st.selectbox("Pick Farm to Order From",[f"{x['farm']} - {x['grade']} - {x['trays']} trays - R{x['buyer_price']}/tray" for x in avail],key="buy_sel"); qty=st.number_input("How many trays to order?",min_value=1,value=20); del_date=st.date_input("Delivery Date",value=date.today())
            chosen=avail[0]
            for x in avail:
                if x["farm"] in sel: chosen=x; break
            unit=float(chosen["buyer_price"]); total=qty*unit; ex,vat=vat_breakdown(total)
            BIG("TOTAL TO PAY (incl VAT)",f"R{total:.2f}","#FF6D00"); W(f"Subtotal ex VAT: R{ex:.2f} | VAT 15%: R{vat:.2f} | Unit: R{unit:.2f}/tray | Delivery: {del_date} | {now_str()}",14,"#FFFFFF")
            if st.button("✅ ORDER NOW - EggHub Will Deliver",type="primary"):
                nid=st.session_state.next_order_id; st.session_state.next_order_id+=1
                st.session_state.orders.append({"id":nid,"buyer":b["name"],"farm":chosen["farm"],"trays":qty,"price":unit,"total":total,"order_date":str(date.today()),"delivery_date":str(del_date),"status":"Pending - EggHub to Collect"})
                st.success(f"Ordered! {qty} trays from {chosen['farm']} for R{total:.2f}. EggHub will collect, check quality, deliver on {del_date}."); st.rerun()
    with tab2:
        TITLE("📦 MY ORDERS")
        for o in my_orders: CARD(f"Order #{o['id']} | Farm: {o['farm']} | Trays: {o['trays']} | Total: R{o['total']} | Order: {o['order_date']} | Delivery: {o['delivery_date']} | Status: {o['status']}")
    with tab3:
        TITLE("🧾 INVOICE + VAT")
        BLUE_ALERT("You get ONE Tax Invoice from EggHub, not 35 invoices from farmers.")
        if my_orders:
            sel_o=st.selectbox("Pick Order for Invoice",[f"Order #{x['id']} - {x['trays']} trays - R{x['total']} - {x['order_date']}" for x in my_orders],key="inv_sel_buyer")
            chosen_o=my_orders[0]
            for x in my_orders:
                if str(x["id"]) in sel_o: chosen_o=x; break
            tot=float(chosen_o["total"]); ex,vat=vat_breakdown(tot)
            BIG("SUBTOTAL (ex VAT)",f"R{ex:.2f}","#FF8F00"); BIG("VAT 15%",f"R{vat:.2f}","#00BCD4"); BIG("TOTAL (incl VAT)",f"R{tot:.2f}","#00C853")
            W(f"Invoice No: INV-EGG-{chosen_o['id']} | Date: {chosen_o['order_date']} | Time: {now_str()} | Buyer: {b['name']} | Farm: {chosen_o['farm']}",14,"#FFFFFF")
            rows=f"<tr><td style='border:1px solid #000;padding:8px;color:#000'>Eggs - {chosen_o['farm']}</td><td style='border:1px solid #000;padding:8px;color:#000'>{chosen_o['trays']}</td><td style='border:1px solid #000;padding:8px;color:#000'>R{float(chosen_o['price']):.2f}</td><td style='border:1px solid #000;padding:8px;color:#000'>R{tot:.2f}</td></tr>"
            inv_html=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:20px"><h2 style="text-align:center;color:#000">🧾 TAX INVOICE - EggHub SA</h2><p style="color:#000"><b>EggHub SA</b> | Owner: Sbusiso Malambe | WhatsApp: 0761156354<br><b>Date & Time:</b> {now_str()}</p><hr><p style="color:#000"><b>Invoice No:</b> INV-EGG-{chosen_o['id']} | <b>Date:</b> {chosen_o['order_date']}<br><b>Buyer:</b> {b['name']} | <b>Area:</b> {b['area']}<br><b>Farm:</b> {chosen_o['farm']}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:8px;background:#eee;color:#000">Item</th><th style="border:1px solid #000;padding:8px;background:#eee;color:#000">Trays</th><th style="border:1px solid #000;padding:8px;background:#eee;color:#000">Price</th><th style="border:1px solid #000;padding:8px;background:#eee;color:#000">Total</th></tr>{rows}</table><p style="text-align:right;color:#000"><b>Subtotal ex VAT: R{ex:.2f}</b><br><b>VAT 15%: R{vat:.2f}</b><br><b style="font-size:20px">TOTAL incl VAT: R{tot:.2f}</b></p><p style="text-align:center;color:#000">Thank you! - EggHub SA</p></div>"""
            print_generic("Invoice",inv_html,"buyer_inv","🖨️ PRINT INVOICE - PDF")
    st.divider(); TITLE("🖨️ PRINT CENTRE - Buyer")
    rows=""
    for o in my_orders: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{o['order_date']}</td><td style='border:1px solid #000;padding:6px;color:#000'>{o['farm']}</td><td style='border:1px solid #000;padding:6px;color:#000'>{o['trays']}</td><td style='border:1px solid #000;padding:6px;color:#000'>R{float(o['total']):.2f}</td></tr>"
    hc=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">🛒 {b['name']} - BUYER REPORT</h2><p style="text-align:center;color:#000"><b>Date & Time:</b> {now_str()}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Farm</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Trays</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Total</th></tr>{rows}</table><p style="color:#000"><b>Total Spend:</b> R{my_total:.2f}</p></div>"""
    print_generic("Buyer Report",hc,"buyer_rep","🖨️ PRINT MY BUYER REPORT - PDF")

st.caption("© 2026 EggHub SA by Sbusiso Malambe. | No Database - No Requirements - Just Run!")
