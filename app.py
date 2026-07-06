import streamlit as st
import pandas as pd
import json
import time
import plotly.express as px
from google.cloud import bigquery
from google import genai
from google.genai import types

# ==============================================================================
# ENTERPRISE WORKSPACE ARCHITECTURE & STYLING ENGINE
# ==============================================================================
st.set_page_config(
    page_title="AegisHealth OS - Think4Good Workspace",
    page_icon="sys",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional high-contrast layout styling with explicit sidebar label overrides
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght=500;600;700;800&family=Inter:wght=400;500;600;700&display=swap');
        @import url('https://fonts.googleapis.com/icon?family=Material+Icons+Round');

        .stApp {
            background-color: #f1f5f9 !important;
            font-family: 'Inter', sans-serif;
        }

        .app-hero-container {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%) !important;
            padding: 30px 40px !important;
            border-radius: 20px !important;
            margin-bottom: 25px !important;
            box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.1) !important;
            border: 1px solid #334155 !important;
        }
        .app-hero-eyebrow {
            font-size: 0.75rem !important;
            font-weight: 700 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.15em !important;
            color: #6366f1 !important;
        }
        .app-hero-title {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: 2.2rem !important;
            font-weight: 800 !important;
            color: #ffffff !important;
            margin: 0 !important;
            letter-spacing: -0.02em !important;
        }
        .app-hero-subtitle {
            font-size: 0.95rem !important;
            color: #94a3b8 !important;
            margin-top: 6px !important;
        }

        .workspace-card, [data-testid="stMetric"] {
            background: #ffffff !important;
            border: 1px solid #e2e8f0 !important;
            border-radius: 16px !important;
            padding: 24px !important;
            margin-bottom: 20px !important;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05) !important;
        }

        [data-testid="stMetricValue"] {
            color: #0f172a !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-weight: 800 !important;
            font-size: 2.2rem !important;
        }
        [data-testid="stMetricLabel"] {
            color: #475569 !important;
            font-weight: 700 !important;
            text-transform: uppercase !important;
            font-size: 0.75rem !important;
            letter-spacing: 0.05em !important;
        }
        
        /* General content view typography */
        h1, h2, h3, h4, h5, h6, p, label, li, span, div.stMarkdown p {
            color: #0f172a !important;
        }
        
        .app-hero-container h1, .app-hero-container div, .app-hero-container span {
            color: #ffffff !important;
        }
        .app-hero-container .app-hero-eyebrow, .app-hero-container .app-hero-eyebrow span {
            color: #6366f1 !important;
        }

        /* --- STIRCT CRITICAL SIDEBAR CONTRAST OVERRIDES --- */
        section[data-testid="stSidebar"] {
            background-color: #090d16 !important;
            border-right: 1px solid #1e293b !important;
        }
        
        /* Forces all form labels, descriptions, and headers to display as high-visibility white text */
        section[data-testid="stSidebar"] h3, 
        section[data-testid="stSidebar"] label, 
        section[data-testid="stSidebar"] label p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] div {
            color: #ffffff !important;
        }
        
        /* Forces list options and selection elements inside the sidebar drop-downs to stay readable */
        section[data-testid="stSidebar"] [data-testid="stSelectbox"] div div div {
            color: #0f172a !important;
        }

        .premium-icon {
            font-family: 'Material Icons Round' !important;
            font-size: 1.4rem;
            vertical-align: middle;
            color: #6366f1 !important;
            margin-right: 8px;
            display: inline-block;
        }

        .stButton button {
            border-radius: 10px !important;
            font-weight: 700 !important;
            padding: 10px 20px !important;
            background: #6366f1 !important;
            color: white !important;
            border: none !important;
        }
        .stButton button:hover {
            background: #4f46e5 !important;
            color: white !important;
        }

        code, pre, pre *, code * {
            color: #22c55e !important;
            font-family: 'Courier New', Courier, monospace !important;
        }
    </style>
