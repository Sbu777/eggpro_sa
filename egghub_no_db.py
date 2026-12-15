import streamlit as st
import requests
import hashlib
import pandas as pd
from datetime import date, datetime
import streamlit.components.v1 as components

URL = st.secrets["SUPABASE_URL"]
KEY = st.secrets["SUPABASE_KEY"]
ADMIN_PW = st.secrets["ADMIN_PASSWORD"]
H = {"apikey": KEY, "Authorization": f"Bearer {KEY}", "Content-Type": "application/json", "Prefer": "return=representation"}
COPYRIGHT = "© 2026 EggHub SA + ChickenPro by Sbusiso Malambe."

def hash_pin(p): return hashlib.sha256(str(p or "").strip().encode()).hexdigest()
def check_pin(inp, stored): return str(stored or "").strip()==hash_pin(str(inp or "").strip()) or str(stored or "").strip()==str(inp or "").strip()
def get(t,q="select=*"):
    try:
        r=requests.get(f"{URL}/rest/v1/{t}?{q}",headers=H,timeout=15); j=r.json(); return j if isinstance(j,list) else []
    except: return []
def post(t,d):
    try:
        r=requests.post(f"{URL}/rest/v1/{t}",headers=H,json=d,timeout=15); return r.status_code in [200,201]
    except: return False
def patch(t,q,d):
    try:
        r=requests.patch(f"{URL}/rest/v1/{t}?{q}",headers=H,json=d,timeout=15); return r.status_code in [200,204]
    except: return False
def dele(t,q):
    try:
        r=requests.delete(f"{URL}/rest/v1/{t}?{q}",headers=H,timeout=15); return r.status_code in [200,204]
    except: return False
def vat_breakdown(total):
    ex=total/1.15; return ex, total-ex
def now_str(): return datetime.now().strftime("%A, %d %b %Y | %H:%M:%S")
def now_time(): return datetime.now().strftime("%H:%M:%S")
def grade_from_weight(g):
    if g<51: return "Small"
    if g<60: return "Medium"
    if g<69: return "Large"
    if g<77: return "Extra Large"
    return "Jumbo"
def print_pdf(title, html_content, key, btn_text):
    btn=f"""<div style="text-align:center"><button onclick="printX_{key}()" style="background:#FF6D00;color:#FFFFFF;font-size:18px;font-weight:900;padding:14px 22px;border:none;border-radius:14px;cursor:pointer;width:100%">{btn_text}</button><p style="color:#FFFFFF;font-size:12px">Printed: {now_str()}</p><div id="px-{key}" style="display:none">{html_content}</div></div><script>function printX_{key}(){{var c=document.getElementById('px-{key}').innerHTML;var w=window.open('','_blank','width=800,height=800');w.document.write('<html><head><title>{title}</title><style>body{{font-family:Arial;color:#000;background:#fff;padding:20px}}</style></head><body>'+c+'<br><button onclick="window.print()">PRINT / SAVE PDF</button></body></html>');w.document.close();setTimeout(function(){{w.print();}},500);}}</script>"""
    components.html(btn,height=110)

