
import streamlit as st
import sqlite3
import uuid
import re
import hmac
from datetime import datetime

try:
    from streamlit_geolocation import streamlit_geolocation
except ImportError:
    streamlit_geolocation = None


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

STATUSES = ["Submitted", "In Progress", "Resolved", "Rejected"]

LANGUAGES = ["English", "Kannada", "Tamil", "Hindi", "Marathi"]

TRANSLATIONS = {
    "English": {
        "citizen": "Citizen Portal",
        "intro": "Report civic problems in your area. No registration required.",
        "settings": "⚙️ Settings",
        "language": "Language",
        "appearance": "Appearance",
        "location": "📍 Complaint Location",
        "gps": "📍 Use My Current Location",
        "report": "📝 Report a Civic Problem",
        "description": "Describe your complaint",
        "area": "Area / Locality",
        "upload": "Upload a photo (optional)",
        "submit": "Submit Complaint",
        "tracking": "🔍 Track Your Complaint",
        "track_button": "Check Complaint Status",
        "admin": "Administrator Portal",
        "login": "Administrator Login",
        "password": "Admin Password",
        "login_button": "Login",
        "dashboard": "📊 Admin Dashboard",
        "records": "📋 Complaint Records",
        "department": "📬 Department Inbox",
        "logout": "Logout"
    },
    "Kannada": {
        "citizen": "ನಾಗರಿಕರ ಪೋರ್ಟಲ್",
        "intro": "ನಿಮ್ಮ ಪ್ರದೇಶದ ನಾಗರಿಕ ಸಮಸ್ಯೆಗಳನ್ನು ವರದಿ ಮಾಡಿ.",
        "settings": "⚙️ ಸೆಟ್ಟಿಂಗ್‌ಗಳು",
        "language": "ಭಾಷೆ",
        "appearance": "ವಿನ್ಯಾಸ",
        "location": "📍 ದೂರು ಸ್ಥಳ",
        "gps": "📍 ನನ್ನ ಪ್ರಸ್ತುತ ಸ್ಥಳ ಬಳಸಿ",
        "report": "📝 ನಾಗರಿಕ ಸಮಸ್ಯೆ ವರದಿ ಮಾಡಿ",
        "description": "ನಿಮ್ಮ ದೂರನ್ನು ವಿವರಿಸಿ",
        "area": "ಪ್ರದೇಶ / ಸ್ಥಳ",
        "upload": "ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ (ಐಚ್ಛಿಕ)",
        "submit": "ದೂರು ಸಲ್ಲಿಸಿ",
        "tracking": "🔍 ನಿಮ್ಮ ದೂರನ್ನು ಪರಿಶೀಲಿಸಿ",
        "track_button": "ದೂರಿನ ಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ",
        "admin": "ನಿರ್ವಾಹಕ ಪೋರ್ಟಲ್",
        "login": "ನಿರ್ವಾಹಕರ ಲಾಗಿನ್",
        "password": "ನಿರ್ವಾಹಕ ಪಾಸ್‌ವರ್ಡ್",
        "login_button": "ಲಾಗಿನ್",
        "dashboard": "📊 ನಿರ್ವಾಹಕ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
        "records": "📋 ದೂರು ದಾಖಲೆಗಳು",
        "department": "📬 ಇಲಾಖೆಯ ಇನ್‌ಬಾಕ್ಸ್",
        "logout": "ಲಾಗ್‌ಔಟ್"
    },
    "Tamil": {
        "citizen": "குடிமக்கள் தளம்",
        "intro": "உங்கள் பகுதியில் உள்ள குடிமைப் பிரச்சினைகளைப் புகாரளிக்கவும்.",
        "settings": "⚙️ அமைப்புகள்",
        "language": "மொழி",
        "appearance": "தோற்றம்",
        "location": "📍 புகார் இடம்",
        "gps": "📍 எனது தற்போதைய இடத்தைப் பயன்படுத்து",
        "report": "📝 குடிமைப் பிரச்சினையைப் புகாரளிக்கவும்",
        "description": "உங்கள் புகாரை விவரிக்கவும்",
        "area": "பகுதி / இடம்",
        "upload": "புகைப்படத்தைப் பதிவேற்றவும்",
        "submit": "புகாரைச் சமர்ப்பிக்கவும்",
        "tracking": "🔍 உங்கள் புகாரைக் கண்காணிக்கவும்",
        "track_button": "புகார் நிலையைச் சரிபார்க்கவும்",
        "admin": "நிர்வாகி தளம்",
        "login": "நிர்வாகி உள்நுழைவு",
        "password": "நிர்வாகி கடவுச்சொல்",
        "login_button": "உள்நுழை",
        "dashboard": "📊 நிர்வாகி டாஷ்போர்டு",
        "records": "📋 புகார் பதிவுகள்",
        "department": "📬 துறைப் பெட்டி",
        "logout": "வெளியேறு"
    },
    "Hindi": {
        "citizen": "नागरिक पोर्टल",
        "intro": "अपने क्षेत्र की नागरिक समस्याओं की रिपोर्ट करें।",
        "settings": "⚙️ सेटिंग्स",
        "language": "भाषा",
        "appearance": "थीम",
        "location": "📍 शिकायत का स्थान",
        "gps": "📍 मेरा वर्तमान स्थान उपयोग करें",
        "report": "📝 नागरिक समस्या की रिपोर्ट करें",
        "description": "अपनी शिकायत का विवरण दें",
        "area": "क्षेत्र / स्थान",
        "upload": "फोटो अपलोड करें",
        "submit": "शिकायत जमा करें",
        "tracking": "🔍 अपनी शिकायत ट्रैक करें",
        "track_button": "शिकायत की स्थिति जांचें",
        "admin": "व्यवस्थापक पोर्टल",
        "login": "व्यवस्थापक लॉगिन",
        "password": "व्यवस्थापक पासवर्ड",
        "login_button": "लॉगिन",
        "dashboard": "📊 व्यवस्थापक डैशबोर्ड",
        "records": "📋 शिकायत रिकॉर्ड",
        "department": "📬 विभाग इनबॉक्स",
        "logout": "लॉगआउट"
    },
    "Marathi": {
        "citizen": "नागरिक पोर्टल",
        "intro": "तुमच्या परिसरातील नागरी समस्यांची तक्रार करा.",
        "settings": "⚙️ सेटिंग्ज",
        "language": "भाषा",
        "appearance": "थीम",
        "location": "📍 तक्रारीचे ठिकाण",
        "gps": "📍 माझे सध्याचे स्थान वापरा",
        "report": "📝 नागरी समस्येची तक्रार करा",
        "description": "तुमची तक्रार स्पष्ट करा",
        "area": "परिसर / ठिकाण",
        "upload": "फोटो अपलोड करा",
        "submit": "तक्रार सबमिट करा",
        "tracking": "🔍 तुमची तक्रार तपासा",
        "track_button": "तक्रारीची स्थिती तपासा",
        "admin": "प्रशासक पोर्टल",
        "login": "प्रशासक लॉगिन",
        "password": "प्रशासक पासवर्ड",
        "login_button": "लॉगिन",
        "dashboard": "📊 प्रशासक डॅशबोर्ड",
        "records": "📋 तक्रार नोंदी",
        "department": "📬 विभाग इनबॉक्स",
        "logout": "लॉगआउट"
    }
}


