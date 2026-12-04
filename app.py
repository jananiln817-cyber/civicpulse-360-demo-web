
import streamlit as st
import sqlite3
import uuid
import re
import os
from datetime import datetime
from streamlit_geolocation import streamlit_geolocation

# ==========================================
# CIVICPULSE 360
# ==========================================

st.set_page_config(
    page_title="CivicPulse 360",
    page_icon="🏙️",
    layout="wide"
)

DB = "civicpulse.db"

DEPARTMENTS = {
    "Sanitation": "Sanitation Department",
    "Road": "Public Works Department",
    "Water": "Water Supply Department",
    "Drainage": "Drainage Department",
    "Electricity": "Electrical Department",
    "Police": "Police Department",
    "General": "Municipal Administration Department"
}

STATUSES = [
    "Submitted",
    "In Progress",
    "Resolved",
    "Rejected"
]

LANGUAGES = [
    "English", "Kannada", "Tamil", "Hindi", "Marathi"
]

# ==========================================
# LANGUAGE TRANSLATIONS
# ==========================================

TRANSLATIONS = {
    "English": {
        "title": "CivicPulse 360",
        "citizen": "Citizen Portal",
        "intro": "Report civic problems in your area. No name registration required.",
        "settings": "⚙️ Settings",
        "language": "Language",
        "appearance": "Appearance",
        "location": "📍 Complaint Location",
        "gps": "📍 Use My Current Location",
        "gps_received": "GPS location received!",
        "report": "📝 Report a Civic Problem",
        "description": "Describe your complaint",
        "area": "Area / Locality",
        "upload": "Upload a photo (optional)",
        "submit": "Submit Complaint",
        "tracking": "🔍 Track Your Complaint",
        "track_button": "Check Complaint Status",
        "receipt": "Your Complaint Receipt",
        "success": "Complaint submitted successfully!",
        "admin": "Administrator Portal",
        "login": "Administrator Login",
        "password": "Admin Password",
        "login_button": "Login",
        "logout": "Logout",
        "dashboard": "📊 Admin Dashboard",
        "records": "📋 Complaint Records",
        "search": "🔎 Search Complaint",
        "department": "📬 Department Inbox",
        "save": "Save Status",
        "status": "Update Complaint Status"
    },
    "Kannada": {
        "title": "CivicPulse 360",
        "citizen": "ನಾಗರಿಕರ ಪೋರ್ಟಲ್",
        "intro": "ನಿಮ್ಮ ಪ್ರದೇಶದ ನಾಗರಿಕ ಸಮಸ್ಯೆಗಳನ್ನು ವರದಿ ಮಾಡಿ. ಹೆಸರು ನೋಂದಣಿ ಅಗತ್ಯವಿಲ್ಲ.",
        "settings": "⚙️ ಸೆಟ್ಟಿಂಗ್‌ಗಳು",
        "language": "ಭಾಷೆ",
        "appearance": "ವಿನ್ಯಾಸ",
        "location": "📍 ದೂರು ಸ್ಥಳ",
        "gps": "📍 ನನ್ನ ಪ್ರಸ್ತುತ ಸ್ಥಳ ಬಳಸಿ",
        "gps_received": "ಸ್ಥಳ ದೊರೆತಿದೆ!",
        "report": "📝 ನಾಗರಿಕ ಸಮಸ್ಯೆ ವರದಿ ಮಾಡಿ",
        "description": "ನಿಮ್ಮ ದೂರನ್ನು ವಿವರಿಸಿ",
        "area": "ಪ್ರದೇಶ / ಸ್ಥಳ",
        "upload": "ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ (ಐಚ್ಛಿಕ)",
        "submit": "ದೂರು ಸಲ್ಲಿಸಿ",
        "tracking": "🔍 ನಿಮ್ಮ ದೂರನ್ನು ಪರಿಶೀಲಿಸಿ",
        "track_button": "ದೂರಿನ ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ",
        "receipt": "ನಿಮ್ಮ ದೂರು ರಸೀದಿ",
        "success": "ದೂರು ಯಶಸ್ವಿಯಾಗಿ ಸಲ್ಲಿಸಲಾಗಿದೆ!",
        "admin": "ನಿರ್ವಾಹಕ ಪೋರ್ಟಲ್",
        "login": "ನಿರ್ವಾಹಕರ ಲಾಗಿನ್",
        "password": "ನಿರ್ವಾಹಕ ಪಾಸ್‌ವರ್ಡ್",
        "login_button": "ಲಾಗಿನ್",
        "logout": "ಲಾಗ್‌ಔಟ್",
        "dashboard": "📊 ನಿರ್ವಾಹಕ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
        "records": "📋 ದೂರು ದಾಖಲೆಗಳು",
        "search": "🔎 ದೂರನ್ನು ಹುಡುಕಿ",
        "department": "📬 ಇಲಾಖೆಯ ಇನ್‌ಬಾಕ್ಸ್",
        "save": "ಸ್ಥಿತಿಯನ್ನು ಉಳಿಸಿ",
        "status": "ದೂರಿನ ಸ್ಥಿತಿಯನ್ನು ನವೀಕರಿಸಿ"
    },
    "Tamil": {
        "title": "CivicPulse 360",
        "citizen": "குடிமக்கள் தளம்",
        "intro": "உங்கள் பகுதியில் உள்ள குடிமைப் பிரச்சினைகளைப் புகாரளிக்கவும்.",
        "settings": "⚙️ அமைப்புகள்",
        "language": "மொழி",
        "appearance": "தோற்றம்",
        "location": "📍 புகார் இடம்",
        "gps": "📍 எனது தற்போதைய இடத்தைப் பயன்படுத்து",
        "gps_received": "இருப்பிடம் பெறப்பட்டது!",
        "report": "📝 குடிமைப் பிரச்சினையைப் புகாரளிக்கவும்",
        "description": "உங்கள் புகாரை விவரிக்கவும்",
        "area": "பகுதி / இடம்",
        "upload": "புகைப்படத்தைப் பதிவேற்றவும் (விருப்பம்)",
        "submit": "புகாரைச் சமர்ப்பிக்கவும்",
        "tracking": "🔍 உங்கள் புகாரைக் கண்காணிக்கவும்",
        "track_button": "புகார் நிலையைச் சரிபார்க்கவும்",
        "receipt": "உங்கள் புகார் ரசீது",
        "success": "புகார் வெற்றிகரமாகச் சமர்ப்பிக்கப்பட்டது!",
        "admin": "நிர்வாகி தளம்",
        "login": "நிர்வாகி உள்நுழைவு",
        "password": "நிர்வாகி கடவுச்சொல்",
        "login_button": "உள்நுழை",
        "logout": "வெளியேறு",
        "dashboard": "📊 நிர்வாகி டாஷ்போர்டு",
        "records": "📋 புகார் பதிவுகள்",
        "search": "🔎 புகாரைத் தேடு",
        "department": "📬 துறைப் பெட்டி",
        "save": "நிலையைச் சேமி",
        "status": "புகார் நிலையைப் புதுப்பிக்கவும்"
    },
    "Hindi": {
        "title": "CivicPulse 360",
        "citizen": "नागरिक पोर्टल",
        "intro": "अपने क्षेत्र की नागरिक समस्याओं की रिपोर्ट करें।",
        "settings": "⚙️ सेटिंग्स",
        "language": "भाषा",
        "appearance": "थीम",
        "location": "📍 शिकायत का स्थान",
        "gps": "📍 मेरा वर्तमान स्थान उपयोग करें",
        "gps_received": "स्थान प्राप्त हुआ!",
        "report": "📝 नागरिक समस्या की रिपोर्ट करें",
        "description": "अपनी शिकायत का विवरण दें",
        "area": "क्षेत्र / स्थान",
        "upload": "फोटो अपलोड करें (वैकल्पिक)",
        "submit": "शिकायत जमा करें",
        "tracking": "🔍 अपनी शिकायत ट्रैक करें",
        "track_button": "शिकायत की स्थिति जांचें",
        "receipt": "आपकी शिकायत की रसीद",
        "success": "शिकायत सफलतापूर्वक जमा हुई!",
        "admin": "व्यवस्थापक पोर्टल",
        "login": "व्यवस्थापक लॉगिन",
        "password": "व्यवस्थापक पासवर्ड",
        "login_button": "लॉगिन",
        "logout": "लॉगआउट",
        "dashboard": "📊 व्यवस्थापक डैशबोर्ड",
        "records": "📋 शिकायत रिकॉर्ड",
        "search": "🔎 शिकायत खोजें",
        "department": "📬 विभाग इनबॉक्स",
        "save": "स्थिति सहेजें",
        "status": "शिकायत की स्थिति अपडेट करें"
    },
    "Marathi": {
        "title": "CivicPulse 360",
        "citizen": "नागरिक पोर्टल",
        "intro": "तुमच्या परिसरातील नागरी समस्यांची तक्रार करा.",
        "settings": "⚙️ सेटिंग्ज",
        "language": "भाषा",
        "appearance": "थीम",
        "location": "📍 तक्रारीचे ठिकाण",
        "gps": "📍 माझे सध्याचे स्थान वापरा",
        "gps_received": "स्थान प्राप्त झाले!",
        "report": "📝 नागरी समस्येची तक्रार करा",
        "description": "तुमची तक्रार स्पष्ट करा",
        "area": "परिसर / ठिकाण",
        "upload": "फोटो अपलोड करा (ऐच्छिक)",
        "submit": "तक्रार सबमिट करा",
        "tracking": "🔍 तुमची तक्रार तपासा",
        "track_button": "तक्रारीची स्थिती तपासा",
        "receipt": "तुमची तक्रार पावती",
        "success": "तक्रार यशस्वीरित्या सबमिट झाली!",
        "admin": "प्रशासक पोर्टल",
        "login": "प्रशासक लॉगिन",
        "password": "प्रशासक पासवर्ड",
        "login_button": "लॉगिन",
        "logout": "लॉगआउट",
        "dashboard": "📊 प्रशासक डॅशबोर्ड",
        "records": "📋 तक्रार नोंदी",
        "search": "🔎 तक्रार शोधा",
        "department": "📬 विभाग इनबॉक्स",
        "save": "स्थिती जतन करा",
        "status": "तक्रारीची स्थिती अद्यतनित करा"
    }
}

