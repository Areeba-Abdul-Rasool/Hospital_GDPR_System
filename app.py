import streamlit as st
from modules.auth import login
from modules.db import add_patient, fetch_patients, update_patient, delete_patient, get_patient_by_id
from modules.anonymize import anonymize_patient
from modules.logs import log_action
import sqlite3
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="GDPR Hospital Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Import modern font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 0;
        min-height: 100vh;
    }
    
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 100%;
    }
    
    .login-container {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 80vh;
    }
    
    .login-box {
        background: white;
        padding: 3rem;
        border-radius: 24px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        width: 100%;
        max-width: 420px;
        backdrop-filter: blur(10px);
    }
    
    .login-title {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .dashboard-content {
        background: #f8f9fa;
        border-radius: 24px;
        padding: 2rem;
        margin: 1rem 0;
    }
    
    .dashboard-header {
        background: white;
        border-radius: 16px;
        padding: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
    }
    
    .dashboard-title {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    
   .metric-card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 24px rgba(0,0,0,0.12);
    }
    
    .section-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #2d3748;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    .stButton>button:hover {
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
        transform: translateY(-2px);
    }
    
    .stTextInput>div>div>input {
        border-radius: 12px;
        border: 2px solid #e2e8f0;
        padding: 0.75rem 1rem;
        font-size: 1rem;
        transition: border-color 0.3s;
    }
    
    .stTextInput>div>div>input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    .stTextInput>label {
        color: #2d3748 !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: white;
    }
    
    [data-testid="stSidebar"] .stRadio>label {
        color: white;
        font-weight: 500;
    }
    
    .dataframe {
        border-radius: 12px;
        overflow: hidden;
    }
    
    .stSuccess, .stError {
        border-radius: 12px;
        padding: 1rem;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    .stForm {
        background: white;
        padding: 2rem;
        border-radius: 16px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
    }
</style>
""", unsafe_allow_html=True)

if "login_status" not in st.session_state:
    st.session_state.login_status = False
if "user" not in st.session_state:
    st.session_state.user = None

# --- Database ---
conn = sqlite3.connect("database.db")
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY AUTOINCREMENT, 
    username TEXT UNIQUE, 
    password TEXT, 
    role TEXT
)''')
c.execute('''CREATE TABLE IF NOT EXISTS patients(
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT, 
    name TEXT, 
    contact TEXT, 
    diagnosis TEXT, 
    anonymized_name TEXT, 
    anonymized_contact TEXT, 
    date_added TEXT
)''')
c.execute('''CREATE TABLE IF NOT EXISTS logs(
    log_id INTEGER PRIMARY KEY AUTOINCREMENT, 
    user_id INTEGER, 
    role TEXT, 
    action TEXT, 
    timestamp TEXT, 
    details TEXT
)''')

default_users = [
    ('admin', 'admin4821', 'admin'),
    ('doctor', 'doc4821', 'doctor'),
    ('receptionist', 'rec4821', 'receptionist')
]

for username, password, role in default_users:
    try:
        c.execute("INSERT INTO users (username,password,role) VALUES (?, ?, ?)", 
                 (username, password, role))
    except sqlite3.IntegrityError:
        pass

conn.commit()
conn.close()

# --- LOGIN PAGE ---
if not st.session_state.login_status:
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        
        st.markdown("<h1 class='login-title'>Hospital Login</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #718096; margin-bottom: 2rem;'>Sign in to access the GDPR-compliant dashboard</p>", unsafe_allow_html=True)
        
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        with col_btn2:
            if st.button("Login", use_container_width=True):
                user = login(username, password)
                if user:
                    st.session_state.login_status = True
                    st.session_state.user = user
                    st.success(f"Welcome back!")
                    st.rerun()
                else:
                    st.error("Invalid credentials. Please try again.")
        
    
    st.stop()

# --- DASHBOARD ---
if st.session_state.login_status and st.session_state.user:
    user_id = st.session_state.user["user_id"]
    role = st.session_state.user["role"]
    username = st.session_state.user.get("username", "User")

    with st.sidebar:
        st.markdown(f"## {username}")
        st.markdown(f"**Role:** {role.title()}")
        st.markdown("---")
        
        if role == "admin":
            page = st.radio("📍 Navigate", ["Dashboard", "Add Patient", "Backup & Export"], label_visibility="collapsed")
        elif role == "doctor":
            page = st.radio("📍 Navigate", ["Dashboard"], label_visibility="collapsed")
        elif role == "receptionist":
            page = st.radio("📍 Navigate", ["Add Patient", "Manage Patients"], label_visibility="collapsed")
        else:
            page = "Dashboard"
        
        st.markdown("---")
        current_time = datetime.now().strftime('%b %d, %Y\n%I:%M %p')
        st.markdown(f"**Last Sync**\n\n{current_time}")
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.login_status = False
            st.session_state.user = None
            st.rerun()

    st.markdown("""
    <div class='dashboard-header'>
        <h1 class='dashboard-title'>GDPR Hospital Dashboard</h1>
        <p style='color: #718096; font-size: 1.1rem; margin: 0.5rem 0 0 0;'>
            Secure patient data management system
        </p>
    </div>
    """, unsafe_allow_html=True)

    if page == "Dashboard":
        if role == "receptionist":
            st.warning("Access Denied: Receptionists cannot view sensitive patient data.")
            st.stop()
        
        patients_df = fetch_patients()
        conn = sqlite3.connect("database.db")
        logs_df = pd.read_sql("SELECT * FROM logs", conn)
        total_users = pd.read_sql("SELECT COUNT(*) as count FROM users", conn).iloc[0]['count']
        conn.close()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
            <div class='metric-card'>
                <div style='font-size: 2rem; font-weight: 700; color: #667eea;'>{}</div>
                <div style='color: #718096; font-weight: 500;'>Total Patients</div>
            </div>
            """.format(len(patients_df)), unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class='metric-card'>
                <div style='font-size: 2rem; font-weight: 700; color: #764ba2;'>{}</div>
                <div style='color: #718096; font-weight: 500;'>Total Actions</div>
            </div>
            """.format(len(logs_df)), unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class='metric-card'>
                <div style='font-size: 2rem; font-weight: 700; color: #667eea;'>{}</div>
                <div style='color: #718096; font-weight: 500;'>Active Users</div>
            </div>
            """.format(total_users), unsafe_allow_html=True)
        
        with col4:
            st.markdown("""
            <div class='metric-card'>
                <div style='font-size: 2rem; font-weight: 700; color: #764ba2;'>100%</div>
                <div style='color: #718096; font-weight: 500;'>GDPR Compliant</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("<h2 class='section-header'>Patient Records</h2>", unsafe_allow_html=True)
        
        if role == "doctor":
            patients_df["name"] = patients_df["anonymized_name"]
            patients_df["contact"] = patients_df["anonymized_contact"]
            st.info("Doctor View: Displaying anonymized patient data only (GDPR compliant)")
        
        elif role == "admin":
            st.info("Admin View: Full access to raw patient data")
        
        display_cols = ["patient_id", "name", "contact", "diagnosis", "date_added"]
        available_cols = [col for col in display_cols if col in patients_df.columns]
        st.dataframe(patients_df[available_cols], use_container_width=True, height=400)
        
        if role == "admin":
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_left, col_right = st.columns(2)
            
            with col_left:
                st.markdown("<h2 class='section-header'>Audit Logs</h2>", unsafe_allow_html=True)
                if not logs_df.empty:
                    st.dataframe(logs_df, use_container_width=True, height=350)
                else:
                    st.info("No audit logs available yet.")
            
            with col_right:
                st.markdown("<h2 class='section-header'>User Activity</h2>", unsafe_allow_html=True)
                if not logs_df.empty:
                    logs_df['date'] = logs_df['timestamp'].str[:10]
                    actions_per_day = logs_df.groupby('date').size()
                    
                    fig, ax = plt.subplots(figsize=(8, 4))
                    actions_per_day.plot(kind='bar', ax=ax, color='#667eea')
                    ax.set_xlabel("Date", fontsize=12, fontweight='bold')
                    ax.set_ylabel("Actions", fontsize=12, fontweight='bold')
                    ax.set_title("Daily Activity", fontsize=14, fontweight='bold')
                    plt.xticks(rotation=45, ha='right')
                    plt.tight_layout()
                    st.pyplot(fig)
                else:
                    st.info("No activity data to display yet.")

    elif page == "Add Patient":
        st.markdown("<h2 class='section-header'>Add New Patient</h2>", unsafe_allow_html=True)
        
        with st.form("add_patient_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Full Name", placeholder="Areeba Abdul")
                contact = st.text_input("Contact Number", placeholder="+92-3357698765")
            
            with col2:
                diagnosis = st.text_input("Diagnosis", placeholder="Enter diagnosis")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_submit1, col_submit2, col_submit3 = st.columns([2, 1, 2])
            with col_submit2:
                submitted = st.form_submit_button("Add Patient", use_container_width=True)
            
            if submitted:
                if name and contact and diagnosis:
                    anon_name, anon_contact = anonymize_patient(name, contact)
                    add_patient(name, contact, diagnosis, anon_name, anon_contact)
                    log_action(user_id, role, "add", f"Added patient {name}")
                    st.success(f" Patient {name} added and anonymized successfully!")
                else:
                    st.error(" Please fill in all fields.")

    elif page == "Manage Patients":
        if role != "receptionist":
            st.error("Access Denied: Only receptionists can access this page.")
            st.stop()
        
        st.markdown("<h2 class='section-header'>Manage Patient Records</h2>", unsafe_allow_html=True)
        
        patients_df = fetch_patients()
        
        if patients_df.empty:
            st.info("No patients found in the database.")
            st.stop()
        
        st.markdown("<h3 class='section-header'>All Patients</h3>", unsafe_allow_html=True)
        display_cols = ["patient_id", "name", "contact", "diagnosis", "date_added"]
        available_cols = [col for col in display_cols if col in patients_df.columns]
        st.dataframe(patients_df[available_cols], use_container_width=True, height=300)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("<h3 class='section-header'> Edit Patient</h3>", unsafe_allow_html=True)
            
            patient_ids = patients_df['patient_id'].tolist()
            selected_id_edit = st.selectbox("Select Patient ID to Edit", patient_ids, key="edit_select")
            
            if selected_id_edit:
                patient = get_patient_by_id(selected_id_edit)
                if patient:
                    with st.form("edit_patient_form"):
                        edit_name = st.text_input("Full Name", value=patient[1])
                        edit_contact = st.text_input("Contact Number", value=patient[2])
                        edit_diagnosis = st.text_input("Diagnosis", value=patient[3])
                        
                        if st.form_submit_button("Update Patient", use_container_width=True):
                            if edit_name and edit_contact and edit_diagnosis:
                                anon_name, anon_contact = anonymize_patient(edit_name, edit_contact)
                                update_patient(selected_id_edit, edit_name, edit_contact, edit_diagnosis, anon_name, anon_contact)
                                log_action(user_id, role, "edit", f"Updated patient ID {selected_id_edit}")
                                st.success(f" Patient {edit_name} updated successfully!")
                                st.rerun()
                            else:
                                st.error("Please fill in all fields.")
        
        with col2:
            st.markdown("<h3 class='section-header'>Delete Patient</h3>", unsafe_allow_html=True)
            
            selected_id_delete = st.selectbox("Select Patient ID to Delete", patient_ids, key="delete_select")
            
            if selected_id_delete:
                patient = get_patient_by_id(selected_id_delete)
                if patient:
                    st.markdown(f"""
                    <div style='background: #fff3cd; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;'>
                        <strong>Patient Details:</strong><br>
                        Name: {patient[1]}<br>
                        Contact: {patient[2]}<br>
                        Diagnosis: {patient[3]}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.warning("This action cannot be undone!")
                    
                    if st.button("Delete Patient", use_container_width=True, type="primary"):
                        delete_patient(selected_id_delete)
                        log_action(user_id, role, "delete", f"Deleted patient ID {selected_id_delete} ({patient[1]})")
                        st.success(f"Patient {patient[1]} deleted successfully!")
                        st.rerun()

    # --- Backup & Export Page ---
    elif page == "Backup & Export":
        # Only admin can access
        if role != "admin":
            st.error(" Access Denied: Only administrators can access backup and export features.")
            st.stop()
        
        st.markdown("<h2 class='section-header'>Backup & Export</h2>", unsafe_allow_html=True)
        
        st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.08);'>
            <p style='font-size: 1.1rem; color: #4a5568; margin-bottom: 1.5rem;'>
                Export patient records for backup or data portability compliance.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        patients_df = fetch_patients()
        
        col1, col3 = st.columns([1, 1])
        
        with col1:
            csv = patients_df.to_csv(index=False)
            st.download_button(
                " Download CSV",
                csv,
                "patients_backup.csv",
                "text/csv",
                use_container_width=True
            )
        

        st.markdown("<br><br>", unsafe_allow_html=True)
        
        st.markdown("<h3 class='section-header'>👁️ Data Preview</h3>", unsafe_allow_html=True)
        st.dataframe(patients_df, use_container_width=True, height=400)