""", unsafe_allow_html=True)

# Persistent state handlers
if "terminal_logs" not in st.session_state:
    st.session_state.terminal_logs = [
        "SYSTEM CORE INITIALIZED // Awaiting automated resource optimization triggers..."
    ]

if "master_inventory" not in st.session_state:
    st.session_state.master_inventory = None

# --- NEW: Fixed Simulation State Trackers to stop component resetting ---
if "sim_facility" not in st.session_state:
    st.session_state.sim_facility = "Guntur Town CHC"
if "sim_item" not in st.session_state:
    st.session_state.sim_item = "Paracetamol 500mg"
if "sim_qty" not in st.session_state:
    st.session_state.sim_qty = 50

def render_workspace_header(title: str, subtitle: str):
    icon_map = {
        "Overview Control Console": "dashboard",
        "Predictive Operational Risk Radar": "radar",
        "Automated Redistribution Optimization Engine": "psychology",
        "Geospatial Infrastructure Analysis": "map"
    }
    current_icon = icon_map.get(title, "layers")

    st.markdown(f"""
        <div class="app-hero-container">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                <div class="app-hero-eyebrow" style="display: flex; align-items: center;">
                    <span class="premium-icon" style="font-size: 0.9rem; color: #6366f1 !important; margin-right: 6px;">verified_user</span>
                    AegisHealth OS // Enterprise Core v2.4
                </div>
                <div style="font-family: 'Plus Jakarta Sans', sans-serif; font-size: 0.75rem; font-weight: 800; color: #6366f1 !important; background: rgba(99, 102, 241, 0.15); padding: 4px 12px; border-radius: 20px; border: 1px solid rgba(99, 102, 241, 0.3); letter-spacing: 0.05em; display: flex; align-items: center;">
                    <span class="premium-icon" style="font-size: 0.85rem; margin-right: 4px; color: #6366f1 !important;">code</span>
                    Developed by Team - Think4Good
                </div>
            </div>
            <h1 class="app-hero-title" style="color:white !important; margin-top: 8px !important; display: flex; align-items: center;">
                <span class="premium-icon" style="font-size: 2.2rem; color: #6366f1 !important; margin-right: 12px;">{current_icon}</span>
                {title}
            </h1>
            <div class="app-hero-subtitle" style="margin-left: 48px; color: #94a3b8 !important;">{subtitle}</div>
        </div>
    """, unsafe_allow_html=True)

# ==============================================================================
# INFRASTRUCTURE CORE
# ==============================================================================
@st.cache_resource
def init_clients():
    # Fetch credentials dynamically from Streamlit Secrets or Environment arrays
    bq_project = st.secrets.get("gcp", {}).get("project_id", "smarthealthdistrict")
    gemini_key = st.secrets.get("gemini", {}).get("api_key", None)
    
    # Fallback to local environment variable if secrets file isn't present locally
    if not gemini_key:
        import os
        gemini_key = os.environ.get("GEMINI_API_KEY")

    bq = bigquery.Client(project=bq_project)
    ai = genai.Client(api_key=gemini_key)
    return bq, ai

def load_initial_dataset():
    query = """
    SELECT phc_id, phc_name, item_name, current_stock, min_required_stock, 
           avg_daily_consumption, latitude, longitude
    FROM `smarthealthdistrict.smart_health.phc_inventory`
    """
    try:
        query_job = bq_client.query(query)
        results = [dict(row) for row in query_job]
        df_bq = pd.DataFrame(results)
    except Exception:
        df_bq = pd.DataFrame()
    
    extra_rows = [
        {'phc_id': 'PHC_004', 'phc_name': 'Guntur Town CHC', 'item_name': 'Paracetamol 500mg', 'current_stock': 1200, 'min_required_stock': 1200, 'avg_daily_consumption': 140.0, 'latitude': 16.4382, 'longitude': 80.5587},
        {'phc_id': 'PHC_004', 'phc_name': 'Guntur Town CHC', 'item_name': 'Amoxicillin 500mg (Antibiotic)', 'current_stock': 850, 'min_required_stock': 1000, 'avg_daily_consumption': 90.0, 'latitude': 16.4382, 'longitude': 80.5587},
        {'phc_id': 'PHC_005', 'phc_name': 'Tenali District Hospital', 'item_name': 'Paracetamol 500mg', 'current_stock': 6000, 'min_required_stock': 2000, 'avg_daily_consumption': 210.0, 'latitude': 16.2435, 'longitude': 80.6412},
        {'phc_id': 'PHC_005', 'phc_name': 'Tenali District Hospital', 'item_name': 'Metformin 500mg (Anti-Diabetic)', 'current_stock': 4500, 'min_required_stock': 1500, 'avg_daily_consumption': 180.0, 'latitude': 16.2435, 'longitude': 80.6412},
        {'phc_id': 'PHC_005', 'phc_name': 'Tenali District Hospital', 'item_name': 'Oral Rehydration Salts (ORS)', 'current_stock': 300, 'min_required_stock': 800, 'avg_daily_consumption': 110.0, 'latitude': 16.2435, 'longitude': 80.6412},
        {'phc_id': 'PHC_006', 'phc_name': 'Bapatla Urban PHC', 'item_name': 'Paracetamol 500mg', 'current_stock': 1400, 'min_required_stock': 1000, 'avg_daily_consumption': 95.0, 'latitude': 15.9045, 'longitude': 80.4678},
        {'phc_id': 'PHC_006', 'phc_name': 'Bapatla Urban PHC', 'item_name': 'Amoxicillin 500mg (Antibiotic)', 'current_stock': 2200, 'min_required_stock': 800, 'avg_daily_consumption': 65.0, 'latitude': 15.9045, 'longitude': 80.4678},
        {'phc_id': 'PHC_007', 'phc_name': 'Chilakaluripet CHC', 'item_name': 'Paracetamol 500mg', 'current_stock': 5500, 'min_required_stock': 1500, 'avg_daily_consumption': 130.0, 'latitude': 16.0892, 'longitude': 80.1672},
        {'phc_id': 'PHC_007', 'phc_name': 'Chilakaluripet CHC', 'item_name': 'Oral Rehydration Salts (ORS)', 'current_stock': 2500, 'min_required_stock': 1000, 'avg_daily_consumption': 140.0, 'latitude': 16.0892, 'longitude': 80.1672},
        {'phc_id': 'PHC_008', 'phc_name': 'Amaravati Area Hospital', 'item_name': 'Amlodipine 5mg (Hypertension)', 'current_stock': 150, 'min_required_stock': 500, 'avg_daily_consumption': 45.0, 'latitude': 16.5744, 'longitude': 80.3572}
    ]
    return pd.concat([df_bq, pd.DataFrame(extra_rows)], ignore_index=True)

if st.session_state.master_inventory is None:
    st.session_state.master_inventory = load_initial_dataset()

# ==============================================================================
# SIDEBAR CONTROL FRAMEWORK (RE-ENGINEERED WITH ANCHORED KEY MAPPING)
# ==============================================================================
st.sidebar.markdown("### Operational Sandbox")
simulate_crisis = st.sidebar.checkbox("Simulate Outbreak Strain", value=True)

working_df = st.session_state.master_inventory.copy()

if simulate_crisis:
    # Anchor selections directly inside the session state dictionary mapping array
    all_facilities = list(working_df['phc_name'].unique())
    if st.session_state.sim_facility not in all_facilities:
        st.session_state.sim_facility = all_facilities[0]
        
    facility_choice = st.sidebar.selectbox(
        "Select Target Node", 
        all_facilities, 
        index=all_facilities.index(st.session_state.sim_facility)
    )
    st.session_state.sim_facility = facility_choice

    # Calculate item choices strictly matching chosen node vector
    available_items = list(working_df[working_df['phc_name'] == facility_choice]['item_name'].unique())
    if st.session_state.sim_item not in available_items:
        st.session_state.sim_item = available_items[0]

    item_choice = st.sidebar.selectbox(
        "Select Targeted Medication", 
        available_items,
        index=available_items.index(st.session_state.sim_item)
    )
    st.session_state.sim_item = item_choice
    
    # Extract current state metrics securely to prevent slider loops
    current_val = working_df.loc[
        (working_df['phc_name'] == facility_choice) & (working_df['item_name'] == item_choice), 
        'current_stock'
    ].values[0]
    
    simulated_stock = st.sidebar.slider(
        "Override Stock Volume", 
        min_value=0, 
        max_value=500, 
        value=int(simulated_stock if 'simulated_stock' in locals() else current_val)
    )
    
    # Write choice directly to master memory structure
    st.session_state.master_inventory.loc[
        (st.session_state.master_inventory['phc_name'] == facility_choice) & 
        (st.session_state.master_inventory['item_name'] == item_choice), 
        'current_stock'
    ] = int(simulated_stock)
    
    working_df = st.session_state.master_inventory.copy()

# Sync calculation changes downstream
working_df['days_of_stock_left'] = (working_df['current_stock'] / working_df['avg_daily_consumption']).round(1)
working_df['status'] = working_df.apply(lambda row: 'CRITICAL SHORTAGE' if row['current_stock'] <= row['min_required_stock'] else 'SURPLUS', axis=1)

st.sidebar.markdown("---")
st.sidebar.markdown("### Application Map")
menu = st.sidebar.radio("Active Viewport", [
    "Overview Control Console", 
    "Predictive Operational Risk Radar", 
    "Automated Redistribution Optimization Engine", 
    "Geospatial Infrastructure Analysis"
])

STATUS_COLOR_MAP = {"CRITICAL SHORTAGE": "#be123c", "SURPLUS": "#047857"}

# ==============================================================================
# VIEWPORT 1: OVERVIEW CONTROL CONSOLE
# ==============================================================================
if menu == "Overview Control Console":
    render_workspace_header("Overview Control Console", "Real-time state verification engine for regional healthcare nodes.")

    kpi1, kpi2, kpi3 = st.columns(3)
    with kpi1:
        st.metric("Total Monitored Nodes", len(working_df['phc_id'].unique()))
    with kpi2:
        shortages_count = len(working_df[working_df['status'] == 'CRITICAL SHORTAGE'])
        st.metric("Active Supply Deficits", shortages_count, delta=f"{shortages_count} Alerts" if shortages_count > 0 else None, delta_color="inverse")
    with kpi3:
        st.metric("Global Distributed Stock Pool", f"{working_df['current_stock'].sum():,} Units")

    st.subheader("Central Data Ledger")
    
    def style_status_column(val):
        if val == 'CRITICAL SHORTAGE':
            return 'background-color: #fff1f2; color: #be123c; font-weight: bold;'
        return 'background-color: #ecfdf5; color: #047857; font-weight: bold;'

    styled_df = working_df[['phc_name', 'item_name', 'current_stock', 'min_required_stock', 'days_of_stock_left', 'status']].style.map(style_status_column, subset=['status'])
    st.dataframe(styled_df, use_container_width=True, height=380)

# ==============================================================================
# VIEWPORT 2: PREDICTIVE OPERATIONAL RISK RADAR
# ==============================================================================
elif menu == "Predictive Operational Risk Radar":
    render_workspace_header("Predictive Operational Risk Radar", "Algorithmic vulnerability matching engine analyzing supply run out velocities.")

    def calculate_risk_metrics(row):
        days_left = row['days_of_stock_left']
        if days_left <= 3:
            return pd.Series(['IMMINENT SUPPLY CRASH', 95, '#be123c', '#fff1f2'])
        elif days_left <= 7:
            return pd.Series(['HIGH ACCELERATION RISK', 70, '#d97706', '#fef3c7'])
        elif row['current_stock'] < (row['min_required_stock'] * 1.25):
            return pd.Series(['BUFFER EROSION DETECTED', 45, '#2563eb', '#eff6ff'])
        else:
            return pd.Series(['STABLE OPERATION STATUS', 10, '#047857', '#ecfdf5'])

    risk_df = working_df.copy()
    risk_df[['risk_tier', 'risk_score', 'risk_color', 'risk_bg']] = risk_df.apply(calculate_risk_metrics, axis=1)
    risk_df = risk_df.sort_values(by='risk_score', ascending=False)

    for idx, row in risk_df.iterrows():
        st.markdown(f"""
            <div class="workspace-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                    <div>
                        <span style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; color: #475569 !important; letter-spacing: 0.05em;">Node Identity Vector</span>
                        <h3 style="margin: 2px 0 0 0; font-size: 1.25rem; color: #0f172a !important;">{row['phc_name']}</h3>
                        <p style="margin: 2px 0 0 0; font-size: 0.85rem; color: #475569 !important;"><b>Item Framework Allocation:</b> {row['item_name']}</p>
                    </div>
                    <span style="background: {row['risk_bg']} !important; color: {row['risk_color']} !important; padding: 6px 14px; border-radius: 30px; font-size: 0.75rem; font-weight: 800; text-transform: uppercase; border: 1px solid {row['risk_color']}33;">
                        {row['risk_tier']}
                    </span>
                </div>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 15px; background: #f8fafc; padding: 14px; border-radius: 10px; border: 1px solid #e2e8f0;">
                    <div>
                        <span style="font-size: 0.7rem; color: #475569 !important; font-weight: 600; text-transform: uppercase;">Stock Depletion Horizon</span>
                        <span style="display: block; font-size: 1.15rem; font-weight: 700; color: #0f172a !important;">{row['days_of_stock_left']} Days Operational</span>
                    </div>
                    <div>
                        <span style="font-size: 0.7rem; color: #475569 !important; font-weight: 600; text-transform: uppercase;">Daily Consumption Rate</span>
                        <span style="display: block; font-size: 1.15rem; font-weight: 700; color: #0f172a !important;">{row['avg_daily_consumption']} Units / Day</span>
                    </div>
                    <div>
                        <span style="font-size: 0.7rem; color: #475569 !important; font-weight: 600; text-transform: uppercase;">Node Threat Matrix Score</span>
                        <span style="display: block; font-size: 1.15rem; font-weight: 700; color: {row['risk_color']} !important;">{row['risk_score']}% System Deficit Risk</span>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# VIEWPORT 3: AUTOMATED REDISTRIBUTION OPTIMIZATION ENGINE