def tr(key):
    language = st.session_state.get("language", "English")
    return TRANSLATIONS.get(language, TRANSLATIONS["English"]).get(
        key, TRANSLATIONS["English"].get(key, key)
    )

# ==========================================
# DATABASE AND AUTOMATIC MIGRATION
# ==========================================

def connect():
    conn = sqlite3.connect(DB, timeout=30)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id TEXT PRIMARY KEY,
            description TEXT NOT NULL,
            area TEXT NOT NULL,
            category TEXT NOT NULL,
            department TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Submitted',
            latitude REAL,
            longitude REAL,
            photo BLOB,
            photo_type TEXT,
            created_at TEXT NOT NULL
        )
    """)

    # Check existing database columns
    columns = {
        row[1] for row in conn.execute(
            "PRAGMA table_info(complaints)"
        ).fetchall()
    }

    # Add any missing columns without deleting old complaints
    migrations = {
        "id": "TEXT",
        "description": "TEXT DEFAULT ''",
        "area": "TEXT DEFAULT ''",
        "category": "TEXT DEFAULT 'General'",
        "department": "TEXT DEFAULT 'Municipal Administration Department'",
        "priority": "TEXT DEFAULT 'Medium'",
        "status": "TEXT DEFAULT 'Submitted'",
        "latitude": "REAL",
        "longitude": "REAL",
        "photo": "BLOB",
        "photo_type": "TEXT",
        "created_at": "TEXT DEFAULT ''"
    }

    for column, definition in migrations.items():
        if column not in columns:
            conn.execute(
                f"ALTER TABLE complaints ADD COLUMN {column} {definition}"
            )

    # Repair older records with missing values
    conn.execute("""
        UPDATE complaints
        SET priority = 'Medium'
        WHERE priority IS NULL OR priority = ''
    """)

    conn.execute("""
        UPDATE complaints
        SET status = 'Submitted'
        WHERE status IS NULL OR status = ''
    """)

    conn.execute("""
        UPDATE complaints
        SET category = 'General'
        WHERE category IS NULL OR category = ''
    """)

    conn.execute("""
        UPDATE complaints
        SET department = 'Municipal Administration Department'
        WHERE department IS NULL OR department = ''
    """)

    conn.execute("""
        UPDATE complaints
        SET id = 'CP-OLD-' || rowid
        WHERE id IS NULL OR id = ''
    """)

    conn.execute("""
        UPDATE complaints
        SET created_at = ?
        WHERE created_at IS NULL OR created_at = ''
    """, (datetime.now().strftime("%d-%m-%Y %I:%M %p"),))

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_complaints_id
        ON complaints(id)
    """)

    conn.commit()
    return conn

