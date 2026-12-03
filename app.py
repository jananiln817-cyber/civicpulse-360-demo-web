import streamlit as st
import sqlite3
import os
import uuid
from datetime import datetime

import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

st.set_page_config(page_title="CivicPulse 360", page_icon="🏙️", layout="wide")

DB = "civicpulse.db"
UPLOAD_DIR = "complaint_photos"
os.makedirs(UPLOAD_DIR, exist_ok=True)

DEPARTMENTS = {
    "Waste": "Sanitation Department",
    "Water": "Water Supply Department",
    "Road": "Public Works Department",
    "Electricity": "Electrical Department",
    "Drainage": "Drainage Department"
}

texts = [
    "garbage trash waste overflowing dustbin",
    "water leakage pipe burst no water",
    "road potholes broken damaged road",
    "streetlight electricity power failure",
    "drainage blocked sewage overflowing"
]
labels = ["Waste", "Water", "Road", "Electricity", "Drainage"]

model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", MultinomialNB())
])
model.fit(texts, labels)

def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id TEXT PRIMARY KEY,
            name TEXT,
            description TEXT,
            category TEXT,
            department TEXT,
            area TEXT,
            photo TEXT,
            status TEXT,
            created_at TEXT
        )
        """)

init_db()

def get_data():
    with sqlite3.connect(DB) as conn:
        return pd.read_sql_query("SELECT * FROM complaints ORDER BY created_at DESC", conn)

st.sidebar.title("🏙️ CivicPulse 360")
page = st.sidebar.radio("Navigation", [
    "Home", "Report a Complaint", "Track Complaint",
    "Department Inbox", "Admin Dashboard"
])

if page == "Home":
    st.title("🏙️ CivicPulse 360")
    st.subheader("AI-Powered Social Impact Intelligence Platform")
    df = get_data()
    a, b, c = st.columns(3)
    a.metric("Total Complaints", len(df))
    b.metric("Submitted", len(df[df.status == "Submitted"]) if len(df) else 0)
    c.metric("Resolved", len(df[df.status == "Resolved"]) if len(df) else 0)
    st.write("Connecting citizens to civic departments.")
    st.write("Report problems, track progress and review department inboxes.")

elif page == "Report a Complaint":
    st.title("📝 Report a Complaint")
    with st.form("report"):
        name = st.text_input("Your name")
        description = st.text_area("Describe the problem")
        area = st.text_input("Area / locality")
        photo = st.file_uploader("Upload a photo", type=["jpg", "jpeg", "png"])
        submit = st.form_submit_button("Submit Complaint")

    if submit:
        if not description.strip() or not area.strip():
            st.error("Enter the problem and area.")
        else:
            category = model.predict([description])[0]
            complaint_id = "CP-" + uuid.uuid4().hex[:8].upper()
            photo_path = ""

            if photo:
                photo_path = os.path.join(UPLOAD_DIR, complaint_id + ".jpg")
                with open(photo_path, "wb") as f:
                    f.write(photo.getvalue())

            with sqlite3.connect(DB) as conn:
                conn.execute("""
                INSERT INTO complaints VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    complaint_id, name, description, category,
                    DEPARTMENTS[category], area, photo_path,
                    "Submitted", datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))

            st.success("Complaint submitted successfully!")
            st.code(complaint_id)
            st.write("Assigned department:", DEPARTMENTS[category])

elif page == "Track Complaint":
    st.title("🔎 Track Complaint")
    cid = st.text_input("Enter complaint ID")
    if st.button("Track"):
        df = get_data()
        result = df[df.id == cid.strip().upper()]
        if len(result):
            st.dataframe(result.drop(columns=["photo"]))
        else:
            st.error("Complaint not found.")

elif page == "Department Inbox":
    st.title("🏢 Department Inbox")
    department = st.selectbox("Choose department", list(DEPARTMENTS.values()))
    df = get_data()
    inbox = df[df.department == department]
    st.dataframe(inbox.drop(columns=["photo"]) if len(inbox) else inbox)
    for _, row in inbox.iterrows():
        if row.photo and os.path.exists(row.photo):
            st.image(row.photo, width=300)

elif page == "Admin Dashboard":
    st.title("🔐 Admin Dashboard")
    password = st.text_input("Admin password", type="password")
    if password == "civicadmin123":
        df = get_data()
        st.dataframe(df.drop(columns=["photo"]))
        if len(df):
            selected = st.selectbox("Complaint ID", df.id.tolist())
            status = st.selectbox("Status", ["Submitted", "Assigned", "In Progress", "Resolved", "Rejected"])
            if st.button("Update status"):
                with sqlite3.connect(DB) as conn:
                    conn.execute("UPDATE complaints SET status=? WHERE id=?", (status, selected))
                st.success("Status updated. Refresh the page.")
    elif password:
        st.error("Incorrect password.")

st.divider()
st.caption("CivicPulse 360 | Hackathon prototype")
