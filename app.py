import streamlit as st
import sqlite3
import pandas as pd
import os
import re
import uuid
import hmac
from datetime import datetime

st.set_page_config(
    page_title="CivicPulse 360",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = "civicpulse.db"

# -------------------- DATABASE --------------------
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id TEXT PRIMARY KEY,
            description TEXT NOT NULL,
            area TEXT,
            category TEXT,
            department TEXT,
            priority TEXT,
            status TEXT,
            latitude REAL,
            longitude REAL,
            photo_name TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_complaint(record):
    conn = get_connection()
    conn.execute("""
        INSERT INTO complaints
        (id, description, area, category, department, priority, status,
         latitude, longitude, photo_name, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        record["id"], record["description"], record["area"],
        record["category"], record["department"], record["priority"],
        record["status"], record["latitude"], record["longitude"],
        record["photo_name"], record["created_at"]
    ))
    conn.commit()
    conn.close()

def get_complaints():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM complaints ORDER BY created_at DESC", conn
    )
    conn.close()
    return df

def update_status(complaint_id, status):
    conn = get_connection()
    conn.execute(
        "UPDATE complaints SET status = ? WHERE id = ?",
        (status, complaint_id)
    )
    conn.commit()
    conn.close()

# -------------------- CLASSIFICATION --------------------
KEYWORDS = {
    "Water": {
        "words": ["water", "leak", "pipe", "tap", "drinking", "supply", "contaminated"],
        "department": "Water Supply Department"
    },
    "Drainage": {
        "words": ["drain", "sewage", "overflow", "drainage", "manhole"],
        "department": "Drainage Department"
    },
    "Garbage": {
        "words": ["garbage", "waste", "dustbin", "trash", "litter", "collection"],
        "department": "Waste Management Department"
    },
    "Road": {
        "words": ["road", "pothole", "street", "footpath", "sidewalk"],
        "department": "Roads and Public Works Department"
    },
    "Streetlight": {
        "words": ["streetlight", "street light", "lamp", "light", "dark"],
        "department": "Electricity Department"
    },
    "Electricity": {
        "words": ["electricity", "power", "wire", "transformer", "current"],
        "department": "Electricity Department"
    },
    "Safety": {
        "words": ["unsafe", "accident", "danger", "signal", "traffic"],
        "department": "Public Safety Department"
    },
}

def classify_complaint(description):
    text = description.lower()
    for category, info in KEYWORDS.items():
        if any(word in text for word in info["words"]):
            return category, info["department"]
    return "General", "General Administration"

def detect_priority(description):
    text = description.lower()
    critical_words = [
        "contaminated", "drinking water", "fire", "electric shock",
        "fallen wire", "major accident", "collapse", "dangerous"
    ]
    high_words = [
        "overflow", "sewage", "burst pipe", "no water",
        "blocked drain", "large pothole", "exposed wire"
    ]
    if any(word in text for word in critical_words):
        return "Critical"
    if any(word in text for word in high_words):
        return "High"
    if any(word in text for word in ["pothole", "leak", "garbage", "broken", "not working"]):
        return "Medium"
    return "Low"

def make_complaint_id():
    return "CP360-" + uuid.uuid4().hex[:8].upper()

# -------------------- LANGUAGE TEXT --------------------
TRANSLATIONS = {
    "English": {
        "home": "Home", "report": "Report a Complaint", "track": "Track Complaint",
        "description": "Describe the issue", "area": "Area / Location",
        "submit": "Submit Complaint", "success": "Complaint submitted successfully!",
        "empty": "Please enter a complaint description.",
        "language": "Language", "theme": "Dark theme"
    },
    "ಕನ್ನಡ": {
        "home": "ಮುಖಪುಟ", "report": "ದೂರು ಸಲ್ಲಿಸಿ", "track": "ದೂರನ್ನು ಪರಿಶೀಲಿಸಿ",
        "description": "ಸಮಸ್ಯೆಯನ್ನು ವಿವರಿಸಿ", "area": "ಪ್ರದೇಶ / ಸ್ಥಳ",
        "submit": "ದೂರು ಸಲ್ಲಿಸಿ", "success": "ದೂರು ಯಶಸ್ವಿಯಾಗಿ ಸಲ್ಲಿಸಲಾಗಿದೆ!",
        "empty": "ದಯವಿಟ್ಟು ದೂರಿನ ವಿವರವನ್ನು ನಮೂದಿಸಿ.",
        "language": "ಭಾಷೆ", "theme": "ಡಾರ್ಕ್ ಥೀಮ್"
    },
    "தமிழ்": {
        "home": "முகப்பு", "report": "புகார் அளிக்கவும்", "track": "புகாரை கண்காணிக்கவும்",
        "description": "பிரச்சினையை விவரிக்கவும்", "area": "பகுதி / இடம்",
        "submit": "புகார் சமர்ப்பிக்கவும்", "success": "புகார் வெற்றிகரமாக சமர்ப்பிக்கப்பட்டது!",
        "empty": "புகார் விவரத்தை உள்ளிடவும்.", "language": "மொழி", "theme": "இருண்ட தீம்"
    },
    "हिन्दी": {
        "home": "होम", "report": "शिकायत दर्ज करें", "track": "शिकायत ट्रैक करें",
        "description": "समस्या का वर्णन करें", "area": "क्षेत्र / स्थान",
        "submit": "शिकायत जमा करें", "success": "शिकायत सफलतापूर्वक दर्ज हुई!",
        "empty": "कृपया शिकायत का विवरण लिखें।", "language": "भाषा", "theme": "डार्क थीम"
    },
    "मराठी": {
        "home": "मुख्यपृष्ठ", "report": "तक्रार नोंदवा", "track": "तक्रार तपासा",
        "description": "समस्येचे वर्णन करा", "area": "परिसर / ठिकाण",
        "submit": "तक्रार सबमिट करा", "success": "तक्रार यशस्वीरित्या नोंदवली!",
        "empty": "कृपया तक्रारीचे वर्णन लिहा.", "language": "भाषा", "theme": "डार्क थीम"
    },
}

def tr(key):
    language = st.session_state.get("language", "English")
    return TRANSLATIONS.get(language, TRANSLATIONS["English"]).get(
        key, TRANSLATIONS["English"].get(key, key)
    )

# -------------------- SESSION / STYLE --------------------
if "language" not in st.session_state:
    st.session_state.language = "English"
if "dark_theme" not in st.session_state:
    st.session_state.dark_theme = False

def apply_theme():
    if st.session_state.dark_theme:
        st.markdown("""
        <style>
        .stApp {background-color:#101827;color:#f5f7fb;}
        [data-testid="stSidebar"] {background-color:#172235;}
        div[data-testid="stMetric"] {background:#1c2b42;padding:14px;border-radius:12px;}
        </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <style>
        .stApp {background-color:#f6f8fc;}
        div[data-testid="stMetric"] {background:#ffffff;padding:14px;border-radius:12px;}
        </style>
        """, unsafe_allow_html=True)

def show_header():
    st.markdown("""
    <div style="padding:18px;border-radius:16px;background:linear-gradient(110deg,#173b72,#2476a8);color:white;">
      <h1 style="margin:0;">🏙️ CivicPulse 360</h1>
      <p style="margin:6px 0 0 0;">AI-Powered Social Impact Intelligence Platform</p>
      <p style="margin:2px 0 0 0;">Making our cities safer, cleaner and smarter.</p>
    </div>
    """, unsafe_allow_html=True)

# -------------------- CITIZEN PAGES --------------------
def report_page():
    st.subheader("📝 " + tr("report"))
    st.write("Share a civic issue so it can be recorded and reviewed in this demo.")
    with st.form("complaint_form", clear_on_submit=True):
        description = st.text_area(
            tr("description"),
            placeholder="Example: Garbage has not been collected near the college gate.",
            height=130
        )
        area = st.text_input(
            tr("area"),
            placeholder="Example: AIT Campus, Chikkamagaluru"
        )
        photo = st.file_uploader(
            "Attach a photo (optional)",
            type=["png", "jpg", "jpeg"]
        )
        col1, col2 = st.columns(2)
        with col1:
            latitude = st.number_input(
                "Latitude (optional)", value=0.0, format="%.6f"
            )
        with col2:
            longitude = st.number_input(
                "Longitude (optional)", value=0.0, format="%.6f"
            )
        submitted = st.form_submit_button(tr("submit"), use_container_width=True)

    if submitted:
        if not description.strip():
            st.error(tr("empty"))
        else:
            category, department = classify_complaint(description)
            priority = detect_priority(description)
            photo_name = photo.name if photo else ""
            complaint_id = make_complaint_id()
            record = {
                "id": complaint_id,
                "description": description.strip(),
                "area": area.strip() or "Not provided",
                "category": category,
                "department": department,
                "priority": priority,
                "status": "Submitted",
                "latitude": latitude if latitude != 0 else None,
                "longitude": longitude if longitude != 0 else None,
                "photo_name": photo_name,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            try:
                save_complaint(record)
                st.success(tr("success"))
                st.markdown("### Your complaint receipt")
                st.code(complaint_id)
                c1, c2, c3 = st.columns(3)
                c1.metric("Category", category)
                c2.metric("Priority", priority)
                c3.metric("Status", "Submitted")
                st.info("Save your complaint ID to track its status later.")
            except sqlite3.Error as error:
                st.error("Could not save the complaint. Please try again.")
                st.caption(str(error))

def track_page():
    st.subheader("🔎 " + tr("track"))
    complaint_id = st.text_input("Enter your Complaint ID", placeholder="CP360-XXXXXXXX")
    if st.button("Track", use_container_width=True):
        if not complaint_id.strip():
            st.warning("Please enter your complaint ID.")
        else:
            conn = get_connection()
            row = conn.execute(
                "SELECT * FROM complaints WHERE id = ?",
                (complaint_id.strip().upper(),)
            ).fetchone()
            conn.close()
            if row:
                st.success("Complaint record found.")
                st.write("**Complaint ID:**", row["id"])
                st.write("**Issue:**", row["description"])
                st.write("**Area:**", row["area"])
                st.write("**Category:**", row["category"])
                st.write("**Department:**", row["department"])
                st.write("**Priority:**", row["priority"])
                st.write("**Current status:**", row["status"])
                st.write("**Submitted:**", row["created_at"])
            else:
                st.error("No complaint found with that ID.")

def home_page():
    st.subheader("Welcome to CivicPulse 360 👋")
    st.write(
        "A simple civic issue reporting and tracking demonstration. "
        "Citizens can submit local issues, receive a reference ID, and check updates."
    )
    col1, col2, col3 = st.columns(3)
    col1.metric("Easy reporting", "24/7", "Demo portal")
    col2.metric("Issue categories", "7", "Keyword-based")
    col3.metric("Tracking", "Available", "Using complaint ID")
    st.markdown("### How it works")
    st.markdown(
        "1. **Report:** Describe a civic issue and its location.\n"
        "2. **Classify:** The demo automatically suggests a category and priority.\n"
        "3. **Track:** Keep the complaint ID and check the latest recorded status."
    )
    st.info("This is a hackathon demonstration. It does not send reports to real government departments or emergency services.")

# -------------------- ADMIN PORTAL --------------------
def admin_page():
    st.subheader("🛡️ Admin Dashboard")
    try:
        configured_password = st.secrets.get("ADMIN_PASSWORD", "")
    except Exception:
        configured_password = os.environ.get("ADMIN_PASSWORD", "")

    if not configured_password:
        st.warning("Admin password is not configured. Add ADMIN_PASSWORD in Streamlit App Settings → Secrets.")
        return

    if not st.session_state.get("admin_logged_in", False):
        password = st.text_input("Admin password", type="password")
        if st.button("Login", use_container_width=True):
            if hmac.compare_digest(password, str(configured_password)):
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.error("Incorrect password.")
        return

    if st.button("Logout"):
        st.session_state.admin_logged_in = False
        st.rerun()

    df = get_complaints()
    if df.empty:
        st.info("No complaints have been submitted yet.")
        return

    total = len(df)
    pending = int((df["status"] == "Submitted").sum())
    critical = int((df["priority"] == "Critical").sum())
    a, b, c = st.columns(3)
    a.metric("Total complaints", total)
    b.metric("Awaiting review", pending)
    c.metric("Critical priority", critical)

    st.markdown("### Complaint records")
    st.dataframe(df, use_container_width=True)

    st.download_button(
        "⬇️ Download Complaint Records",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="civicpulse_complaints.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.markdown("### Update complaint status")
    ids = df["id"].astype(str).tolist()
    selected_id = st.selectbox("Select Complaint ID", ids)
    selected_row = df[df["id"] == selected_id].iloc[0]
    current_status = selected_row["status"]
    statuses = ["Submitted", "Under Review", "In Progress", "Resolved", "Rejected"]
    default_index = statuses.index(current_status) if current_status in statuses else 0
    new_status = st.selectbox(
        "New status", statuses, index=default_index, key="new_status"
    )
    if st.button("Save status update", use_container_width=True):
        update_status(selected_id, new_status)
        st.success("Complaint status updated.")
        st.rerun()

# -------------------- MAIN APP --------------------
def main():
    init_db()
    apply_theme()

    with st.sidebar:
        st.markdown("## ⚙️ Settings")
        st.session_state.language = st.selectbox(
            tr("language"),
            list(TRANSLATIONS.keys()),
            index=list(TRANSLATIONS.keys()).index(st.session_state.language)
        )
        st.session_state.dark_theme = st.toggle(
            tr("theme"), value=st.session_state.dark_theme
        )
        st.divider()
        portal = st.radio(
            "Navigation",
            ["Home", "Report a Complaint", "Track Complaint", "Admin Portal"]
        )

    show_header()
    st.write("")

    if portal == "Home":
        home_page()
    elif portal == "Report a Complaint":
        report_page()
    elif portal == "Track Complaint":
        track_page()
    else:
        admin_page()

if __name__ == "__main__":
    main()
