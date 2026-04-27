import streamlit as st
import pandas as pd
from datetime import datetime
import json
import os

# --- 1. UI & THEME CONFIGURATION ---
st.set_page_config(
    page_title="FSMS Pro v4",
    page_icon="🛡️",
    layout="wide"
)

# Custom Styling (Slate & Emerald)
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    .stButton>button { 
        width: 100%; border-radius: 10px; height: 3.5em;
        background-color: #0f172a; color: #10b981; 
        font-weight: bold; border: 1px solid #10b981;
        transition: 0.3s;
    }
    .stButton>button:hover { background-color: #10b981; color: white; border: 1px solid #10b981; }
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] { 
        background-color: #cbd5e1; border-radius: 8px 8px 0 0; padding: 10px 25px; 
    }
    .stTabs [aria-selected="true"] { background-color: #0f172a !important; color: white !important; }
    .entry-container {
        border: 1px solid #e2e8f0; padding: 20px; border-radius: 15px; 
        background-color: white; margin-bottom: 20px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
    }
    .report-card { 
        padding: 20px; border-radius: 12px; background-color: white; 
        border-left: 6px solid #10b981; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        margin-bottom: 20px; 
    }
    .landing-header { text-align: center; padding: 40px 0; }
    </style>
    """, unsafe_allow_html=True)

# SVG Icons
SVG_FACILITY = '<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18"></path><path d="M3 7v1a3 3 0 0 0 6 0V7m0 1a3 3 0 0 0 6 0V7m0 1a3 3 0 0 0 6 0V7H3z"></path><path d="M5 21V10.85"></path><path d="M19 21V10.85"></path><path d="M9 21v-4a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v4"></path></svg>'

# --- 2. DATA PERSISTENCE ---
DB_FILE = "facility_data_v4.json"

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
if 'proj_count' not in st.session_state: st.session_state.proj_count = 1
if 'maint_count' not in st.session_state: st.session_state.maint_count = 1

def inc_proj(): st.session_state.proj_count += 1
def inc_maint(): st.session_state.maint_count += 1

# --- 4. NAVIGATION ---
st.sidebar.title("🛡️ FSMS Pro v4")
nav = st.sidebar.radio("Navigation", ["Dashboard", "Data Entry", "Daily Reports", "Weekly Analytics"])
sel_date = st.sidebar.date_input("Report Date", datetime.now())
all_sites = ["Buruburu", "Kenya Kids", "KAG HQ", "KK Towers"]

if nav == "Dashboard":
    st.markdown('<div class="landing-header"><h1>FSMS PRO v4</h1><p>Professional Operations & Security Dashboard</p></div>', unsafe_allow_html=True)
    st.info("👈 Select 'Data Entry' in the sidebar to begin logging operational details.")

elif nav == "Data Entry":
    st.markdown("## Operational Data Entry")
    t1, t2, t3, t4 = st.tabs(["📍 Site Operations", "🔒 Security", "⚠️ Risks", "👥 Personnel"])

    with t1:
        site = st.selectbox("Operational Site", all_sites)
        
        st.markdown("### 🏢 Site Condition")
        site_cond = st.text_area("Site Condition Description", placeholder="Enter a detailed description of the facility state...")

        # Dynamic Maintenance Section
        st.divider()
        st.markdown("### 🛠️ Maintenance Tasks")
        maint_list = []
        for j in range(st.session_state.maint_count):
            with st.container():
                st.markdown(f"<div class='entry-container'><strong>Maintenance Record #{j+1}</strong>", unsafe_allow_html=True)
                mc1, mc2, mc3 = st.columns([2, 1, 1])
                with mc1: m_nature = st.text_input("Nature of Work", key=f"m_nature_{j}")
                with mc2: m_tech = st.text_input("Technician", key=f"m_tech_{j}")
                with mc3: m_cost = st.number_input("Cost (Ksh)", min_value=0, key=f"m_cost_{j}")
                
                mc4, mc5 = st.columns(2)
                with mc4: m_quarter = st.text_input("Quarter (e.g. Q1 2026)", key=f"m_q_{j}")
                with mc5: m_file = st.file_uploader("📎 Maintenance Attachment", key=f"m_file_{j}")
                
                maint_list.append({
                    "Nature": m_nature, "Technician": m_tech, "Cost": m_cost,
                    "Quarter": m_quarter, "Attachment": m_file.name if m_file else None
                })
                st.markdown("</div>", unsafe_allow_html=True)
        st.button("➕ Add Maintenance Task", on_click=inc_maint)

        # Dynamic Project Section
        st.divider()
        st.markdown("### 🏗️ Projects")
        proj_list = []
        for i in range(st.session_state.proj_count):
            with st.container():
                st.markdown(f"<div class='entry-container'><strong>Project Record #{i+1}</strong>", unsafe_allow_html=True)
                pc1, pc2, pc3 = st.columns([2, 1, 1])
                with pc1: p_name = st.text_input("Project Name", key=f"p_name_{i}")
                with pc2: p_status = st.selectbox("Status", ["", "New", "Ongoing", "Completed"], key=f"p_stat_{i}")
                with pc3: p_budget = st.number_input("Budget (Ksh)", min_value=0, key=f"p_bud_{i}")
                
                pc4, pc5 = st.columns(2)
                with pc4: p_quarter = st.text_input("Quarter (e.g. Q1 2026)", key=f"p_q_{i}")
                with pc5: p_file = st.file_uploader("📎 Project Attachment", key=f"p_file_{i}")
                
                proj_list.append({
                    "Name": p_name, "Status": p_status, "Budget": p_budget,
                    "Quarter": p_quarter, "Attachment": p_file.name if p_file else None
                })
                st.markdown("</div>", unsafe_allow_html=True)
        st.button("➕ Add Project Record", on_click=inc_proj)

        # Kenya Kids Specifics
        kenya_kids_data = {}
        if site == "Kenya Kids":
            st.divider()
            st.markdown("### 🧒 Children Management")
            ck1, ck2 = st.columns(2)
            with ck1:
                c_name = st.text_input("Child Name")
                c_dob = st.date_input("Date of Birth", min_value=datetime(1990, 1, 1))
            with ck2:
                c_class = st.text_input("Class")
                c_desc = st.text_area("Description")
            st.markdown("### 📜 Government Returns")
            g_returns = st.text_area("Monthly Returns Space")
            st.markdown("### 🚌 Bus Management")
            bk1, bk2 = st.columns(2)
            with bk1:
                b_maint = st.text_input("Bus Maintenance")
                b_hire = st.text_input("Bus Hire Details")
            with bk2:
                b_driver = st.text_input("Driver Name")
                b_desc = st.text_area("Trip Description")
            kenya_kids_data = {
                "Children": {"Name": c_name, "DOB": str(c_dob), "Class": c_class, "Desc": c_desc},
                "GovtReturns": g_returns,
                "Bus": {"Maintenance": b_maint, "Hire": b_hire, "Driver": b_driver, "Desc": b_desc}
            }

        # KK Towers Tenancy
        tenancy_data = {}
        if site == "KK Towers":
            st.divider()
            st.markdown("### 🏢 KK Towers Tenancy")
            tk1, tk2 = st.columns(2)
            with tk1:
                t_unit = st.text_input("Unit #")
                t_tenant = st.text_input("Tenant Name")
            with tk2:
                t_action = st.selectbox("Action", ["", "Move-in", "Vacate", "Renovation"])
                t_cost = st.number_input("Refund/Renovation Cost", min_value=0)
            tenancy_data = {"Unit": t_unit, "Tenant": t_tenant, "Action": t_action, "Cost": t_cost}

        if st.button(f"🚀 Submit All {site} Data"):
            site_payload = {
                "SiteCondition": site_cond,
                "MaintenanceTasks": maint_list,
                "Projects": proj_list,
                "KenyaKids": kenya_kids_data if site == "Kenya Kids" else None,
                "Tenancy": tenancy_data if site == "KK Towers" else None
            }
            if save_to_db(sel_date, "Sites", site, site_payload):
                st.success(f"Data successfully saved for {site}.")
                st.session_state.proj_count = 1
                st.session_state.maint_count = 1

    with t2:
        st.markdown("### 🔒 Security Management")
        s_occ = st.text_area("Daily Occurrences")
        s_inc = st.text_area("Incident Log")
        if st.button("Archive Security Log"):
            save_to_db(sel_date, "Admin", "Security", {"Occurrences": s_occ, "Incidents": s_inc})

    with t3:
        st.markdown("### ⚠️ Emerging Risks")
        r_id = st.text_area("Risk Assessment")
        r_ins = st.text_area("Inspections Log")
        if st.button("Save Risk Data"):
            save_to_db(sel_date, "Admin", "Risks", {"ID": r_id, "Inspection": r_ins})

    with t4:
        st.markdown("### 👥 Personnel Tracking")
        p_cat = st.radio("Staff Category", ["Permanent", "Casual"], horizontal=True)
        p_site = st.selectbox("Deployment Site", all_sites)
        p_name = st.text_input("Full Name")
        p_duty = st.text_input("Assigned Duty")
        p_pay = st.number_input("Payment (for Casual)", min_value=0)
        if st.button("Log Personnel Deployment"):
            save_to_db(sel_date, "Personnel", p_cat, {"Name": p_name, "Site": p_site, "Duty": p_duty, "Pay": p_pay})

elif nav == "Daily Reports":
    st.markdown(f"## Daily Report: {sel_date.strftime('%d %b %Y')}")
    db = load_db()
    day_key = sel_date.strftime("%Y-%m-%d")
    if day_key in db:
        for cat, sites in db[day_key].items():
            st.subheader(cat)
            for site, entries in sites.items():
                for entry in entries:
                    with st.container():
                        st.markdown(f"<div class='report-card'><strong>{site}</strong> <small style='float:right;'>{entry.get('_timestamp')}</small>", unsafe_allow_html=True)
                        for sec, val in entry.items():
                            if sec != "_timestamp":
                                if isinstance(val, list):
                                    st.write(f"**{sec}**")
                                    for idx, item in enumerate(val):
                                        st.write(f"*Record {idx+1}:* {item}")
                                elif isinstance(val, dict):
                                    st.write(f"**{sec}**")
                                    for k, v in val.items(): st.write(f"- {k}: {v}")
                                else: st.write(f"**{sec}:** {val}")
                        st.markdown("</div>", unsafe_allow_html=True)
    else: st.warning("No data found for this date.")

elif nav == "Weekly Analytics":
    st.markdown("## Weekly Overview")
    st.button("Export CSV Summary")