# ==========================================
# AI CLASSIFICATION
# ==========================================

def classify(description):
    text = description.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = " ".join(text.split())

    police_keywords = [
        "abuse", "abusing", "abused",
        "harassment", "harassing", "harass",
        "threat", "threatening",
        "violence", "violent", "assault",
        "stalking", "molestation", "attack",
        "eve teasing", "sexual harassment",
        "women safety", "girl safety",
        "unsafe for women", "unsafe for girls",
        "public safety", "domestic violence",
        "someone hitting", "someone beating",
        "being followed", "being threatened"
    ]

    if any(word in text for word in police_keywords):
        return "Police"

    drainage_keywords = [
        "drain", "drainage", "sewage",
        "sewer", "manhole", "overflowing drain"
    ]

    if any(word in text for word in drainage_keywords):
        return "Drainage"

    water_keywords = [
        "water leakage", "water leak",
        "pipe burst", "no water",
        "water supply", "contaminated water",
        "dirty drinking water", "water shortage"
    ]

    if any(word in text for word in water_keywords):
        return "Water"

    electricity_keywords = [
        "streetlight", "street light",
        "electricity", "power cut",
        "power failure", "electric pole",
        "electric wire"
    ]

    if any(word in text for word in electricity_keywords):
        return "Electricity"

    road_keywords = [
        "pothole", "road damage",
        "broken road", "damaged road",
        "road repair", "road condition"
    ]

    if any(word in text for word in road_keywords):
        return "Road"

    sanitation_keywords = [
        "garbage", "trash", "waste",
        "dustbin", "litter", "rubbish",
        "dirty market", "dirty street",
        "cleaning", "waste collection",
        "garbage collection"
    ]

    if any(word in text for word in sanitation_keywords):
        return "Sanitation"

    return "General"

