
import streamlit as st
import sqlite3
import uuid
import re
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

# ==========================================
# DATABASE
# ==========================================

def connect():
    conn = sqlite3.connect(DB)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id TEXT PRIMARY KEY,
            description TEXT NOT NULL,
            area TEXT NOT NULL,
            category TEXT NOT NULL,
            department TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            photo BLOB,
            photo_type TEXT,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    return conn


# ==========================================
# IMPROVED AI CLASSIFICATION
# ==========================================

def classify(description):

    text = description.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = " ".join(text.split())

    # POLICE - CHECK FIRST
    police_keywords = [
        "abuse", "abusing", "abused",
        "harassment", "harassing", "harass",
        "threat", "threatening",
        "violence", "violent",
        "assault", "stalking",
        "molestation", "attack",
        "eve teasing",
        "sexual harassment",
        "women safety",
        "girl safety",
        "unsafe for women",
        "unsafe for girls",
        "public safety",
        "domestic violence"
    ]

    if any(word in text for word in police_keywords):
        return "Police"

    # DRAINAGE
    drainage_keywords = [
        "drain", "drainage",
        "sewage", "sewer",
        "manhole"
    ]

    if any(word in text for word in drainage_keywords):
        return "Drainage"

    # WATER
    water_keywords = [
        "water leakage", "water leak",
        "pipe burst", "no water",
        "water supply",
        "contaminated water",
        "dirty drinking water",
        "water shortage"
    ]

    if any(word in text for word in water_keywords):
        return "Water"

    # ELECTRICITY
    electricity_keywords = [
        "streetlight", "street light",
        "electricity", "power cut",
        "power failure",
        "electric pole",
        "electric wire"
    ]

    if any(word in text for word in electricity_keywords):
        return "Electricity"

    # ROAD
    road_keywords = [
        "pothole", "road damage",
        "broken road", "damaged road",
        "road repair",
        "road condition"
    ]

    if any(word in text for word in road_keywords):
        return "Road"

    # SANITATION
    sanitation_keywords = [
        "garbage", "trash", "waste",
        "dustbin", "litter",
        "rubbish", "dirty market",
        "dirty street", "cleaning",
        "waste collection",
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
        "immediate danger",
        "life threatening",
        "electric shock",
        "severe flooding",
        "contaminated drinking water",
        "serious assault",
        "fire emergency"
    ]

    high_keywords = [
        "abuse", "abusing",
        "harassment", "threat",
        "violence", "assault",
        "stalking", "molestation",
        "overflow", "burst",
        "blocked", "sewage",
        "major leakage",
        "road collapse"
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

def submit_complaint(
    description,
    area,
    latitude,
    longitude,
    photo
):

    category = classify(description)

    department = DEPARTMENTS[category]

    level = priority(description, category)

    complaint_id = (
        "CP-" + uuid.uuid4().hex[:8].upper()
    )

    photo_data = photo.getvalue() if photo else None

    photo_type = photo.type if photo else None

    conn = connect()

    conn.execute("""
        INSERT INTO complaints
        (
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
    conn.close()

    return complaint_id, category, department, level


# ==========================================
# GET COMPLAINTS
# ==========================================

def get_complaints():

    conn = connect()

    rows = conn.execute("""
        SELECT id, description, area, category,
        department, priority, status,
        latitude, longitude, photo,
        photo_type, created_at
        FROM complaints
        ORDER BY rowid DESC
    """).fetchall()

    conn.close()

    return rows


# ==========================================
# UPDATE STATUS
# ==========================================

def update_status(cid, status):

    conn = connect()

    conn.execute(
        "UPDATE complaints SET status=? WHERE id=?",
        (status, cid)
    )

    conn.commit()
    conn.close()


# ==========================================
# CITIZEN PORTAL
# ==========================================

def citizen_portal():

    st.title("🏙️ CivicPulse 360")

    st.subheader("Citizen Portal")

    st.write(
        "Report civic problems in your area. "
        "No name registration required."
    )

    with st.expander("⚙️ Settings"):

        st.selectbox(
            "Language",
            [
                "English",
                "Kannada",
                "Tamil",
                "Hindi",
                "Marathi"
            ]
        )

        st.selectbox(
            "Appearance",
            ["System default", "Light", "Dark"]
        )

        st.info(
            "Your location is shared only when "
            "you choose to use GPS."
        )

    st.divider()

    # GPS
    st.subheader("📍 Complaint Location")

    if "gps" not in st.session_state:
        st.session_state.gps = None

    if st.button("📍 Use My Current Location"):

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

                st.info(
                    "Allow location permission in your browser. "
                    "Wait for the location to load."
                )

        except Exception:

            st.error(
                "GPS unavailable. You can enter your area manually."
            )

    gps = st.session_state.gps

    if gps:

        st.success(
            f"GPS: {gps[0]:.6f}, {gps[1]:.6f}"
        )

        st.map([
            {
                "lat": gps[0],
                "lon": gps[1]
            }
        ])

    # COMPLAINT FORM

    st.divider()

    st.subheader("📝 Report a Civic Problem")

    with st.form("citizen_complaint"):

        description = st.text_area(
            "Describe your complaint",
            placeholder=(
                "Example: Someone is abusing a girl "
                "in the market."
            )
        )

        area = st.text_input(
            "Area / Locality",
            placeholder="Enter your area"
        )

        photo = st.file_uploader(
            "Upload a photo (optional)",
            type=["jpg", "jpeg", "png"]
        )

        submitted = st.form_submit_button(
            "Submit Complaint",
            use_container_width=True
        )

    if submitted:

        if not description.strip() or not area.strip():

            st.error(
                "Please enter complaint details and location."
            )

        elif len(description.strip()) < 5:

            st.error(
                "Please describe the problem in more detail."
            )

        else:

            lat, lon = gps if gps else (None, None)

            result = submit_complaint(
                description.strip(),
                area.strip(),
                lat,
                lon,
                photo
            )

            cid, category, department, level = result

            st.success("Complaint submitted successfully!")

            st.subheader("Your Complaint Receipt")

            st.code(cid)

            st.write("**Category:**", category)

            st.write("**Department:**", department)

            st.write("**Priority:**", level)

            st.write("**Status:** Submitted")

            st.info(
                "Save your complaint ID to track your complaint."
            )

    # CITIZEN TRACKING

    st.divider()

    st.subheader("🔍 Track Your Complaint")

    tracking_id = st.text_input(
        "Enter your complaint ID",
        key="citizen_tracking"
    )

    if st.button("Check Complaint Status"):

        conn = connect()

        result = conn.execute(
            "SELECT id, category, priority, status, "
            "department, created_at FROM complaints "
            "WHERE id=?",
            (tracking_id.strip().upper(),)
        ).fetchone()

        conn.close()

        if result:

            st.success("Complaint found!")

            st.write("**ID:**", result[0])
            st.write("**Category:**", result[1])
            st.write("**Priority:**", result[2])
            st.write("**Status:**", result[3])
            st.write("**Department:**", result[4])
            st.write("**Date:**", result[5])

        else:

            st.error("Complaint ID not found.")

    st.divider()

    st.caption(
        "CivicPulse 360 is a demonstration platform. "
        "It does not automatically notify government "
        "departments or emergency services."
    )


# ==========================================
# ADMIN PORTAL
# ==========================================

def admin_portal():

    st.title("🔐 CivicPulse 360")

    st.subheader("Administrator Portal")

    if not st.session_state.get(
        "admin_logged_in", False
    ):

        st.warning("Administrator Login")

        password = st.text_input(
            "Admin Password",
            type="password"
        )

        if st.button("Login"):

            expected = st.secrets.get(
                "ADMIN_PASSWORD", ""
            )

            if expected and password == expected:

                st.session_state.admin_logged_in = True

                st.rerun()

            else:

                st.error(
                    "Incorrect password or password not configured."
                )

        return

    if st.button("Logout"):

        st.session_state.admin_logged_in = False

        st.rerun()

    rows = get_complaints()

    total = len(rows)

    pending = sum(
        r[6] == "Submitted" for r in rows
    )

    active = sum(
        r[6] == "In Progress" for r in rows
    )

    resolved = sum(
        r[6] == "Resolved" for r in rows
    )

    rejected = sum(
        r[6] == "Rejected" for r in rows
    )

    # DASHBOARD

    st.subheader("📊 Admin Dashboard")

    a, b, c, d, e = st.columns(5)

    a.metric("Total", total)
    b.metric("Pending", pending)
    c.metric("In Progress", active)
    d.metric("Resolved", resolved)
    e.metric("Rejected", rejected)

    # COMPLAINT SEARCH

    st.divider()

    st.subheader("🔎 Search Complaint")

    search = st.text_input(
        "Enter Complaint ID"
    )

    if search.strip():

        matches = [
            r for r in rows
            if r[0].lower() == search.strip().lower()
        ]

    else:

        matches = rows

    # COMPLAINT RECORDS

    st.subheader("📋 Complaint Records")

    if not matches:

        st.info("No matching complaints.")

    else:

        for r in matches:

            (
                cid, desc, area, category,
                dept, level, status, lat, lon,
                photo, photo_type, created
            ) = r

            with st.expander(
                f"{cid} | {category} | {status}"
            ):

                st.write("**Complaint ID:**", cid)

                st.write("**Description:**", desc)

                st.write("**Area:**", area)

                st.write("**Category:**", category)

                st.write("**Department:**", dept)

                st.write("**Priority:**", level)

                st.write("**Date:**", created)

                if photo:

                    st.image(
                        photo,
                        caption="Complaint Photograph"
                    )

                if lat is not None and lon is not None:

                    st.write("**GPS Coordinates:**", lat, lon)

                    st.map([
                        {
                            "lat": lat,
                            "lon": lon
                        }
                    ])

                    st.link_button(
                        "Open in Google Maps",
                        f"https://www.google.com/maps?q={lat},{lon}"
                    )

                else:

                    st.info(
                        "No GPS coordinates were shared."
                    )

                new_status = st.selectbox(
                    "Update Complaint Status",
                    STATUSES,
                    index=STATUSES.index(status),
                    key="status_" + cid
                )

                if st.button(
                    "Save Status",
                    key="save_" + cid
                ):

                    update_status(cid, new_status)

                    st.success("Status updated!")

                    st.rerun()

    # DEPARTMENT INBOX

    st.divider()

    st.subheader("📬 Department Inbox")

    for dept in DEPARTMENTS.values():

        dept_rows = [
            r for r in rows if r[4] == dept
        ]

        with st.expander(
            f"{dept} ({len(dept_rows)})"
        ):

            if not dept_rows:

                st.write("No complaints assigned.")

            else:

                for r in dept_rows:

                    st.write(
                        f"**{r[0]}** — {r[1]}"
                    )

                    st.caption(
                        f"Area: {r[2]} | "
                        f"Priority: {r[5]} | "
                        f"Status: {r[6]}"
                    )


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    connect().close()

    portal = st.query_params.get(
        "portal", "citizen"
    )

    if portal == "admin":

        admin_portal()

    else:

        citizen_portal()


main()
