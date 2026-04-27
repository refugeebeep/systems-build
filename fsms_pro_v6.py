import streamlit as st
import pandas as pd
from datetime import datetime
import json
import os

# --- 1. UI & THEME CONFIGURATION ---
st.set_page_config(
    page_title="FSMS Pro v6",
    page_icon="🛡️",
    layout="wide"
)

# Professional UX Styling
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    .stButton>button { 
        width: 100%; border-radius: 10px; height: 3.5em;
        background-color: #0f172a; color: #2dd4bf; 
        font-weight: bold; border: 1px solid #2dd4bf;
        transition: 0.3s;
    }
    .stButton>button:hover { background-color: #2dd4bf; color: #0f172a; transform: translateY(-2px); }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] { 
        background-color: #e2e8f0; border-radius: 8px 8px 0 0; padding: 10px 20px; 
    }
    .stTabs [aria-selected="true"] { background-color: #0f172a !important; color: white !important; }
    .entry-container {
        border: 1px solid #e2e8f0; padding: 20px; border-radius: 12px; 
        background-color: white; margin-bottom: 20px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
    }
    .report-card { 
        padding: 20px; border-radius: 12px; background-color: white; 
        border-left: 6px solid #2dd4bf; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        margin-bottom: 20px; 
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. DATA PERSISTENCE ---
DB_FILE = "facility_data_v6.json"

def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as f: return json.load(f)
        except: return {}
    return {}

def save_to_db(date, category, site, entry_data):
    db = load_db()
    date_str = date.strftime("%Y-%m-%d")
    if date_str not in db: db[date_str] = {}
    if category not in db[date_str]: db[date_str][category] = {}
    if site not in db[date_str][category]: db[date_str][category][site] = []
    
    def clean(d):
        if isinstance(d, list):
            return [clean(v) for v in d if clean(v)]
        if isinstance(d, dict):
            res = {}
            for k, v in d.items():
                cv = clean(v)
                if cv not in [None, "", 0, "None", [], {}]: res[k] = cv
            return res
        return d

    final_entry = clean(entry_data)
    if final_entry:
        final_entry["_timestamp"] = datetime.now().strftime("%H:%M:%S")
        db[date_str][category][site].append(final_entry)
        with open(DB_FILE, "w") as f:
            json.dump(db, f, indent=4)
        return True
    return False

# --- 3. DYNAMIC COUNTERS ---
if 'v6_proj_count' not in st.session_state: st.session_state.v6_proj_count = 1
if 'v6_maint_count' not in st.session_state: st.session_state.v6_maint_count = 1
if 'v6_pers_count' not in st.session_state: st.session_state.v6_pers_count = 1

def add_p(): st.session_state.v6_proj_count += 1
def add_m(): st.session_state.v6_maint_count += 1
def add_s(): st.session_state.v6_pers_count += 1

# --- 4. NAVIGATION ---
st.sidebar.title("🛡️ FSMS Pro v6")
nav = st.sidebar.radio("Navigation", ["Dashboard", "Data Entry", "Personnel Directory", "Daily Reports"])
sel_date = st.sidebar.date_input("Target Date", datetime.now())
all_sites = ["Buruburu", "Kenya Kids", "KAG HQ", "KK Towers"]

if nav == "Dashboard":
    st.title("Operations Command Center")
    st.markdown("Welcome to the FSMS Dashboard. Use the sidebar to navigate.")
    st.info("Current Active Version: v6.0")

elif nav == "Data Entry":
    st.markdown("## Operational Data Entry")
    t1, t2, t3, t4 = st.tabs(["🏗️ Site & Projects", "🔒 Security", "⚠️ Risks", "👥 Personnel"])

    with t1:
        site = st.selectbox("Select Active Site", all_sites)
        
        # 1. Site Condition
        st.markdown("#### Facility State")
        site_cond = st.text_area("Site Condition Description", placeholder="Enter detailed condition notes here...")

        # 2. Dynamic Maintenance
        st.divider()
        st.markdown("#### 🛠️ Maintenance & Repairs")
        m_list = []
        for j in range(st.session_state.v6_maint_count):
            with st.container():
                st.markdown(f"<div class='entry-container'><strong>Repair #{j+1}</strong>", unsafe_allow_html=True)
                mc1, mc2, mc3 = st.columns([2, 1, 1])
                with mc1: m_nature = st.text_input("Work Nature", key=f"v6m_n_{j}")
                with mc2: m_priority = st.selectbox("Priority", ["Normal", "High", "Critical"], key=f"v6m_p_{j}")
                with mc3: m_cost = st.number_input("Cost (Ksh)", min_value=0, key=f"v6m_c_{j}")
                
                mc4, mc5, mc6 = st.columns([1, 1, 1])
                with mc4: m_q = st.text_input("Fiscal Quarter", key=f"v6m_q_{j}")
                with mc5: m_tech = st.text_input("Technician", key=f"v6m_t_{j}")
                with mc6: m_file = st.file_uploader("📎 Attachment", key=f"v6m_f_{j}")
                
                m_list.append({"Nature": m_nature, "Priority": m_priority, "Cost": m_cost, "Quarter": m_q, "Tech": m_tech, "File": m_file.name if m_file else None})
                st.markdown("</div>", unsafe_allow_html=True)
        st.button("➕ Add Maintenance Task", on_click=add_m)

        # 3. Dynamic Projects
        st.divider()
        st.markdown("#### 🏗️ Projects")
        p_list = []
        for i in range(st.session_state.v6_proj_count):
            with st.container():
                st.markdown(f"<div class='entry-container'><strong>Project #{i+1}</strong>", unsafe_allow_html=True)
                pc1, pc2, pc3 = st.columns([2, 1, 1])
                with pc1: p_name = st.text_input("Project Name", key=f"v6p_n_{i}")
                with pc2: p_stat = st.selectbox("Status", ["", "New", "Ongoing", "Completed"], key=f"v6p_s_{i}")
                with pc3: p_bud = st.number_input("Budget (Ksh)", min_value=0, key=f"v6p_b_{i}")
                
                pc4, pc5, pc6 = st.columns([1, 1, 1])
                with pc4: p_q = st.text_input("Fiscal Quarter", key=f"v6p_q_{i}")
                with pc5: p_curr = st.number_input("Expenditure", min_value=0, key=f"v6p_c_{i}")
                with pc6: p_file = st.file_uploader("📎 Project File", key=f"v6p_f_{i}")
                
                p_list.append({"Name": p_name, "Status": p_stat, "Budget": p_bud, "Quarter": p_q, "ActualCost": p_curr, "File": p_file.name if p_file else None})
                st.markdown("</div>", unsafe_allow_html=True)
        st.button("➕ Add Project Record", on_click=add_p)

        # Kenya Kids/KK Towers logic
        kk_data = {}
        if site == "Kenya Kids":
            st.divider()
            st.markdown("#### 🧒 Kenya Kids Ops")
            ck1, ck2 = st.columns(2)
            with ck1:
                c_name = st.text_input("Child Name")
                c_dob = st.date_input("DOB", min_value=datetime(1990, 1, 1))
            with ck2:
                c_class = st.text_input("Class")
                c_desc = st.text_area("Notes")
            g_ret = st.text_area("Government Returns Space")
            bk1, bk2 = st.columns(2)
            with bk1: b_m, b_h = st.text_input("Bus Maint."), st.text_input("Bus Hire")
            with bk2: b_dr, b_ds = st.text_input("Driver"), st.text_area("Trip Details")
            kk_data = {"Children": {"Name": c_name, "DOB": str(c_dob), "Class": c_class, "Desc": c_desc}, "Returns": g_ret, "Bus": {"Maint": b_m, "Hire": b_h, "Driver": b_dr, "Desc": b_ds}}
        
        ten_data = {}
        if site == "KK Towers":
            st.divider()
            st.markdown("#### 🏢 Tenancy")
            t_u, t_n = st.text_input("Unit #"), st.text_input("Tenant")
            t_a, t_c = st.selectbox("Action", ["", "In", "Out", "Repair"]), st.number_input("Cost", min_value=0)
            ten_data = {"Unit": t_u, "Name": t_n, "Action": t_a, "Cost": t_c}

        if st.button(f"🚀 Submit {site} Logs"):
            payload = {"SiteCond": site_cond, "Maint": m_list, "Projects": p_list, "KenyaKids": kk_data, "Tenancy": ten_data}
            if save_to_db(sel_date, "Operations", site, payload):
                st.success("Operational data archived.")
                st.session_state.v6_proj_count = 1
                st.session_state.v6_maint_count = 1

    with t4:
        st.markdown("#### 👥 Personnel Management")
        pers_list = []
        for k in range(st.session_state.v6_pers_count):
            with st.container():
                st.markdown(f"<div class='entry-container'><strong>Staff Member #{k+1}</strong>", unsafe_allow_html=True)
                sc1, sc2, sc3 = st.columns([1, 1, 1])
                with sc1: s_site = st.selectbox("Deployment Site", all_sites, key=f"v6s_s_{k}")
                with sc2: s_cat = st.radio("Category", ["Permanent", "Casual"], key=f"v6s_c_{k}", horizontal=True)
                with sc3: s_name = st.text_input("Full Name", key=f"v6s_n_{k}")
                
                sc4, sc5 = st.columns(2)
                with sc4: s_duty = st.text_input("Assigned Duty", key=f"v6s_d_{k}")
                with sc5: s_pay = st.number_input("Pay/Rate (Ksh)", min_value=0, key=f"v6s_p_{k}")
                pers_list.append({"Name": s_name, "Category": s_cat, "Site": s_site, "Duty": s_duty, "Pay": s_pay})
                st.markdown("</div>", unsafe_allow_html=True)
        st.button("➕ Add Another Staff Member", on_click=add_s)
        
        if st.button("🚀 Save Personnel Records"):
            for staff in pers_list:
                save_to_db(sel_date, "Personnel", staff["Category"], staff)
            st.success("Personnel logs updated.")
            st.session_state.v6_pers_count = 1

elif nav == "Personnel Directory":
    st.title("👥 Personnel Directory")
    db = load_db()
    all_p = []
    for date, cats in db.items():
        if "Personnel" in cats:
            for cat_type, entries in cats["Personnel"].items():
                for entry in entries: all_p.append(entry)
    
    if all_p:
        df = pd.DataFrame(all_p)
        if "_timestamp" in df.columns: df = df.drop(columns=["_timestamp"])
        st.dataframe(df, use_container_width=True)
    else: st.warning("No staff records found.")

elif nav == "Daily Reports":
    st.title(f"Daily Report: {sel_date}")
    db = load_db()
    day = sel_date.strftime("%Y-%m-%d")
    if day in db:
        for cat, sites in db[day].items():
            st.subheader(cat)
            for site, entries in sites.items():
                for entry in entries:
                    with st.container():
                        st.markdown(f"<div class='report-card'><strong>{site}</strong>", unsafe_allow_html=True)
                        st.write(entry)
                        st.markdown("</div>", unsafe_allow_html=True)
    else: st.warning("No data found for this date.")