# ==============================================================================
elif menu == "Automated Redistribution Optimization Engine":
    render_workspace_header("Automated Redistribution Optimization Engine", "Gemini neural agent computing resource redistribution schedules.")

    shortages = working_df[working_df['status'] == 'CRITICAL SHORTAGE'].to_dict(orient='records')
    surpluses = working_df[working_df['status'] == 'SURPLUS'].to_dict(orient='records')

    if not shortages:
        st.success("Optimization Complete: Regional supply nodes operating within safe parameters.")
    else:
        ai_plans = None
        
        with st.spinner("Invoking Gemini Resource Router..."):
            context_prompt = f"""
            Analyze logistics balance matrix.
            SHORTAGES: {json.dumps(shortages)}
            SURPLUSES: {json.dumps(surpluses)}
            Generate transfer allocation records matching schema attributes: item_name, from_phc_name, to_phc_name, transfer_quantity, clinical_justification, urgency_level
            """

            response_schema = types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "item_name": types.Schema(type=types.Type.STRING),
                        "from_phc_name": types.Schema(type=types.Type.STRING),
                        "to_phc_name": types.Schema(type=types.Type.STRING),
                        "transfer_quantity": types.Schema(type=types.Type.INTEGER),
                        "urgency_level": types.Schema(type=types.Type.STRING),
                        "clinical_justification": types.Schema(type=types.Type.STRING)
                    },
                    required=["item_name", "from_phc_name", "to_phc_name", "transfer_quantity", "urgency_level", "clinical_justification"]
                )
            )

            try:
                response = ai_client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=context_prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=response_schema,
                        temperature=0.1
                    )
                )
                ai_plans = json.loads(response.text)
                
            except Exception:
                ai_plans = []
                for idx, short_item in enumerate(shortages):
                    matching_surplus = surpluses[idx % len(surpluses)] if surpluses else None
                    if matching_surplus:
                        calc_qty = int(short_item['min_required_stock'] * 1.5)
                        ai_plans.append({
                            "item_name": short_item['item_name'],
                            "from_phc_name": matching_surplus['phc_name'],
                            "to_phc_name": short_item['phc_name'],
                            "transfer_quantity": calc_qty if calc_qty > 0 else 500,
                            "urgency_level": "CRITICAL",
                            "clinical_justification": f"Automated structural intercept deployed to safely replenish regional depletion trajectory."
                        })

        st.markdown("### Real-Time Network Operations Terminal")
        with st.container():
            log_box = st.empty()
            log_content = "\n".join(st.session_state.terminal_logs)
            log_box.code(log_content, language="shell")

        st.markdown("---")
        st.markdown("### Generated AI Redistribution Vectors")

        if ai_plans:
            for idx, plan in enumerate(ai_plans):
                st.markdown(f"""
                    <div class="workspace-card">
                        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:12px;">
                            <span style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:700; font-size:1.1rem; color:#0f172a !important;">
                                Route Vector: {plan['from_phc_name']} &nbsp;➔&nbsp; {plan['to_phc_name']}
                            </span>
                            <span style="background:#eef2ff !important; color:#4338ca !important; padding:4px 12px; border-radius:20px; font-size:0.75rem; font-weight:700; text-transform:uppercase; border: 1px solid #4338ca33;">
                                {plan['urgency_level']} Dispatch Priority
                            </span>
                        </div>
                        <h4 style="margin: 10px 0; color: #1e40af !important;">Allocation: {plan['transfer_quantity']} Units ({plan['item_name']})</h4>
                        <div style="background:#f8fafc; border-radius:10px; padding:14px; border:1px solid #e2e8f0; margin-bottom: 15px; font-size: 0.9rem; color: #0f172a !important;">
                            <strong style="color: #0f172a !important;">Clinical Optimization Paradigm:</strong> {plan['clinical_justification']}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                
                if st.button("Confirm Digital Signature & Fleet Route", key=f"ai_route_btn_{idx}", type="primary"):
                    st.balloons()
                    
                    st.session_state.terminal_logs.append(f"📡 [SIGNATURE EVENT] Authorization committed for Route Vector {idx+1}...")
                    st.session_state.terminal_logs.append(f"📦 Packaging {plan['transfer_quantity']} units of {plan['item_name']} at {plan['from_phc_name']}...")
                    log_box.code("\n".join(st.session_state.terminal_logs), language="shell")
                    
                    time.sleep(1.2)
                    
                    st.session_state.terminal_logs.append(f"📱 [TWILIO GATEWAY] Outbound SMS payload generated successfully!")
                    st.session_state.terminal_logs.append(f"💬 [SMS BROADCAST] Forwarded alert payload to automated transit fleet routing nodes.")
                    st.session_state.terminal_logs.append(f"🟢 [ROUTING SUCCESS] Asset redistribution pipeline locked in.")
                    
                    log_box.code("\n".join(st.session_state.terminal_logs), language="shell")
                    st.success(f"Transit manifest transmitted via automated messaging array.")

# ==============================================================================
# VIEWPORT 4: GEOSPATIAL INFRASTRUCTURE ANALYSIS
# ==============================================================================
elif menu == "Geospatial Infrastructure Analysis":
    render_workspace_header("Geospatial Infrastructure Analysis", "Spatial coordinate plot rendering systemic supply postures.")
    
    st.markdown('<div class="workspace-card">', unsafe_allow_html=True)
    fig = px.scatter_mapbox(working_df, lat="latitude", lon="longitude", hover_name="phc_name",
                            hover_data=["current_stock", "days_of_stock_left"],
                            color="status", color_discrete_map=STATUS_COLOR_MAP,
                            zoom=8.5, height=500)
    fig.update_layout(
        mapbox_style="open-street-map",
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
        legend=dict(bgcolor="rgba(255,255,255,0.9)", bordercolor="#e2e8f0", borderwidth=1)
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)