# ==========================================
# PRIORITY DETECTION
# ==========================================

def priority(description, category):
    text = description.lower()

    critical_keywords = [
        "immediate danger", "life threatening",
        "electric shock", "severe flooding",
        "contaminated drinking water",
        "serious assault", "fire emergency"
    ]

    high_keywords = [
        "abuse", "abusing", "harassment",
        "threat", "violence", "assault",
        "stalking", "molestation", "overflow",
        "burst", "blocked", "sewage",
        "major leakage", "road collapse"
    ]

    if any(word in text for word in critical_keywords):
        return "Critical"

    if any(word in text for word in high_keywords):
        return "High"

    if category in ["Police", "Water", "Drainage"]:
        return "High"

    return "Medium"

# ==========================================
# SUBMIT COMPLAINT
# ==========================================

def submit_complaint(description, area, latitude, longitude, photo):
    category = classify(description)
    department = DEPARTMENTS[category]
    level = priority(description, category)

    complaint_id = "CP-" + uuid.uuid4().hex[:8].upper()

    photo_data = photo.getvalue() if photo else None
    photo_type = photo.type if photo else None

    conn = connect()

    try:
        conn.execute("""
            INSERT INTO complaints (
                id, description, area, category,
                department, priority, status,
                latitude, longitude, photo,
                photo_type, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            complaint_id,
            description,
            area,
            category,
            department,
            level,
            "Submitted",
            latitude,
            longitude,
            photo_data,
            photo_type,
            datetime.now().strftime("%d-%m-%Y %I:%M %p")
        ))

        conn.commit()

    finally:
        conn.close()

    return complaint_id, category, department, level

# ==========================================
# GET COMPLAINTS
# ==========================================

def get_complaints():
    conn = connect()

    try:
        rows = conn.execute("""
            SELECT id, description, area, category,
            department, priority, status,
            latitude, longitude, photo,
            photo_type, created_at
            FROM complaints
            ORDER BY rowid DESC
        """).fetchall()

        return rows

    finally:
        conn.close()

# ==========================================
# UPDATE STATUS
# ==========================================

def update_status(cid, status):
    conn = connect()

    try:
        conn.execute(
            "UPDATE complaints SET status=? WHERE id=?",
            (status, cid)
        )
        conn.commit()

    finally:
        conn.close()

# ==========================================
# THEME SETTINGS
# ==========================================

def apply_theme():
    theme = st.session_state.get("appearance", "Light")

    if theme == "Dark":
        background = "#101827"
        foreground = "#F1F5F9"
        panel = "#1E293B"
        border = "#334155"
    else:
        background = "#F8FAFC"
        foreground = "#172033"
        panel = "#FFFFFF"
        border = "#DCE3EC"

    st.markdown(f"""
        <style>
        .stApp {{
            background-color: {background};
            color: {foreground};
        }}

        [data-testid="stHeader"] {{
            background-color: {background};
        }}

        [data-testid="stSidebar"] {{
            background-color: {panel};
        }}

        [data-testid="stExpander"] {{
            background-color: {panel};
            border: 1px solid {border};
            border-radius: 12px;
        }}

        div[data-testid="stForm"] {{
            background-color: {panel};
            border: 1px solid {border};
            border-radius: 12px;
            padding: 15px;
        }}

        .stTextInput label, .stTextArea label,
        .stSelectbox label, .stFileUploader label {{
            color: {foreground} !important;
        }}

        h1, h2, h3, p, label {{
            color: {foreground};
        }}
        </style>
    """, unsafe_allow_html=True)

# ==========================================
# SETTINGS
# ==========================================

def settings_panel():
    with st.expander(tr("settings"), expanded=False):
        st.selectbox(
            tr("language"),
            LANGUAGES,
            key="language"
        )

        st.selectbox(
            tr("appearance"),
            ["Light", "Dark"],
            key="appearance"
        )

        st.caption("Your preferences apply immediately to this session.")

# ==========================================
# CITIZEN PORTAL
# ==========================================

def citizen_portal():
    st.title("🏙️ " + tr("title"))
    st.subheader(tr("citizen"))
    st.write(tr("intro"))

    settings_panel()
    apply_theme()

    st.divider()
    st.subheader(tr("location"))

    if "gps" not in st.session_state:
        st.session_state.gps = None

    if "request_gps" not in st.session_state:
        st.session_state.request_gps = False

    if st.button(tr("gps")):
        st.session_state.request_gps = True

    if st.session_state.request_gps:
        try:
            location = streamlit_geolocation()

            if (
                isinstance(location, dict)
                and location.get("latitude") is not None
                and location.get("longitude") is not None
            ):
                st.session_state.gps = (
                    location["latitude"],
                    location["longitude"]
                )

                st.session_state.request_gps = False
                st.success(tr("gps_received"))

            else:
                st.info(
                    "Allow location permission in your browser "
                    "and wait for the location to load."
                )

        except Exception:
            st.error(
                "GPS unavailable. You can enter your area manually."
            )

    gps = st.session_state.gps

    if gps:
        st.success(f"GPS: {gps[0]:.6f}, {gps[1]:.6f}")

        st.map([{
            "lat": gps[0],
            "lon": gps[1]
        }])

    st.divider()
    st.subheader(tr("report"))

    with st.form("citizen_complaint", clear_on_submit=True):
        description = st.text_area(
            tr("description"),
            placeholder="Example: Someone is abusing a girl in the market."
        )

        area = st.text_input(
            tr("area"),
            placeholder="Enter your area"
        )

        photo = st.file_uploader(
            tr("upload"),
            type=["jpg", "jpeg", "png"]
        )

        submitted = st.form_submit_button(
            tr("submit"),
            use_container_width=True
        )

    if submitted:
        if not description.strip() or not area.strip():
            st.error("Please enter complaint details and location.")

        elif len(description.strip()) < 5:
            st.error("Please describe the problem in more detail.")

        else:
            lat, lon = gps if gps else (None, None)

            try:
                cid, category, department, level = submit_complaint(
                    description.strip(),
                    area.strip(),
                    lat,
                    lon,
                    photo
                )

                st.success(tr("success"))
             

    

    