st.set_page_config(page_title="EggHub SA + ChickenPro LIVE", page_icon="🥚", layout="wide")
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
.stTabs [data-baseweb="tab"] { font-size: 14px !important; font-weight: 800 !important; color: #FFD54F !important; }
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
def TITLE(text): st.markdown(f"<h2 style='color:#FFC107 !important;font-size:22px;font-weight:900;margin:10px 0'>{text}</h2>", unsafe_allow_html=True)
def SUBTITLE(text): st.markdown(f"<h3 style='color:#FFD54F !important;font-size:18px;font-weight:800;margin:8px 0'>{text}</h3>", unsafe_allow_html=True)
def KPI(label, value, color="#FFC107", sub=""): st.markdown(f"""<div style="background-color:#000000;border:2px solid {color};border-radius:18px;padding:14px 10px;text-align:center"><div style="color:#FFD54F;font-size:12px;font-weight:800">{label}</div><div style="color:#FFFFFF;font-size:30px;font-weight:900;margin:6px 0">{value}</div><div style="color:#BBBBBB;font-size:11px">{sub}</div></div>""", unsafe_allow_html=True)
def BIG(label, value, bg="#00C853"): st.markdown(f"""<div style="background-color:{bg};border-radius:16px;padding:14px;text-align:center"><div style="color:#FFFFFF;font-size:13px;font-weight:800">{label}</div><div style="color:#FFFFFF;font-size:32px;font-weight:900">{value}</div></div>""", unsafe_allow_html=True)
def CARD(text): st.markdown(f"<div style='background-color:#1E1E1E;border:1px solid #444;border-radius:12px;padding:12px;margin:6px 0;color:#FFFFFF'><span style='color:#FFFFFF'>{text}</span></div>", unsafe_allow_html=True)
def YELLOW_ALERT(text): st.markdown(f"<div style='background-color:#FFD600 !important;border-radius:12px;padding:14px;color:#000000 !important;font-size:15px;font-weight:900'><span style='color:#000000 !important'>{text}</span></div>", unsafe_allow_html=True)
def BLUE_ALERT(text): st.markdown(f"<div style='background-color:#90CAF9 !important;border-radius:12px;padding:14px;color:#000000 !important;font-size:15px;font-weight:700'><span style='color:#000000 !important'>{text}</span></div>", unsafe_allow_html=True)
def GREEN_ALERT(text): st.markdown(f"<div style='background-color:#A5D6A7 !important;border-radius:12px;padding:14px;color:#000000 !important;font-size:15px;font-weight:800'><span style='color:#000000 !important'>{text}</span></div>", unsafe_allow_html=True)
def RED_ALERT(text): st.markdown(f"<div style='background-color:#FF8A80 !important;border-radius:12px;padding:14px;color:#000000 !important;font-size:15px;font-weight:900'><span style='color:#000000 !important'>{text}</span></div>", unsafe_allow_html=True)

def get_stock(farm_id, farm_name):
    rows=get("farm_stock",f"select=*&farm_id=eq.{farm_id}")
    if rows: return rows[0]
    # Create if not exists
    post("farm_stock",{"farm_id":farm_id,"farm_name":farm_name,"hens":500,"egg_trays":0,"feed_kg":0,"feed_used_total":0,"eggs_total":0,"deaths_total":0})
    rows=get("farm_stock",f"select=*&farm_id=eq.{farm_id}")
    return rows[0] if rows else {"hens":0,"egg_trays":0,"feed_kg":0,"feed_used_total":0,"eggs_total":0,"deaths_total":0}

def add_transaction(farm_id, farm_name, typ, cat, desc, amount, qty=0):
    # typ: IN / OUT, amount positive for IN, negative for OUT in balance calc
    # Get current balance
    txs=get("farm_transactions",f"select=*&farm_id=eq.{farm_id}")
    bal=sum(float(x.get("amount") or 0) if x.get("type")=="IN" else -float(x.get("amount") or 0) for x in txs)
    new_bal=bal + (amount if typ=="IN" else -amount)
    post("farm_transactions",{"farm_id":farm_id,"farm_name":farm_name,"trans_date":str(date.today()),"trans_time":now_time(),"type":typ,"category":cat,"description":desc,"amount":amount,"qty":qty,"balance_after":new_bal})
    return new_bal

st.markdown(f"""<div style="background-color:#000000;border:2px solid #FFC107;border-radius:16px;padding:12px;text-align:center;margin-bottom:10px"><div style="font-size:30px;font-weight:900;color:#FFC107">🥚 EGGHUB <span style="color:#FFFFFF">SA</span> + <span style="color:#00C853">CHICKENPRO</span> <span style="font-size:14px;background:#FF0000;color:#fff;padding:3px 8px;border-radius:10px">LIVE</span></div><div style="color:#FFFFFF;font-size:14px;font-weight:700">📅 {now_str()} &nbsp;|&nbsp; GROWTH + FEED + NUTRITION + MONEY + QUALITY &nbsp;•&nbsp; LIVE ON SUPABASE</div></div>""", unsafe_allow_html=True)

if "farmer" not in st.session_state: st.session_state.farmer=None
if "buyer" not in st.session_state: st.session_state.buyer=None
if "is_admin" not in st.session_state: st.session_state.is_admin=False
if st.session_state.farmer: menu=st.sidebar.selectbox("Menu",["Farmer Dashboard","Logout"])
elif st.session_state.buyer: menu=st.sidebar.selectbox("Menu",["Buyer Dashboard","Logout"])
else: menu=st.sidebar.selectbox("Menu",["Register Farmer","Register Buyer","Farmer Login","Buyer Login","Admin Login"])
if menu=="Logout": st.session_state.farmer=None; st.session_state.buyer=None; st.session_state.is_admin=False; st.rerun()

if menu=="Register Farmer":
    TITLE("🐔 Register Farmer - LIVE")
    YELLOW_ALERT("Pay R199 to get Token | WhatsApp 0761156354")
    code=st.text_input("Invite Token").strip(); payref=st.text_input("Payment Reference").strip()
    fname=st.text_input("Farm Name"); owner=st.text_input("Owner Name"); phone=st.text_input("Phone"); area=st.selectbox("Area",["White River","Mbombela","Barberton","Nelspruit","Malelane","Hazyview","Sabie","Graskop","Other Mpumalanga","Gauteng","Limpopo"])
    hens=st.number_input("Hens to start",min_value=10,value=500); breed=st.selectbox("Breed",["Brown - Lohmann","White - Leghorn","Mixed","Other"]); feed0=st.number_input("Feed in stock now (kg)",min_value=0.0,value=200.0); pin=st.text_input("Create 4-digit PIN",type="password",max_chars=4)
    if st.button("Register Farmer",type="primary"):
        if not code or not payref or not fname or not phone or not pin: st.error("Fill ALL!")
        else:
            toks=get("egg_tokens",f"select=*&code=eq.{code}")
            if not toks: st.error("Token NOT FOUND")
            elif toks[0].get("is_used"): st.error("Token USED!")
            else:
                ok=post("egg_farmers",{"name":fname,"owner":owner,"phone":phone,"area":area,"hens":hens,"breed":breed,"pin":hash_pin(pin),"is_active":True,"rating":5,"warnings":0})
                if ok:
                    patch("egg_tokens",f"code=eq.{code}",{"is_used":True,"used_by":fname})
                    # Get farmer id
                    fr=get("egg_farmers",f"select=*&phone=eq.{phone}")
                    if fr: post("farm_stock",{"farm_id":fr[0].get("id"),"farm_name":fname,"hens":hens,"egg_trays":0,"feed_kg":feed0,"feed_used_total":0,"eggs_total":0,"deaths_total":0})
                    st.success(f"Welcome {fname}! Hens {hens}, Feed {feed0}kg. Login now!")
                else: st.error("Failed")
if menu=="Register Buyer":
    TITLE("🛒 Register Buyer - FREE")
    BLUE_ALERT("Spar, Spaza, Bakery, School - FREE")
    bname=st.text_input("Business Name"); bowner=st.text_input("Contact Person"); bphone=st.text_input("Phone"); btype=st.selectbox("Buyer Type",["Spar / Shoprite / Retail","Spaza / Tuckshop","Bakery","School / Creche","Restaurant / Takeaway","Other"]); barea=st.text_input("Delivery Area"); bpin=st.text_input("Create 4-digit PIN",type="password",max_chars=4)
    if st.button("Register Buyer - FREE",type="primary"):
        if not bname or not bphone or not bpin: st.error("Fill ALL!")
        else:
            ok=post("egg_buyers",{"name":bname,"owner":bowner,"phone":bphone,"type":btype,"area":barea,"pin":hash_pin(bpin),"is_active":True})
            if ok: st.success(f"Welcome {bname}!")
            else: st.error("Failed")
if menu=="Farmer Login":
    TITLE("🐔 Farmer Login - 1 Login, 2 Packages")
    BLUE_ALERT(f"Login | {now_str()}")
    phone=st.text_input("Phone"); pin=st.text_input("PIN",type="password")
    if st.button("Login",type="primary"):
        rows=get("egg_farmers",f"select=*&phone=eq.{phone}"); ok=None
        for r in rows:
            if check_pin(pin,r.get("pin")): ok=r; break
        if not ok: st.error("Wrong phone / PIN")
        elif ok.get("is_active")==False: st.error("BLOCKED")
        else: st.session_state.farmer=ok; st.rerun()
if menu=="Buyer Login":
    TITLE("🛒 Buyer Login")
    BLUE_ALERT(f"Login | {now_str()}")
    phone=st.text_input("Phone"); pin=st.text_input("PIN",type="password")
    if st.button("Login",type="primary"):
        rows=get("egg_buyers",f"select=*&phone=eq.{phone}"); ok=None
        for r in rows:
            if check_pin(pin,r.get("pin")): ok=r; break
        if not ok: st.error("Wrong phone / PIN")
        else: st.session_state.buyer=ok; st.rerun()
if menu=="Admin Login":
    TITLE("👑 Admin - EggHub Boss")
    pw=st.text_input("Admin Password",type="password")
    if st.button("Admin Login",type="primary"):
        if pw==ADMIN_PW: st.session_state.is_admin=True; st.rerun()
        else: st.error("Wrong")
    if st.session_state.is_admin:
        TITLE("💰 EGGHUB MONEY BOARD - LIVE")
        listings=get("egg_listings","select=*"); orders=get("egg_orders","select=*"); farmers=get("egg_farmers","select=*"); buyers=get("egg_buyers","select=*")
        total_trays=sum(int(x.get("trays") or 0) for x in listings); total_sales=sum(float(x.get("total") or 0) for x in orders); comm=total_sales*5/55
        today_orders=[x for x in orders if str(x.get("order_date"))==str(date.today())]; today_sales=sum(float(x.get("total") or 0) for x in today_orders)
        stocks=get("farm_stock","select=*"); total_hens=sum(int(x.get("hens") or 0) for x in stocks); total_feed=sum(float(x.get("feed_kg") or 0) for x in stocks)
        c1,c2,c3,c4=st.columns(4)
        with c1: KPI("🥚 TRAYS LISTED",str(total_trays),"#FFC107","On market")
        with c2: KPI("💰 TOTAL SALES",f"R{total_sales:.2f}","#00C853","All time")
        with c3: KPI("🐔 TOTAL HENS",str(total_hens),"#00BCD4","Real LIVE")
        with c4: KPI("🏆 COMMISSION",f"R{comm:.2f}","#FF6D00","R5/tray")
        W(f"Feed Left All Farms: {total_feed}kg | {now_str()}",14,"#FFFFFF")
        TITLE("🗺️ LIVE STOCK BOARD")
        for l in listings:
            if int(l.get("trays") or 0)>0: CARD(f"<b>{l.get('farm_name')}</b> | {l.get('area')} | Grade: {l.get('grade')} | Trays: <b>{l.get('trays')}</b> | Buyer: R{l.get('buyer_price')}/tray")
        TITLE("📦 ALL ORDERS")
        for o in orders:
            CARD(f"Order #{o.get('id')} | Buyer: {o.get('buyer_name')} | Farm: {o.get('farm_name')} | Trays: {o.get('trays')} | Total: R{o.get('total')} | Status: {o.get('status')}")
            if st.button(f"Mark Delivered - {o.get('id')}",key=f"del_{o.get('id')}"): patch("egg_orders",f"id=eq.{o.get('id')}",{"status":"Delivered"}); st.rerun()
        TITLE("🎟️ Create Token - After R199")
        nc=st.text_input("New Token",value="EGG001"); nt=st.text_input("Farm Name"); nph=st.text_input("Phone"); pc=st.checkbox("Confirm PAID R199")
        if st.button("Create Token",type="primary"):
            if not pc: st.error("Tick payment!")
            else:
                ok=post("egg_tokens",{"code":nc,"farm_name":nt,"phone":nph,"amount":199,"is_used":False,"used_by":nt})
                if ok: st.success("Token "+nc+" created!"); st.rerun()
                else: st.error("Failed")

# ===== FARMER DASHBOARD - GROWTH + FEED + MONEY + MARKET =====
if menu=="Farmer Dashboard" and st.session_state.farmer:
    f=st.session_state.farmer
    fid=f.get("id"); stock=get_stock(fid, f.get("name"))
    TITLE(f"Welcome {f.get('name')} - Farmer 🐔🥚 LIVE")
    W(f"📅 {now_str()} | Farm: {f.get('name')} | Owner: {f.get('owner')} | Area: {f.get('area')} | Rating: {f.get('rating')}⭐",14,"#FFFFFF")
    # LIVE DATA
    daily=get("farm_daily",f"select=*&farm_id=eq.{fid}"); feeds=get("farm_feed",f"select=*&farm_id=eq.{fid}"); txs=get("farm_transactions",f"select=*&farm_id=eq.{fid}"); my_listings=get("egg_listings",f"select=*&farm_id=eq.{fid}"); my_orders=get("egg_orders",f"select=*&farm_name=eq.{f.get('name')}"); quals=get("egg_quality",f"select=*&farm_id=eq.{fid}")
    hens=int(stock.get("hens") or 0); egg_trays=int(stock.get("egg_trays") or 0); feed_kg=float(stock.get("feed_kg") or 0)
    # Growth calc - Last 7 days
    last=daily[-1] if daily else None
    last_eggs=int(last.get("eggs") or 0) if last else 0
    laying = last_eggs / max(1,hens)*100 if hens>0 else 0
    feed_used_last=float(last.get("feed_used") or 0) if last else 0
    feed_per_hen = feed_used_last*1000 / max(1,hens) if hens>0 else 0  # grams
    fcr = feed_used_last / max(1,last_eggs) if last_eggs>0 else 0  # kg per egg
    mortality = int(stock.get("deaths_total") or 0) / max(1, int(f.get("hens") or 1))*100
    # Money
    income=sum(float(x.get("amount") or 0) for x in txs if x.get("type")=="IN"); expense=sum(float(x.get("amount") or 0) for x in txs if x.get("type")=="OUT"); profit=income-expense
    today_inc=sum(float(x.get("amount") or 0) for x in txs if x.get("type")=="IN" and str(x.get("trans_date"))==str(date.today())); today_exp=sum(float(x.get("amount") or 0) for x in txs if x.get("type")=="OUT" and str(x.get("trans_date"))==str(date.today())); today_profit=today_inc-today_exp
    # ===== 1. GROWTH DASHBOARDS ON TOP =====
    TITLE("📊 GROWTH DASHBOARD - Helps You Grow Better")
    a,b,c,d=st.columns(4)
    with a: KPI("🥚 LAYING %",f"{laying:.1f}%","#00C853" if laying>=80 else "#FF6D00",f"Last: {last_eggs} eggs / {hens} hens")
    with b: KPI("🌾 FEED / HEN",f"{feed_per_hen:.0f}g","#FFC107",f"Target: 110-120g | FCR: {fcr:.3f}kg/egg")
    with c: KPI("💀 MORTALITY",f"{mortality:.1f}%","#00C853" if mortality<1 else "#FF5252",f"Deaths: {stock.get('deaths_total')}")
    with d: KPI("💰 PROFIT TODAY",f"R{today_profit:.2f}","#00C853" if today_profit>=0 else "#FF5252",f"In: R{today_inc:.0f} - Out: R{today_exp:.0f}")
    # Growth advice - PRO logic
    if laying>=85: GREEN_ALERT(f"✅ EXCELLENT Laying {laying:.1f}%! Hens happy. Keep feed + water + light same.")
    elif laying>=70: YELLOW_ALERT(f"⚠️ Laying {laying:.1f}% - Check: Feed protein 18%? Water clean? Light 16hrs? Calcium?")
    elif laying>0: RED_ALERT(f"❌ LOW Laying {laying:.1f}%! Check sickness, cold, stress, feed quality, water!")
    if feed_per_hen>130: YELLOW_ALERT(f"⚠️ Feed per hen {feed_per_hen:.0f}g TOO HIGH - You are wasting feed! Target 115g. Check spillage.")
    if feed_per_hen>0 and feed_per_hen<90: YELLOW_ALERT(f"⚠️ Feed per hen {feed_per_hen:.0f}g TOO LOW - Hens hungry! Laying will drop! Give more feed.")
    if feed_kg<50: YELLOW_ALERT(f"🚨 FEED LOW! Only {feed_kg}kg left! Buy feed NOW!")
    # ===== 2. GRAPHS BELOW DASHBOARDS =====
    TITLE("📈 GRAPHS - Below Dashboards")
    if daily:
        df=pd.DataFrame(daily)
        SUBTITLE("Eggs per Day - Are hens laying more?"); st.bar_chart(df.groupby("entry_date")["eggs"].sum())
        SUBTITLE("Feed Used per Day (kg) - Are you wasting feed?"); st.bar_chart(df.groupby("entry_date")["feed_used"].sum())
        SUBTITLE("Deaths per Day - Are hens dying?"); st.bar_chart(df.groupby("entry_date")["deaths"].sum())
    if txs:
        tdf=pd.DataFrame(txs); SUBTITLE("Money: IN vs OUT per Day"); st.bar_chart(tdf.groupby(["trans_date","type"])["amount"].sum().unstack(fill_value=0))
    # Real stock KPIs
    e,f2,g,h=st.columns(4)
    with e: KPI("🐔 HENS ALIVE",str(hens),"#00BCD4",f"Started: {f.get('hens')}")
    with f2: KPI("🥚 TRAYS IN STOCK",str(egg_trays),"#FFC107","Real")
    with g: KPI("🌾 FEED LEFT",f"{feed_kg:.0f}kg","#FF6D00","Real")
    with h: KPI("💰 PROFIT ALL TIME",f"R{profit:.2f}","#00C853" if profit>=0 else "#FF5252",f"In R{income:.0f} - Out R{expense:.0f}")
    tabA,tabB,tabC,tabD,tabE,tabF=st.tabs(["📦 A: MY FARM - Daily","🌾 B: FEED + NUTRITION","💰 C: MONEY - Ledger","🥚 D: LIST EGGS - Market","✅ E: QUALITY CHECK","📦 F: MY ORDERS"])
    with tabA:
        TITLE("📦 PACKAGE A: MY FARM - Daily Entry - REAL + DATE TRACKER")
        BLUE_ALERT(f"Current REAL: Hens {hens} | Trays {egg_trays} | Feed {feed_kg}kg | {now_str()}")
        SUBTITLE("1. Today's Entry")
        eggs_today=st.number_input("🥚 Eggs Collected Today (eggs)",min_value=0,value=450); feed_used=st.number_input("🌾 Feed Used Today (kg)",min_value=0.0,value=60.0); water=st.number_input("💧 Water Used Today (litres)",min_value=0.0,value=120.0); deaths=st.number_input("💀 Hens Died Today",min_value=0,value=0); feed_bought=st.number_input("🛒 Feed Bought Today (kg)",min_value=0.0,value=0.0); feed_cost=st.number_input("💰 Feed Cost Today (R) - If bought",min_value=0.0,value=0.0); new_hens=st.number_input("🐥 New Hens Bought",min_value=0,value=0); new_hens_cost=st.number_input("💰 New Hens Cost (R)",min_value=0.0,value=0.0)
        new_trays=eggs_today//30; ph=hens-deaths+new_hens; pf=feed_kg-feed_used+feed_bought; pt=egg_trays+new_trays
        W(f"Preview REAL: Hens {hens}-{deaths}+{new_hens}={ph} | Feed {feed_kg}-{feed_used}+{feed_bought}={pf}kg | Trays {egg_trays}+{new_trays}={pt}",14,"#FFD54F")
        if st.button("✅ SAVE DAILY ENTRY - Update REAL Stock + Money",type="primary"):
            if pf<0: st.error("Not enough feed!")
            elif ph<0: st.error("Deaths > hens!")
            else:
                ok=post("farm_daily",{"farm_id":fid,"farm_name":f.get("name"),"entry_date":str(date.today()),"eggs":eggs_today,"trays":new_trays,"feed_used":feed_used,"feed_bought":feed_bought,"deaths":deaths,"hens_left":ph,"feed_left":pf,"egg_trays_left":pt,"water_litres":water,"notes":f"Daily {now_time()}"})
                patch("farm_stock",f"farm_id=eq.{fid}",{"hens":ph,"egg_trays":pt,"feed_kg":pf,"feed_used_total":float(stock.get("feed_used_total") or 0)+feed_used,"eggs_total":int(stock.get("eggs_total") or 0)+eggs_today,"deaths_total":int(stock.get("deaths_total") or 0)+deaths})
                if feed_bought>0 and feed_cost>0: add_transaction(fid,f.get("name"),"OUT","Feed",f"Feed bought {feed_bought}kg on {date.today()} {now_time()}",feed_cost,feed_bought)
                if new_hens>0 and new_hens_cost>0: add_transaction(fid,f.get("name"),"OUT","Chicks",f"New hens {new_hens} on {date.today()} {now_time()}",new_hens_cost,new_hens)
                if ok: st.success(f"Saved! Hens {ph}, Feed {pf}kg, Trays {pt}. Date: {date.today()} {now_time()}"); st.rerun()
                else: st.error("Save failed")
        SUBTITLE("2. My Daily Log - With Date Tracker")
        for lg in reversed(daily[-10:]): CARD(f"{lg.get('entry_date')} | Eggs: {lg.get('eggs')} ({lg.get('trays')} trays) | Feed: {lg.get('feed_used')}kg | Water: {lg.get('water_litres')}L | Deaths: {lg.get('deaths')} | Hens Left: {lg.get('hens_left')} | Feed Left: {lg.get('feed_left')}kg | Trays Left: {lg.get('egg_trays_left')} | Added: {str(lg.get('created_at'))[:19]}")
        # PDF for Daily
        rows=""
        for lg in daily: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('entry_date')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('eggs')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('feed_used')}kg</td><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('deaths')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('hens_left')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('egg_trays_left')}</td></tr>"
        hc=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">📦 {f.get('name')} - DAILY LOG</h2><p style="text-align:center;color:#000"><b>Printed:</b> {now_str()}<br>Hens: {hens} | Trays: {egg_trays} | Feed: {feed_kg}kg</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Eggs</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Feed</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Deaths</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Hens Left</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Trays Left</th></tr>{rows}</table><p style="text-align:center;color:#000">{COPYRIGHT}</p></div>"""
        print_pdf("Daily Log",hc,"daily_pdf","🖨️ PRINT DAILY LOG - PDF + DATE")
    with tabB:
        TITLE("🌾 FEED + NUTRITION - What Hens Eat = How Many Eggs")
        BLUE_ALERT("Target for Layers: Protein 17-18%, Calcium 3.5-4%, Feed 115g/hen/day, Water 200ml/hen/day, Light 16hrs. If you give less, laying drops!")
        SUBTITLE("Add Feed / Nutrition Entry")
        ftype=st.selectbox("Feed Type",["Layer Mash","Layer Pellets","Grower","Starter","Mixed / Other"]); fkg=st.number_input("Feed Kg Bought / Given",min_value=0.0,value=60.0); prot=st.number_input("Protein %",min_value=0.0,value=18.0); calc=st.number_input("Calcium %",min_value=0.0,value=3.5); water2=st.number_input("Water Litres Today",min_value=0.0,value=120.0); vit=st.selectbox("Vitamins / Supplements",["None","Vitamin A+D+E","Calcium + D3","Electrolytes","Antibiotics (if sick)","Other"]); fcost=st.number_input("Feed Cost (R)",min_value=0.0,value=900.0); supplier=st.text_input("Supplier"); notes=st.text_input("Notes - e.g. Hens not eating, feed dusty")
        # Nutrition advice
        if prot<17: YELLOW_ALERT(f"⚠️ Protein {prot}% TOO LOW! Layers need 17-18%. Low protein = Small eggs + Low laying!")
        if calc<3.0: YELLOW_ALERT(f"⚠️ Calcium {calc}% TOO LOW! Hens need 3.5%. Low calcium = Soft shells + Cracked eggs! Give oyster shell!")
        if water2 < hens*0.15: YELLOW_ALERT(f"⚠️ Water {water2}L TOO LOW! {hens} hens need {hens*0.2:.0f}L/day. No water = No eggs!")
        if st.button("✅ SAVE FEED + NUTRITION + Add to Money",type="primary"):
            ok=post("farm_feed",{"farm_id":fid,"farm_name":f.get("name"),"feed_date":str(date.today()),"feed_type":ftype,"feed_kg":fkg,"protein_pct":prot,"calcium_pct":calc,"water_litres":water2,"vitamins":vit,"cost":fcost,"supplier":supplier,"notes":notes})
            if fcost>0: add_transaction(fid,f.get("name"),"OUT","Feed",f"Feed {ftype} {fkg}kg Protein {prot}% Calcium {calc}% on {date.today()} {now_time()}",fcost,fkg)
            if ok: st.success(f"Saved Feed! {fkg}kg, Protein {prot}%, Calcium {calc}%, Cost R{fcost}. Date: {date.today()} {now_time()}"); st.rerun()
            else: st.error("Save failed")
        SUBTITLE("Feed History - With Date Tracker")
        for fd in reversed(feeds[-10:]): CARD(f"{fd.get('feed_date')} | {fd.get('feed_type')} | {fd.get('feed_kg')}kg | Protein {fd.get('protein_pct')}% | Calcium {fd.get('calcium_pct')}% | Water {fd.get('water_litres')}L | Vit: {fd.get('vitamins')} | Cost R{fd.get('cost')} | Supplier: {fd.get('supplier')} | Added: {str(fd.get('created_at'))[:19]}")
        # Feed PDF
        rows=""
        for fd in feeds: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{fd.get('feed_date')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{fd.get('feed_type')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{fd.get('feed_kg')}kg</td><td style='border:1px solid #000;padding:6px;color:#000'>{fd.get('protein_pct')}%</td><td style='border:1px solid #000;padding:6px;color:#000'>{fd.get('calcium_pct')}%</td><td style='border:1px solid #000;padding:6px;color:#000'>R{fd.get('cost')}</td></tr>"
        hc2=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">🌾 {f.get('name')} - FEED + NUTRITION REPORT</h2><p style="text-align:center;color:#000"><b>Printed:</b> {now_str()}<br>Target: Protein 17-18%, Calcium 3.5%, Feed 115g/hen/day</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Feed Type</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Kg</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Protein</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Calcium</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Cost</th></tr>{rows}</table><p style="text-align:center;color:#000">{COPYRIGHT}</p></div>"""
        print_pdf("Feed Report",hc2,"feed_pdf","🖨️ PRINT FEED + NUTRITION - PDF + DATE")
    with tabC:
        TITLE("💰 MONEY - Every Transaction, Makes Sense")
        BLUE_ALERT("Every IN and OUT is logged with Date + Time. Profit = IN - OUT. No fake money!")
        a1,b1,c1=st.columns(3)
        with a1: BIG("💰 TOTAL IN",f"R{income:.2f}","#00C853")
        with b1: BIG("💸 TOTAL OUT",f"R{expense:.2f}","#FF5252")
        with c1: BIG("🏆 PROFIT",f"R{profit:.2f}","#00C853" if profit>=0 else "#FF5252")
        W(f"Today: IN R{today_inc:.2f} - OUT R{today_exp:.2f} = PROFIT R{today_profit:.2f} | {now_str()}",15,"#FFFFFF",True)
        SUBTITLE("Add Transaction Manually")
        ttype=st.selectbox("Type",["OUT - Expense","IN - Income"]); cat=st.selectbox("Category",["Feed","Medicine / Vaccine","Chicks","Transport","Egg Sales","Chicken Sales","Labour","Other"]); desc=st.text_input("Description - e.g. Sold 10 trays to Spar"); amt=st.number_input("Amount (R)",min_value=0.0,value=500.0); qty=st.number_input("Qty (if any)",min_value=0.0,value=0.0)
        if st.button("✅ SAVE TRANSACTION",type="primary"):
            typ="IN" if "IN" in ttype else "OUT"
            bal=add_transaction(fid,f.get("name"),typ,cat,desc,amt,qty)
            st.success(f"Saved! {typ} {cat} R{amt}. New Balance: R{bal:.2f}. Date: {date.today()} {now_time()}"); st.rerun()
        SUBTITLE("Money Ledger - With Date + Time Tracker")
        for tx in reversed(txs[-20:]):
            col = "#69F0AE" if tx.get("type")=="IN" else "#FF8A80"
            CARD(f"{tx.get('trans_date')} {tx.get('trans_time')} | <b style='color:{col}'>{tx.get('type')}</b> | {tx.get('category')} | {tx.get('description')} | Amount: R{tx.get('amount')} | Balance After: R{tx.get('balance_after')} | Added: {str(tx.get('created_at'))[:19]}")
        rows=""
        for tx in txs: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{tx.get('trans_date')} {tx.get('trans_time')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{tx.get('type')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{tx.get('category')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{tx.get('description')}</td><td style='border:1px solid #000;padding:6px;color:#000'>R{tx.get('amount')}</td><td style='border:1px solid #000;padding:6px;color:#000'>R{tx.get('balance_after')}</td></tr>"
        hc3=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">💰 {f.get('name')} - MONEY LEDGER</h2><p style="text-align:center;color:#000"><b>Printed:</b> {now_str()}</p><p style="color:#000"><b>IN:</b> R{income:.2f} | <b>OUT:</b> R{expense:.2f} | <b>PROFIT:</b> R{profit:.2f}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date + Time</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Type</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Category</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Description</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Amount</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Balance</th></tr>{rows}</table><p style="text-align:center;color:#000">{COPYRIGHT}</p></div>"""
        print_pdf("Money Ledger",hc3,"money_pdf","🖨️ PRINT MONEY LEDGER - PDF + DATE")
    with tabD:
        TITLE("🥚 LIST EGGS on EggHub Market - REAL Subtraction")
        BLUE_ALERT(f"REAL Stock: {egg_trays} trays. Listing SUBTRACTS from stock.")
        if egg_trays==0: RED_ALERT("❌ 0 trays! Go to MY FARM, add eggs first!")
        else:
            trays=st.number_input("How many trays to list? (Max "+str(egg_trays)+")",min_value=1,value=min(10,egg_trays)); grade=st.selectbox("Grade",["Large","Medium","Extra Large","Small","Mixed"]); price=st.number_input("Your Price per Tray",min_value=30.0,value=50.0); buyer_price=price+5
            W(f"Buyer pays R{buyer_price:.2f} | You get R{price:.2f} + EggHub R5 | After: {egg_trays-trays} trays left",14,"#FFD54F")
            coll=st.date_input("Collection Date",value=date.today())
            if st.button("✅ LIST EGGS - Reserve REAL Stock",type="primary"):
                if trays>egg_trays: st.error(f"Only {egg_trays} trays!")
                else:
                    patch("farm_stock",f"farm_id=eq.{fid}",{"egg_trays":egg_trays-trays})
                    post("egg_listings",{"farm_id":fid,"farm_name":f.get("name"),"area":f.get("area"),"trays":trays,"grade":grade,"price_per_tray":price,"buyer_price":buyer_price,"listing_date":str(coll),"status":"Available"})
                    st.success(f"Listed {trays} trays. Stock now {egg_trays-trays}."); st.rerun()
        TITLE("My Listings")
        for l in my_listings: CARD(f"{l.get('listing_date')} | {l.get('trays')} trays | Grade: {l.get('grade')} | Price: R{l.get('price_per_tray')} | Buyer: R{l.get('buyer_price')} | Status: {l.get('status')} | Added: {str(l.get('created_at'))[:19]}")
        rows=""
        for l in my_listings: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{l.get('listing_date')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{l.get('trays')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{l.get('grade')}</td><td style='border:1px solid #000;padding:6px;color:#000'>R{l.get('price_per_tray')}</td></tr>"
        hc4=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">🥚 {f.get('name')} - LISTINGS</h2><p style="text-align:center;color:#000"><b>Printed:</b> {now_str()}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Trays</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Grade</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Price</th></tr>{rows}</table></div>"""
        print_pdf("Listings",hc4,"list_pdf","🖨️ PRINT LISTINGS - PDF + DATE")
    with tabE:
        TITLE("✅ QUALITY CHECK - Before Delivery")
        YELLOW_ALERT("Check 10 eggs: Candle + Weigh + Look + Smell. 9/10 pass = PASS.")
        qc_trays=st.number_input("Trays to Check",min_value=1,value=10); sample=st.number_input("Sample Checked",min_value=1,value=10); cracks=st.number_input("Cracked",min_value=0,value=0); dirty=st.number_input("Dirty / Bloody",min_value=0,value=0); avg_w=st.number_input("Avg Weight (g)",min_value=30.0,value=62.0); candle=st.selectbox("Candling",["Clear - Good","Some dark spots","Many dark spots - Rotten"]); grade2=grade_from_weight(avg_w)
        W(f"Auto Grade: {grade2}",16,"#FFD54F",True)
        passed=(sample-cracks-dirty)>=9 and candle=="Clear - Good"
        if st.button("✅ SUBMIT QUALITY CHECK",type="primary"):
            res="PASS" if passed else "FAIL"
            ok=post("egg_quality",{"farm_id":fid,"farm_name":f.get("name"),"trays":qc_trays,"sample_checked":sample,"cracks":cracks,"dirty":dirty,"avg_weight":avg_w,"grade":grade2,"candle_result":candle,"result":res,"check_date":str(date.today())})
            if ok:
                if res=="PASS": GREEN_ALERT(f"✅ PASS! Grade {grade2}")
                else: RED_ALERT(f"❌ FAIL! Don't deliver!")
                st.rerun()
            else: st.error("Failed")
        TITLE("Quality History + Date Tracker")
        for q in quals: CARD(f"{q.get('check_date')} | Trays: {q.get('trays')} | Cracks: {q.get('cracks')}/10 | Weight: {q.get('avg_weight')}g | Grade: {q.get('grade')} | Result: **{q.get('result')}** | Added: {str(q.get('created_at'))[:19]}")
        rows=""
        for q in quals: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{q.get('check_date')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{q.get('trays')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{q.get('cracks')}/10</td><td style='border:1px solid #000;padding:6px;color:#000'>{q.get('avg_weight')}g</td><td style='border:1px solid #000;padding:6px;color:#000'>{q.get('result')}</td></tr>"
        hc5=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">✅ {f.get('name')} - QUALITY REPORT</h2><p style="text-align:center;color:#000"><b>Printed:</b> {now_str()}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Trays</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Cracks</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Weight</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Result</th></tr>{rows}</table></div>"""
        print_pdf("Quality",hc5,"qual_pdf","🖨️ PRINT QUALITY - PDF + DATE")
    with tabF:
        TITLE("📦 MY ORDERS")
        for o in my_orders:
            CARD(f"Order #{o.get('id')} | Buyer: {o.get('buyer_name')} | Trays: {o.get('trays')} | Total for you: R{float(o.get('total') or 0)*50/55:.2f} | Date: {o.get('order_date')} | Status: {o.get('status')}")
            if o.get("status")!="Paid":
                if st.button(f"✅ Confirm Payment Received - Order {o.get('id')}",key=f"pay_{o.get('id')}"):
                    patch("egg_orders",f"id=eq.{o.get('id')}",{"status":"Paid"})
                    add_transaction(fid,f.get("name"),"IN","Egg Sales",f"EggHub Order #{o.get('id')} Buyer {o.get('buyer_name')} {o.get('trays')} trays on {date.today()} {now_time()}",float(o.get("total") or 0)*50/55,o.get("trays"))
                    st.success("Payment confirmed! Added to Money Ledger!"); st.rerun()
        rows=""
        for o in my_orders: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{o.get('order_date')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{o.get('buyer_name')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{o.get('trays')}</td><td style='border:1px solid #000;padding:6px;color:#000'>R{o.get('total')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{o.get('status')}</td></tr>"
        hc6=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">📦 {f.get('name')} - ORDERS</h2><p style="text-align:center;color:#000"><b>Printed:</b> {now_str()}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Buyer</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Trays</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Total</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Status</th></tr>{rows}</table></div>"""
        print_pdf("Orders",hc6,"orders_pdf","🖨️ PRINT ORDERS - PDF + DATE")
    # BOTTOM PRINT CENTRE - FULL FARM REPORT
    st.divider(); TITLE("🖨️ PRINT CENTRE - Full Farm Report (All Data)")
    all_rows=""
    for lg in daily: all_rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('entry_date')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('eggs')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('feed_used')}kg</td><td style='border:1px solid #000;padding:6px;color:#000'>{lg.get('deaths')}</td><td style='border:1px solid #000;padding:6px;color:#000'>R{profit:.2f}</td></tr>"
    full_hc=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">🥚 {f.get('name')} - FULL FARM REPORT</h2><p style="text-align:center;color:#000"><b>Printed:</b> {now_str()}<br>Owner: {f.get('owner')} | Area: {f.get('area')} | Hens: {hens} | Trays: {egg_trays} | Feed: {feed_kg}kg<br><b>Laying:</b> {laying:.1f}% | <b>Feed/Hen:</b> {feed_per_hen:.0f}g | <b>Mortality:</b> {mortality:.1f}% | <b>Profit:</b> R{profit:.2f} (IN R{income:.2f} - OUT R{expense:.2f})</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Eggs</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Feed</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Deaths</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Profit</th></tr>{all_rows}</table><p style="text-align:center;color:#000">{COPYRIGHT}</p></div>"""
    print_pdf("Full Report",full_hc,"full_pdf","🖨️ PRINT FULL FARM REPORT - ALL DATA - PDF + DATE")

if menu=="Buyer Dashboard" and st.session_state.buyer:
    b=st.session_state.buyer
    TITLE(f"Welcome {b.get('name')} - Buyer 🛒 LIVE")
    W(f"📅 {now_str()} | {b.get('name')} | {b.get('type')} | {b.get('area')}",14,"#FFFFFF")
    listings=get("egg_listings","select=*"); my_orders=get("egg_orders",f"select=*&buyer_name=eq.{b.get('name')}")
    avail=[x for x in listings if x.get("status")=="Available" and int(x.get("trays") or 0)>0]; total_avail=sum(int(x.get("trays") or 0) for x in avail); my_total=sum(float(x.get("total") or 0) for x in my_orders)
    a,b2,c=st.columns(3)
    with a: KPI("🥚 TRAYS AVAILABLE",str(total_avail),"#FFC107","LIVE")
    with b2: KPI("📦 MY ORDERS",str(len(my_orders)),"#FF6D00","All time")
    with c: KPI("💰 MY SPEND",f"R{my_total:.2f}","#00C853","All time")
    TITLE("📊 GRAPHS - Availability")
    if avail:
        df=pd.DataFrame(avail); SUBTITLE("Trays by Area"); st.bar_chart(df.groupby("area")["trays"].sum()); SUBTITLE("Trays by Grade"); st.bar_chart(df.groupby("grade")["trays"].sum())
    tab1,tab2,tab3=st.tabs(["🛒 ORDER EGGS","📦 MY ORDERS","🧾 INVOICE + VAT"])
    with tab1:
        TITLE("🛒 ORDER EGGS - LIVE")
        BLUE_ALERT("Ordering SUBTRACTS trays in REAL time LIVE.")
        for l in avail: CARD(f"<b>{l.get('farm_name')}</b> | {l.get('area')} | Grade: {l.get('grade')} | Trays LEFT: {l.get('trays')} | Buyer Price: R{l.get('buyer_price')}/tray | Date: {l.get('listing_date')}")
        if avail:
            sel=st.selectbox("Pick Farm",[f"{x.get('farm_name')} - {x.get('grade')} - {x.get('trays')} trays LEFT - R{x.get('buyer_price')}/tray" for x in avail],key="buy_sel"); qty=st.number_input("How many trays?",min_value=1,value=5); del_date=st.date_input("Delivery Date",value=date.today())
            chosen=avail[0]
            for x in avail:
                if x.get("farm_name") in sel: chosen=x; break
            unit=float(chosen.get("buyer_price") or 0); total=qty*unit; ex,vat=vat_breakdown(total)
            W(f"After order, listing will have: {int(chosen.get('trays') or 0)-qty} trays left",14,"#FFD54F")
            BIG("TOTAL (incl VAT)",f"R{total:.2f}","#FF6D00"); W(f"Ex VAT: R{ex:.2f} | VAT 15%: R{vat:.2f} | {now_str()}",14,"#FFFFFF")
            if st.button("✅ ORDER NOW",type="primary"):
                if qty > int(chosen.get("trays") or 0): st.error(f"Only {chosen.get('trays')} left!")
                else:
                    ok=post("egg_orders",{"buyer_name":b.get("name"),"buyer_id":b.get("id"),"farm_name":chosen.get("farm_name"),"trays":qty,"price_per_tray":unit,"total":total,"order_date":str(date.today()),"delivery_date":str(del_date),"status":"Pending - EggHub to Collect"})
                    if ok:
                        new_trays=int(chosen.get("trays") or 0)-qty
                        patch("egg_listings",f"id=eq.{chosen.get('id')}",{"trays":new_trays,"status":"Available" if new_trays>0 else "Sold Out"})
                        st.success(f"Ordered {qty} trays! Listing now {new_trays} left. LIVE!"); st.rerun()
                    else: st.error("Order failed")
    with tab2:
        TITLE("📦 MY ORDERS")
        for o in my_orders: CARD(f"Order #{o.get('id')} | Farm: {o.get('farm_name')} | Trays: {o.get('trays')} | Total: R{o.get('total')} | Order: {o.get('order_date')} | Delivery: {o.get('delivery_date')} | Status: {o.get('status')} | Added: {str(o.get('created_at'))[:19]}")
        rows=""
        for o in my_orders: rows+=f"<tr><td style='border:1px solid #000;padding:6px;color:#000'>{o.get('order_date')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{o.get('farm_name')}</td><td style='border:1px solid #000;padding:6px;color:#000'>{o.get('trays')}</td><td style='border:1px solid #000;padding:6px;color:#000'>R{o.get('total')}</td></tr>"
        hc=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:15px"><h2 style="text-align:center;color:#000">🛒 {b.get('name')} - BUYER REPORT</h2><p style="text-align:center;color:#000"><b>Printed:</b> {now_str()}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Date</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Farm</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Trays</th><th style="border:1px solid #000;padding:6px;background:#eee;color:#000">Total</th></tr>{rows}</table></div>"""
        print_pdf("Buyer Report",hc,"buyer_rep","🖨️ PRINT BUYER REPORT - PDF + DATE")
    with tab3:
        TITLE("🧾 INVOICE + VAT")
        BLUE_ALERT("ONE Tax Invoice from EggHub.")
        if my_orders:
            sel_o=st.selectbox("Pick Order",[f"Order #{x.get('id')} - {x.get('trays')} trays - R{x.get('total')}" for x in my_orders],key="inv_sel")
            chosen_o=my_orders[0]
            for x in my_orders:
                if str(x.get("id")) in sel_o: chosen_o=x; break
            tot=float(chosen_o.get("total") or 0); ex,vat=vat_breakdown(tot)
            BIG("SUBTOTAL ex VAT",f"R{ex:.2f}","#FF8F00"); BIG("VAT 15%",f"R{vat:.2f}","#00BCD4"); BIG("TOTAL incl VAT",f"R{tot:.2f}","#00C853")
            W(f"Invoice INV-EGG-{chosen_o.get('id')} | Date: {chosen_o.get('order_date')} | Time: {now_str()} | Buyer: {b.get('name')}",14,"#FFFFFF")
            rows=f"<tr><td style='border:1px solid #000;padding:8px;color:#000'>Eggs - {chosen_o.get('farm_name')}</td><td style='border:1px solid #000;padding:8px;color:#000'>{chosen_o.get('trays')}</td><td style='border:1px solid #000;padding:8px;color:#000'>R{float(chosen_o.get('price_per_tray') or 0):.2f}</td><td style='border:1px solid #000;padding:8px;color:#000'>R{tot:.2f}</td></tr>"
            inv_html=f"""<div style="font-family:Arial;color:#000;background:#fff;padding:20px"><h2 style="text-align:center;color:#000">🧾 TAX INVOICE - EggHub SA</h2><p style="color:#000"><b>EggHub SA</b> | Sbusiso Malambe | 0761156354<br><b>Date & Time:</b> {now_str()}</p><hr><p style="color:#000"><b>Invoice:</b> INV-EGG-{chosen_o.get('id')} | <b>Date:</b> {chosen_o.get('order_date')}<br><b>Buyer:</b> {b.get('name')} | <b>Farm:</b> {chosen_o.get('farm_name')}</p><table style="width:100%;border-collapse:collapse;color:#000"><tr><th style="border:1px solid #000;padding:8px;background:#eee;color:#000">Item</th><th style="border:1px solid #000;padding:8px;background:#eee;color:#000">Trays</th><th style="border:1px solid #000;padding:8px;background:#eee;color:#000">Price</th><th style="border:1px solid #000;padding:8px;background:#eee;color:#000">Total</th></tr>{rows}</table><p style="text-align:right;color:#000"><b>Ex VAT: R{ex:.2f}</b><br><b>VAT 15%: R{vat:.2f}</b><br><b style="font-size:20px">TOTAL: R{tot:.2f}</b></p></div>"""
            print_pdf("Invoice",inv_html,"buyer_inv","🖨️ PRINT INVOICE - PDF + DATE")

st.caption(COPYRIGHT + " | LIVE on Supabase | Every transaction has Date + Time tracker | Every tab has PDF")