def tr(key):
    language = st.session_state.get("language", "English")
    return TRANSLATIONS.get(language, {}).get(
        key, TRANSLATIONS["English"].get(key, key)
    )


# ==========================================
# DATABASE AND MIGRATION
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
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'Submitted',
            latitude REAL,
            longitude REAL,
            photo BLOB,
            photo_type TEXT,
            created_at TEXT
        )
    """)

    columns = {
        row[1] for row in
        conn.execute("PRAGMA table_info(complaints)").fetchall()
    }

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

    conn.commit()
    return conn


# ==========================================
# CLASSIFICATION AND PRIORITY
# ==========================================

def classify(description):
    text = description.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = " ".join(text.split())

    keywords = {
        "Police": [
            "abuse", "harassment", "threat", "violence",
            "assault", "stalking", "molestation",
            "eve teasing", "unsafe for women",
            "women safety", "girl safety", "attack"
        ],
        "Drainage": [
            "drain", "drainage", "sewage", "sewer",
            "manhole", "overflowing drain"
        ],
        "Water": [
            "water leakage", "water leak", "pipe burst",
            "no water", "water supply", "contaminated water",
            "dirty drinking water", "water shortage"
        ],
        "Electricity": [
            "streetlight", "street light", "electricity",
            "power cut", "power failure", "electric pole",
            "electric wire"
        ],
        "Road": [
            "pothole", "road damage", "broken road",
            "damaged road", "road repair"
        ],
        "Sanitation": [
            "garbage", "trash", "waste", "dustbin",
            "litter", "rubbish", "cleaning",
            "waste collection"
        ]
    }

    for category, words in keywords.items():
        if any(word in text for word in words):
            return category

    return "General"


def priority(description, category):
    text = description.lower()

    critical = [
        "immediate danger", "life threatening",
        "electric shock", "severe flooding",
        "contaminated drinking water", "fire emergency"
    ]

    high = [
        "abuse", "harassment", "threat", "violence",
        "assault", "stalking", "molestation",
        "overflow", "burst", "blocked", "sewage",
        "major leakage", "road collapse"
    ]

    if any(word in text for word in critical):
        return "Critical"

    if any(word in text for word in high):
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
# READ AND UPDATE COMPLAINTS
# ==========================================

def get_complaints():
    conn = connect()

    try:
        return conn.execute("""
            SELECT id, description, area, category,
            department, priority, status, latitude,
            longitude, photo, photo_type, created_at
            FROM complaints
            ORDER BY rowid DESC
        """).fetchall()
    finally:
        conn.close()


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
# THEME
# ==========================================

def apply_theme():
    theme = st.session_state.get("appearance", "Light")

    if theme == "Dark":
        background = "#101827"
        foreground = "#F1F5F9"
        panel = "#1E293B"
    else:
        background = "#F8FAFC"
        foreground = "#172033"
        panel = "#FFFFFF"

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
            border-radius: 12px;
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
    with st.expander(tr("settings")):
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

    apply_theme()


# ==========================================
# CITIZEN PORTAL
# ==========================================

def citizen_portal():
    st.title("🏙️ CivicPulse 360")
    st.subheader(tr("citizen"))
    st.write(tr("intro"))

    settings_panel()

    st.divider()
    st.subheader(tr("location"))

    if "gps" not in st.session_state:
        st.session_state.gps = None

    if st.button(tr("gps")):
        if streamlit_geolocation is None:
            st.warning("GPS package is unavailable. Enter your area manually.")
        else:
            st.session_state.request_gps = True

    if st.session_state.get("request_gps", False):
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
                st.success("GPS location received!")

            else:
                st.info("Allow location permission in your browser and wait.")

        except Exception:
            st.warning("GPS unavailable. Enter your area manually.")

    gps = st.session_state.gps

    if gps:
        st.success(f"Location: {gps[0]:.6f}, {gps[1]:.6f}")
        st.map([{"lat": gps[0], "lon": gps[1]}])

    st.divider()
    st.subheader(tr("report"))

    with st.form("citizen_complaint", clear_on_submit=True):
        description = st.text_area(
            tr("description"),
            placeholder="Example: Garbage collection is not happening."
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

                st.success("Complaint submitted successfully!")

                st.subheader("Your Complaint Receipt")
                st.code(cid)
                st.write("**Category:**", category)
                st.write("**Department:**", department)
                st.write("**Priority:**", level)
                st.write("**Status:** Submitted")
                st.info("Save your Complaint ID to track your complaint.")

            except Exception as e:
                st.error(f"Complaint submission failed: {e}")

    # Complaint tracking
    st.divider()
    st.subheader(tr("tracking"))

    tracking_id = st.text_input("Enter your Complaint ID")

    if st.button(tr("track_button")):
        if not tracking_id.strip():
            st.warning("Please enter your Complaint ID.")
        else:
            records = get_complaints()
            found = next(
                (r for r in records if r[0] == tracking_id.strip().upper()),
                None
            )

            if found:
                st.success("Complaint found!")
                st.write("**Description:**", found[1])
                st.write("**Area:**", found[2])
                st.write("**Category:**", found[3])
                st.write("**Department:**", found[4])
                st.write("**Priority:**", found[5])
                st.write("**Status:**", found[6])
                st.write("**Submitted:**", found[11])
            else:
                st.error("Complaint ID not found.")


# ==========================================
# ADMIN LOGIN
# ==========================================

def get_admin_password():
    try:
        return st.secrets.get("ADMIN_PASSWORD", "")
    except Exception:
        return ""


def admin_portal():
    st.title("🏙️ CivicPulse 360")
    st.subheader(tr("admin"))

    settings_panel()

    if not st.session_state.get("admin_logged_in", False):
        st.subheader(tr("login"))

        password = st.text_input(
            tr("password"),
            type="password"
        )

        if st.button(tr("login_button"), use_container_width=True):
            saved_password = get_admin_password()

            if not saved_password:
                st.error("Admin password is not configured in Streamlit Secrets.")

            elif hmac.compare_digest(password, saved_password):
                st.session_state.admin_logged_in = True
                st.rerun()

            else:
                st.error("Incorrect password.")

        return

    if st.button(tr("logout")):
        st.session_state.admin_logged_in = False
        st.rerun()

    records = get_complaints()

    st.divider()
    st.subheader(tr("dashboard"))

    total = len(records)
    pending = sum(1 for r in records if r[6] in ["Submitted", "In Progress"])
    resolved = sum(1 for r in records if r[6] == "Resolved")
    critical = sum(1 for r in records if r[5] == "Critical")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Complaints", total)
    c2.metric("Pending", pending)
    c3.metric("Resolved", resolved)
    c4.metric("Critical Priority", critical)

    st.divider()
    st.subheader(tr("records"))

    if records:
        import pandas as pd

        df = pd.DataFrame(
            [r[:9] + (r[11],) for r in records],
            columns=[
                "Complaint ID", "Description", "Area",
                "Category", "Department", "Priority",
                "Status", "Latitude", "Longitude", "Date"
            ]
        )

        st.dataframe(df, use_container_width=True)

        st.download_button(
            "⬇️ Download Complaint Records",
            data=