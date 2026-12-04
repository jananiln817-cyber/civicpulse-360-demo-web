import streamlit as st
import sqlite3
import pandas as pd
import os
import uuid
import hmac
from datetime import datetime
from streamlit_geolocation import streamlit_geolocation

st.set_page_config(page_title="CivicPulse 360", page_icon="🏙️", layout="wide")
DB_PATH = "civicpulse.db"

# -------------------- COMPLETE UI TRANSLATIONS --------------------
LANGUAGES = ["English", "ಕನ್ನಡ", "தமிழ்", "हिन्दी", "मराठी"]

T = {
"English": {
"app_name":"CivicPulse 360","tagline":"AI-Powered Social Impact Intelligence Platform",
"motto":"Making our cities safer, cleaner and smarter.","settings":"Settings",
"language":"Language","dark":"Dark theme","home":"Home","report":"Report a Complaint",
"track":"Track Complaint","navigation":"Navigation","welcome":"Welcome to CivicPulse 360!",
"intro":"A simple civic issue reporting and tracking platform.",
"intro2":"Report local issues, receive a reference ID, and check the latest recorded updates.",
"easy":"Easy reporting","demo":"Demo portal","categories":"Issue categories","keyword":"Automatic classification",
"tracking":"Tracking","by_id":"Using complaint ID","how":"How it works",
"step1":"1. Report: Describe a civic issue and its location.",
"step2":"2. Classify: The app suggests a category and priority.",
"step3":"3. Track: Keep your complaint ID and check its status.",
"demo_notice":"This is a hackathon demonstration. It does not send reports to real government departments or emergency services.",
"share":"Share a civic issue so it can be recorded and reviewed.",
"description":"Describe the issue","description_hint":"Example: Garbage has not been collected near the college gate.",
"area":"Area / Location","area_hint":"Example: AIT Campus, Chikkamagaluru",
"photo":"Attach a photo (optional)","gps_title":"📍 Use your current GPS location","gps_help":"Tap the location button and allow your browser to access your location. GPS coordinates will be saved with your complaint.","gps_found":"Current GPS location captured.","gps_wait":"No GPS location yet. You can still enter the area or landmark manually.",
"submit":"Submit Complaint","empty":"Please enter a complaint description.",
"success":"Complaint submitted successfully!","receipt":"Your complaint receipt",
"save_id":"Save your complaint ID to track its status later.",
"category":"Category","priority":"Priority","status":"Status","submitted":"Submitted",
"enter_id":"Enter your Complaint ID","track_button":"Track","enter_id_warning":"Please enter your complaint ID.",
"found":"Complaint record found.","issue":"Issue","department":"Department","current_status":"Current status",
"submitted_at":"Submitted at","not_found":"No complaint found with that ID.",
"admin":"Admin Dashboard","admin_password":"Admin password","login":"Login","logout":"Logout",
"admin_missing":"Admin password is not configured. Add ADMIN_PASSWORD in Streamlit App Settings → Secrets.",
"wrong_password":"Incorrect password.","total":"Total complaints","awaiting":"Awaiting review",
"critical":"Critical priority","records":"Complaint records","download":"Download Complaint Records",
"update":"Update complaint status","select_id":"Select Complaint ID","new_status":"New status",
"under_review":"Under Review","in_progress":"In Progress","resolved":"Resolved","rejected":"Rejected",
"save_status":"Save status update","updated":"Complaint status updated.","none":"No complaints have been submitted yet.",
"save_error":"Could not save the complaint. Please try again.","general":"General",
"not_provided":"Not provided","water":"Water","drainage":"Drainage","garbage":"Garbage",
"road":"Road","streetlight":"Streetlight","electricity":"Electricity","safety":"Safety",
"water_dept":"Water Supply Department","drain_dept":"Drainage Department",
"waste_dept":"Waste Management Department","road_dept":"Roads and Public Works Department",
"electric_dept":"Electricity Department","safety_dept":"Public Safety Department",
"general_dept":"General Administration","low":"Low","medium":"Medium","high":"High",
"complaint_nav":"Citizen services",
"gps_map_title":"Check your detected location",
"gps_confirm":"I checked the map and confirm this is the correct complaint location.",
"gps_not_confirmed":"Please confirm the map location before submitting, or retry GPS.",
"gps_accuracy":"GPS accuracy",
"safety_alert":"Urgent safety concern detected. If someone is in immediate danger, contact emergency services at 112 in India. Do not wait for this demo app to be reviewed.",
"safety_note":"This app records a demo complaint only; it does not contact police or emergency services."
},
"ಕನ್ನಡ": {
"app_name":"ನಾಗರಿಕ ಸ್ಪಂದನ 360","tagline":"ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆ ಆಧಾರಿತ ಸಾಮಾಜಿಕ ಪ್ರಭಾವ ವೇದಿಕೆ",
"motto":"ನಮ್ಮ ನಗರಗಳನ್ನು ಸುರಕ್ಷಿತ, ಸ್ವಚ್ಛ ಮತ್ತು ಉತ್ತಮವಾಗಿಸೋಣ.","settings":"ಸೆಟ್ಟಿಂಗ್‌ಗಳು",
"language":"ಭಾಷೆ","dark":"ಡಾರ್ಕ್ ಥೀಮ್","home":"ಮುಖಪುಟ","report":"ದೂರು ಸಲ್ಲಿಸಿ",
"track":"ದೂರನ್ನು ಪರಿಶೀಲಿಸಿ","navigation":"ಮೆನು","welcome":"ನಾಗರಿಕ ಸ್ಪಂದನ 360ಕ್ಕೆ ಸ್ವಾಗತ!",
"intro":"ನಾಗರಿಕ ಸಮಸ್ಯೆಗಳನ್ನು ವರದಿ ಮಾಡಲು ಮತ್ತು ಪರಿಶೀಲಿಸಲು ಸರಳ ವೇದಿಕೆ.",
"intro2":"ಸ್ಥಳೀಯ ಸಮಸ್ಯೆಗಳನ್ನು ವರದಿ ಮಾಡಿ, ಗುರುತು ಸಂಖ್ಯೆಯನ್ನು ಪಡೆದು ಸ್ಥಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.",
"easy":"ಸುಲಭ ವರದಿ","demo":"ಡೆಮೊ ಪೋರ್ಟಲ್","categories":"ಸಮಸ್ಯೆಗಳ ವಿಭಾಗಗಳು","keyword":"ಸ್ವಯಂಚಾಲಿತ ವರ್ಗೀಕರಣ",
"tracking":"ಟ್ರ್ಯಾಕಿಂಗ್","by_id":"ದೂರು ಸಂಖ್ಯೆಯ ಮೂಲಕ","how":"ಇದು ಹೇಗೆ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ",
"step1":"1. ವರದಿ: ಸಮಸ್ಯೆ ಮತ್ತು ಅದರ ಸ್ಥಳವನ್ನು ವಿವರಿಸಿ.",
"step2":"2. ವರ್ಗೀಕರಣ: ಅಪ್ಲಿಕೇಶನ್ ವಿಭಾಗ ಮತ್ತು ಆದ್ಯತೆಯನ್ನು ಸೂಚಿಸುತ್ತದೆ.",
"step3":"3. ಪರಿಶೀಲನೆ: ದೂರು ಸಂಖ್ಯೆಯನ್ನು ಬಳಸಿ ಸ್ಥಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.",
"demo_notice":"ಇದು ಹ್ಯಾಕಥಾನ್ ಪ್ರದರ್ಶನ ಮಾತ್ರ. ನೈಜ ಸರ್ಕಾರಿ ಇಲಾಖೆಗಳಿಗೆ ಅಥವಾ ತುರ್ತು ಸೇವೆಗಳಿಗೆ ದೂರು ಕಳುಹಿಸುವುದಿಲ್ಲ.",
"share":"ನಾಗರಿಕ ಸಮಸ್ಯೆಯನ್ನು ಇಲ್ಲಿ ವರದಿ ಮಾಡಿ.","description":"ಸಮಸ್ಯೆಯನ್ನು ವಿವರಿಸಿ",
"description_hint":"ಉದಾಹರಣೆ: ಕಾಲೇಜಿನ ಗೇಟ್ ಬಳಿ ಕಸ ಸಂಗ್ರಹವಾಗಿಲ್ಲ.",
"area":"ಪ್ರದೇಶ / ಸ್ಥಳ","area_hint":"ಉದಾಹರಣೆ: AIT ಕ್ಯಾಂಪಸ್, ಚಿಕ್ಕಮಗಳೂರು",
"photo":"ಫೋಟೋ ಸೇರಿಸಿ (ಐಚ್ಛಿಕ)","gps_title":"📍 ನಿಮ್ಮ ಪ್ರಸ್ತುತ GPS ಸ್ಥಳವನ್ನು ಬಳಸಿ","gps_help":"ಸ್ಥಳ ಬಟನ್ ಒತ್ತಿ ಮತ್ತು ಬ್ರೌಸರ್‌ಗೆ ಸ್ಥಳ ಅನುಮತಿ ನೀಡಿ. GPS ಸ್ಥಳವನ್ನು ದೂರಿನೊಂದಿಗೆ ಉಳಿಸಲಾಗುತ್ತದೆ.","gps_found":"ಪ್ರಸ್ತುತ GPS ಸ್ಥಳವನ್ನು ಪಡೆಯಲಾಗಿದೆ.","gps_wait":"ಇನ್ನೂ GPS ಸ್ಥಳ ಸಿಕ್ಕಿಲ್ಲ. ಪ್ರದೇಶ ಅಥವಾ ಹತ್ತಿರದ ಸ್ಥಳವನ್ನು ಕೈಯಾರೆ ನಮೂದಿಸಬಹುದು.",
"submit":"ದೂರು ಸಲ್ಲಿಸಿ","empty":"ದಯವಿಟ್ಟು ದೂರಿನ ವಿವರವನ್ನು ನಮೂದಿಸಿ.",
"success":"ದೂರು ಯಶಸ್ವಿಯಾಗಿ ಸಲ್ಲಿಸಲಾಗಿದೆ!","receipt":"ನಿಮ್ಮ ದೂರಿನ ರಸೀದಿ",
"save_id":"ಸ್ಥಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಲು ನಿಮ್ಮ ದೂರು ಸಂಖ್ಯೆಯನ್ನು ಉಳಿಸಿಕೊಳ್ಳಿ.",
"category":"ವಿಭಾಗ","priority":"ಆದ್ಯತೆ","status":"ಸ್ಥಿತಿ","submitted":"ಸಲ್ಲಿಸಲಾಗಿದೆ",
"enter_id":"ನಿಮ್ಮ ದೂರು ಸಂಖ್ಯೆಯನ್ನು ನಮೂದಿಸಿ","track_button":"ಪರಿಶೀಲಿಸಿ","enter_id_warning":"ದಯವಿಟ್ಟು ದೂರು ಸಂಖ್ಯೆಯನ್ನು ನಮೂದಿಸಿ.",
"found":"ದೂರು ದಾಖಲೆ ಕಂಡುಬಂದಿದೆ.","issue":"ಸಮಸ್ಯೆ","department":"ಇಲಾಖೆ","current_status":"ಪ್ರಸ್ತುತ ಸ್ಥಿತಿ",
"submitted_at":"ಸಲ್ಲಿಸಿದ ಸಮಯ","not_found":"ಈ ಸಂಖ್ಯೆಯ ದೂರು ಕಂಡುಬಂದಿಲ್ಲ.",
"admin":"ನಿರ್ವಾಹಕ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್","admin_password":"ನಿರ್ವಾಹಕ ಗುಪ್ತಪದ","login":"ಲಾಗಿನ್","logout":"ಲಾಗ್ ಔಟ್",
"admin_missing":"ನಿರ್ವಾಹಕ ಗುಪ್ತಪದವನ್ನು Streamlit Secrets ನಲ್ಲಿ ಹೊಂದಿಸಿ.",
"wrong_password":"ತಪ್ಪಾದ ಗುಪ್ತಪದ.","total":"ಒಟ್ಟು ದೂರುಗಳು","awaiting":"ಪರಿಶೀಲನೆಗಾಗಿ ಕಾಯುತ್ತಿದೆ",
"critical":"ಅತ್ಯಂತ ತುರ್ತು","records":"ದೂರು ದಾಖಲೆಗಳು","download":"ದೂರು ದಾಖಲೆಗಳನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ",
"update":"ದೂರಿನ ಸ್ಥಿತಿಯನ್ನು ಬದಲಾಯಿಸಿ","select_id":"ದೂರು ಸಂಖ್ಯೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ","new_status":"ಹೊಸ ಸ್ಥಿತಿ",
"under_review":"ಪರಿಶೀಲನೆಯಲ್ಲಿದೆ","in_progress":"ಪ್ರಗತಿಯಲ್ಲಿದೆ","resolved":"ಪರಿಹರಿಸಲಾಗಿದೆ","rejected":"ತಿರಸ್ಕರಿಸಲಾಗಿದೆ",
"save_status":"ಸ್ಥಿತಿ ಉಳಿಸಿ","updated":"ದೂರಿನ ಸ್ಥಿತಿ ನವೀಕರಿಸಲಾಗಿದೆ.","none":"ಇನ್ನೂ ಯಾವುದೇ ದೂರು ಸಲ್ಲಿಸಲಾಗಿಲ್ಲ.",
"save_error":"ದೂರನ್ನು ಉಳಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.","general":"ಸಾಮಾನ್ಯ",
"not_provided":"ನಮೂದಿಸಿಲ್ಲ","water":"ನೀರು","drainage":"ಚರಂಡಿ","garbage":"ಕಸ",
"road":"ರಸ್ತೆ","streetlight":"ಬೀದಿ ದೀಪ","electricity":"ವಿದ್ಯುತ್","safety":"ಸುರಕ್ಷತೆ",
"water_dept":"ನೀರು ಸರಬರಾಜು ಇಲಾಖೆ","drain_dept":"ಚರಂಡಿ ಇಲಾಖೆ",
"waste_dept":"ತ್ಯಾಜ್ಯ ನಿರ್ವಹಣಾ ಇಲಾಖೆ","road_dept":"ರಸ್ತೆ ಮತ್ತು ಸಾರ್ವಜನಿಕ ಕಾಮಗಾರಿ ಇಲಾಖೆ",
"electric_dept":"ವಿದ್ಯುತ್ ಇಲಾಖೆ","safety_dept":"ಸಾರ್ವಜನಿಕ ಸುರಕ್ಷತಾ ಇಲಾಖೆ",
"general_dept":"ಸಾಮಾನ್ಯ ಆಡಳಿತ","low":"ಕಡಿಮೆ","medium":"ಮಧ್ಯಮ","high":"ಹೆಚ್ಚು",
"complaint_nav":"ನಾಗರಿಕ ಸೇವೆಗಳು"
},
"தமிழ்": {
"app_name":"குடிமக்கள் குரல் 360","tagline":"செயற்கை நுண்ணறிவு சார்ந்த சமூக தாக்கத் தளம்",
"motto":"நகரங்களை பாதுகாப்பாகவும் தூய்மையாகவும் சிறப்பாகவும் மாற்றுவோம்.","settings":"அமைப்புகள்",
"language":"மொழி","dark":"இருண்ட தீம்","home":"முகப்பு","report":"புகார் அளிக்கவும்",
"track":"புகாரை கண்காணிக்கவும்","navigation":"வழிசெலுத்தல்","welcome":"குடிமக்கள் குரல் 360க்கு வரவேற்கிறோம்!",
"intro":"குடிமக்கள் பிரச்சினைகளை பதிவு செய்து கண்காணிக்கும் எளிய தளம்.",
"intro2":"உள்ளூர் பிரச்சினைகளை பதிவு செய்து குறிப்பு எண்ணைப் பெற்று நிலையைப் பார்க்கவும்.",
"easy":"எளிய புகார்","demo":"செயல்விளக்கம்","categories":"பிரச்சினை வகைகள்","keyword":"தானியங்கி வகைப்படுத்தல்",
"tracking":"கண்காணிப்பு","by_id":"புகார் எண்ணைப் பயன்படுத்தி","how":"இது எவ்வாறு செயல்படுகிறது",
"step1":"1. பதிவு: பிரச்சினையையும் இடத்தையும் விவரிக்கவும்.",
"step2":"2. வகைப்படுத்தல்: பயன்பாடு வகையையும் முன்னுரிமையையும் பரிந்துரைக்கும்.",
"step3":"3. கண்காணிப்பு: புகார் எண்ணைப் பயன்படுத்தி நிலையைப் பார்க்கவும்.",
"demo_notice":"இது ஹேக்கத்தான் செயல்விளக்கம் மட்டுமே. உண்மையான அரசு துறைகளுக்கோ அவசர சேவைகளுக்கோ புகார் அனுப்பாது.",
"share":"குடிமக்கள் பிரச்சினையை இங்கே பதிவு செய்யவும்.","description":"பிரச்சினையை விவரிக்கவும்",
"description_hint":"உதாரணம்: கல்லூரி வாயிலருகே குப்பை அகற்றப்படவில்லை.",
"area":"பகுதி / இடம்","area_hint":"உதாரணம்: AIT வளாகம், சிக்கமகளூர்",
"photo":"புகைப்படம் இணைக்கவும் (விருப்பம்)","gps_title":"📍 உங்கள் தற்போதைய GPS இருப்பிடத்தைப் பயன்படுத்தவும்","gps_help":"இருப்பிட பொத்தானைத் தட்டி, உலாவிக்கு இருப்பிட அனுமதி வழங்கவும். GPS இருப்பிடம் புகாருடன் சேமிக்கப்படும்.","gps_found":"தற்போதைய GPS இருப்பிடம் பெறப்பட்டது.","gps_wait":"GPS இருப்பிடம் இன்னும் கிடைக்கவில்லை. பகுதி அல்லது அருகிலுள்ள அடையாளத்தை கைமுறையாக உள்ளிடலாம்.",
"submit":"புகார் சமர்ப்பிக்கவும்","empty":"புகார் விவரத்தை உள்ளிடவும்.",
"success":"புகார் வெற்றிகரமாக சமர்ப்பிக்கப்பட்டது!","receipt":"உங்கள் புகார் ரசீது",
"save_id":"பின்னர் நிலையைப் பார்க்க புகார் எண்ணைச் சேமிக்கவும்.",
"category":"வகை","priority":"முன்னுரிமை","status":"நிலை","submitted":"சமர்ப்பிக்கப்பட்டது",
"enter_id":"உங்கள் புகார் எண்ணை உள்ளிடவும்","track_button":"கண்காணிக்கவும்","enter_id_warning":"புகார் எண்ணை உள்ளிடவும்.",
"found":"புகார் பதிவு கிடைத்தது.","issue":"பிரச்சினை","department":"துறை","current_status":"தற்போதைய நிலை",
"submitted_at":"சமர்ப்பித்த நேரம்","not_found":"இந்த எண்ணில் புகார் கிடைக்கவில்லை.",
"admin":"நிர்வாகக் கட்டுப்பாட்டு பலகம்","admin_password":"நிர்வாக கடவுச்சொல்","login":"உள்நுழை","logout":"வெளியேறு",
"admin_missing":"Streamlit Secrets இல் ADMIN_PASSWORD அமைக்கவும்.",
"wrong_password":"தவறான கடவுச்சொல்.","total":"மொத்த புகார்கள்","awaiting":"மதிப்பாய்வுக்காக காத்திருக்கிறது",
"critical":"மிக அவசரம்","records":"புகார் பதிவுகள்","download":"புகார் பதிவுகளைப் பதிவிறக்கவும்",
"update":"புகார் நிலையைப் புதுப்பிக்கவும்","select_id":"புகார் எண்ணைத் தேர்ந்தெடுக்கவும்","new_status":"புதிய நிலை",
"under_review":"மதிப்பாய்வில்","in_progress":"செயல்பாட்டில்","resolved":"தீர்க்கப்பட்டது","rejected":"நிராகரிக்கப்பட்டது",
"save_status":"நிலை மாற்றத்தைச் சேமிக்கவும்","updated":"புகார் நிலை புதுப்பிக்கப்பட்டது.","none":"இதுவரை புகார்கள் எதுவும் இல்லை.",
"save_error":"புகாரைச் சேமிக்க முடியவில்லை. மீண்டும் முயற்சிக்கவும்.","general":"பொது",
"not_provided":"வழங்கப்படவில்லை","water":"நீர்","drainage":"வடிகால்","garbage":"குப்பை",
"road":"சாலை","streetlight":"தெருவிளக்கு","electricity":"மின்சாரம்","safety":"பாதுகாப்பு",
"water_dept":"குடிநீர் வழங்கல் துறை","drain_dept":"வடிகால் துறை",
"waste_dept":"கழிவு மேலாண்மை துறை","road_dept":"சாலை மற்றும் பொதுப்பணி துறை",
"electric_dept":"மின்சாரத் துறை","safety_dept":"பொது பாதுகாப்புத் துறை",
"general_dept":"பொது நிர்வாகம்","low":"குறைவு","medium":"நடுத்தரம்","high":"அதிகம்",
"complaint_nav":"குடிமக்கள் சேவைகள்"
},
"हिन्दी": {
"app_name":"नागरिक स्पंदन 360","tagline":"एआई-संचालित सामाजिक प्रभाव मंच",
"motto":"अपने शहरों को सुरक्षित, स्वच्छ और बेहतर बनाएं।","settings":"सेटिंग्स",
"language":"भाषा","dark":"डार्क थीम","home":"होम","report":"शिकायत दर्ज करें",
"track":"शिकायत ट्रैक करें","navigation":"नेविगेशन","welcome":"नागरिक स्पंदन 360 में आपका स्वागत है!",
"intro":"नागरिक समस्याओं को दर्ज करने और ट्रैक करने का सरल मंच।",
"intro2":"स्थानीय समस्याएं दर्ज करें, संदर्भ संख्या पाएं और स्थिति देखें।",
"easy":"आसान रिपोर्टिंग","demo":"डेमो पोर्टल","categories":"समस्या श्रेणियां","keyword":"स्वचालित वर्गीकरण",
"tracking":"ट्रैकिंग","by_id":"शिकायत संख्या से","how":"यह कैसे काम करता है",
"step1":"1. रिपोर्ट करें: समस्या और उसका स्थान बताएं।",
"step2":"2. वर्गीकृत करें: ऐप श्रेणी और प्राथमिकता सुझाता है।",
"step3":"3. ट्रैक करें: शिकायत संख्या से स्थिति देखें।",
"demo_notice":"यह केवल हैकथॉन डेमो है। यह वास्तविक सरकारी विभागों या आपातकालीन सेवाओं को शिकायत नहीं भेजता।",
"share":"नागरिक समस्या यहां दर्ज करें।","description":"समस्या का वर्णन करें",
"description_hint":"उदाहरण: कॉलेज गेट के पास कचरा नहीं उठाया गया है।",
"area":"क्षेत्र / स्थान","area_hint":"उदाहरण: AIT परिसर, चिकमगलूर",
"photo":"फोटो जोड़ें (वैकल्पिक)","gps_title":"📍 अपना वर्तमान GPS स्थान इस्तेमाल करें","gps_help":"स्थान बटन दबाएँ और ब्राउज़र को स्थान की अनुमति दें। GPS स्थान शिकायत के साथ सेव होगा।","gps_found":"वर्तमान GPS स्थान मिल गया।","gps_wait":"अभी GPS स्थान नहीं मिला। आप क्षेत्र या नज़दीकी जगह का नाम खुद लिख सकते हैं।",
"submit":"शिकायत जमा करें","empty":"कृपया शिकायत का विवरण लिखें।",
"success":"शिकायत सफलतापूर्वक दर्ज हुई!","receipt":"आपकी शिकायत रसीद",
"save_id":"स्थिति देखने के लिए शिकायत संख्या सुरक्षित रखें।",
"category":"श्रेणी","priority":"प्राथमिकता","status":"स्थिति","submitted":"जमा की गई",
"enter_id":"अपनी शिकायत संख्या दर्ज करें","track_button":"ट्रैक करें","enter_id_warning":"कृपया शिकायत संख्या दर्ज करें।",
"found":"शिकायत रिकॉर्ड मिल गया।","issue":"समस्या","department":"विभाग","current_status":"वर्तमान स्थिति",
"submitted_at":"जमा करने का समय","not_found":"इस संख्या से कोई शिकायत नहीं मिली।",
"admin":"व्यवस्थापक डैशबोर्ड","admin_password":"व्यवस्थापक पासवर्ड","login":"लॉगिन","logout":"लॉगआउट",
"admin_missing":"Streamlit Secrets में ADMIN_PASSWORD सेट करें।",
"wrong_password":"गलत पासवर्ड।","total":"कुल शिकायतें","awaiting":"समीक्षा की प्रतीक्षा",
"critical":"अत्यंत जरूरी","records":"शिकायत रिकॉर्ड","download":"शिकायत रिकॉर्ड डाउनलोड करें",
"update":"शिकायत की स्थिति अपडेट करें","select_id":"शिकायत संख्या चुनें","new_status":"नई स्थिति",
"under_review":"समीक्षा में","in_progress":"कार्य प्रगति पर","resolved":"हल हो गई","rejected":"अस्वीकृत",
"save_status":"स्थिति अपडेट सहेजें","updated":"शिकायत की स्थिति अपडेट हुई।","none":"अभी तक कोई शिकायत दर्ज नहीं हुई।",
"save_error":"शिकायत सहेजी नहीं जा सकी। फिर कोशिश करें।","general":"सामान्य",
"not_provided":"नहीं दिया गया","water":"पानी","drainage":"नाली","garbage":"कचरा",
"road":"सड़क","streetlight":"स्ट्रीट लाइट","electricity":"बिजली","safety":"सुरक्षा",
"water_dept":"जल आपूर्ति विभाग","drain_dept":"जल निकासी विभाग",
"waste_dept":"अपशिष्ट प्रबंधन विभाग","road_dept":"सड़क एवं लोक निर्माण विभाग",
"electric_dept":"बिजली विभाग","safety_dept":"सार्वजनिक सुरक्षा विभाग",
"general_dept":"सामान्य प्रशासन","low":"कम","medium":"मध्यम","high":"उच्च",
"complaint_nav":"नागरिक सेवाएं"
},
"मराठी": {
"app_name":"नागरिक स्पंदन 360","tagline":"एआय-आधारित सामाजिक प्रभाव मंच",
"motto":"आपली शहरे सुरक्षित, स्वच्छ आणि अधिक चांगली बनवूया.","settings":"सेटिंग्ज",
"language":"भाषा","dark":"डार्क थीम","home":"मुख्यपृष्ठ","report":"तक्रार नोंदवा",
"track":"तक्रार तपासा","navigation":"नेव्हिगेशन","welcome":"नागरिक स्पंदन 360 मध्ये स्वागत आहे!",
"intro":"नागरिकांच्या समस्या नोंदवण्यासाठी आणि तपासण्यासाठी सोपे व्यासपीठ.",
"intro2":"स्थानिक समस्या नोंदवा, संदर्भ क्रमांक मिळवा आणि स्थिती तपासा.",
"easy":"सोपे अहवाल","demo":"डेमो पोर्टल","categories":"समस्यांचे प्रकार","keyword":"स्वयंचलित वर्गीकरण",
"tracking":"ट्रॅकिंग","by_id":"तक्रार क्रमांक वापरून","how":"हे कसे कार्य करते",
"step1":"1. नोंदवा: समस्या आणि तिचे ठिकाण सांगा.",
"step2":"2. वर्गीकरण: अॅप प्रकार आणि प्राधान्य सुचवते.",
"step3":"3. तपासा: तक्रार क्रमांक वापरून स्थिती पाहा.",
"demo_notice":"हे फक्त हॅकाथॉन प्रात्यक्षिक आहे. तक्रारी प्रत्यक्ष सरकारी विभागांना किंवा आपत्कालीन सेवांना पाठवल्या जात नाहीत.",
"share":"नागरिक समस्या येथे नोंदवा.","description":"समस्येचे वर्णन करा",
"description_hint":"उदाहरण: महाविद्यालयाच्या प्रवेशद्वाराजवळ कचरा उचललेला नाही.",
"area":"परिसर / ठिकाण","area_hint":"उदाहरण: AIT कॅम्पस, चिकमंगळूर",
"photo":"फोटो जोडा (ऐच्छिक)","gps_title":"📍 तुमचे सध्याचे GPS स्थान वापरा","gps_help":"स्थान बटण दाबा आणि ब्राउझरला स्थानाची परवानगी द्या. GPS स्थान तक्रारीसोबत जतन केले जाईल.","gps_found":"सध्याचे GPS स्थान मिळाले.","gps_wait":"अजून GPS स्थान मिळालेले नाही. परिसर किंवा जवळची खूण स्वतः लिहू शकता.",
"submit":"तक्रार सबमिट करा","empty":"कृपया तक्रारीचे वर्णन लिहा.",
"success":"तक्रार यशस्वीरित्या नोंदवली!","receipt":"तुमची तक्रार पावती",
"save_id":"स्थिती तपासण्यासाठी तक्रार क्रमांक जतन करा.",
"category":"प्रकार","priority":"प्राधान्य","status":"स्थिती","submitted":"सबमिट केले",
"enter_id":"तुमचा तक्रार क्रमांक टाका","track_button":"तपासा","enter_id_warning":"कृपया तक्रार क्रमांक टाका.",
"found":"तक्रारीची नोंद सापडली.","issue":"समस्या","department":"विभाग","current_status":"सध्याची स्थिती",
"submitted_at":"नोंदवण्याची वेळ","not_found":"या क्रमांकाची तक्रार सापडली नाही.",
"admin":"प्रशासक डॅशबोर्ड","admin_password":"प्रशासक पासवर्ड","login":"लॉगिन","logout":"लॉगआउट",
"admin_missing":"Streamlit Secrets मध्ये ADMIN_PASSWORD सेट करा.",
"wrong_password":"चुकीचा पासवर्ड.","total":"एकूण तक्रारी","awaiting":"पुनरावलोकन प्रलंबित",
"critical":"अत्यंत तातडीचे","records":"तक्रार नोंदी","download":"तक्रार नोंदी डाउनलोड करा",
"update":"तक्रारीची स्थिती बदला","select_id":"तक्रार क्रमांक निवडा","new_status":"नवीन स्थिती",
"under_review":"पुनरावलोकन सुरू","in_progress":"काम सुरू","resolved":"निराकरण झाले","rejected":"नाकारले",
"save_status":"स्थिती जतन करा","updated":"तक्रारीची स्थिती अद्ययावत झाली.","none":"अद्याप कोणतीही तक्रार नोंदवलेली नाही.",
"save_error":"तक्रार जतन करता आली नाही. पुन्हा प्रयत्न करा.","general":"सामान्य",
"not_provided":"दिलेली नाही","water":"पाणी","drainage":"निचरा","garbage":"कचरा",
"road":"रस्ता","streetlight":"रस्त्यावरील दिवा","electricity":"वीज","safety":"सुरक्षा",
"water_dept":"पाणीपुरवठा विभाग","drain_dept":"निचरा विभाग",
"waste_dept":"कचरा व्यवस्थापन विभाग","road_dept":"रस्ते आणि सार्वजनिक बांधकाम विभाग",
"electric_dept":"वीज विभाग","safety_dept":"सार्वजनिक सुरक्षा विभाग",
"general_dept":"सामान्य प्रशासन","low":"कमी","medium":"मध्यम","high":"उच्च",
"complaint_nav":"नागरिक सेवा"
}
}

def tr(key):
    lang = st.session_state.get("language", "English")
    return T.get(lang, T["English"]).get(key, T["English"].get(key, key))

# -------------------- DATABASE --------------------
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id TEXT PRIMARY KEY, description TEXT NOT NULL, area TEXT,
            category TEXT, department TEXT, priority TEXT, status TEXT,
            latitude REAL, longitude REAL, photo_name TEXT, created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_complaint(r):
    conn = get_connection()
    conn.execute("""INSERT INTO complaints
        (id, description, area, category, department, priority, status,
         latitude, longitude, photo_name, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (r["id"], r["description"], r["area"], r["category"], r["department"],
         r["priority"], r["status"], r["latitude"], r["longitude"],
         r["photo_name"], r["created_at"]))
    conn.commit()
    conn.close()

def get_complaints():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM complaints ORDER BY created_at DESC", conn)
    conn.close()
    return df

def update_status(cid, status):
    conn = get_connection()
    conn.execute("UPDATE complaints SET status=? WHERE id=?", (status, cid))
    conn.commit()
    conn.close()

# Stored database values remain language-neutral English; display labels are translated.
CATEGORY_KEYS = {
    "Water":"water", "Drainage":"drainage", "Garbage":"garbage",
    "Road":"road", "Streetlight":"streetlight", "Electricity":"electricity",
    "Safety":"safety", "General":"general"
}
DEPARTMENT_KEYS = {
    "Water Supply Department":"water_dept", "Drainage Department":"drain_dept",
    "Waste Management Department":"waste_dept",
    "Roads and Public Works Department":"road_dept",
    "Electricity Department":"electric_dept",
    "Public Safety Department":"safety_dept",
    "General Administration":"general_dept"
}
STATUS_KEYS = {
    "Submitted":"submitted", "Under Review":"under_review",
    "In Progress":"in_progress", "Resolved":"resolved", "Rejected":"rejected"
}
PRIORITY_KEYS = {"Low":"low", "Medium":"medium", "High":"high", "Critical":"critical"}

KEYWORDS = {
    "Water": (["water", "leak", "pipe", "tap", "drinking", "supply", "contaminated"], "Water Supply Department"),
    "Drainage": (["drain", "sewage", "overflow", "drainage", "manhole"], "Drainage Department"),
    "Garbage": (["garbage", "waste", "dustbin", "trash", "litter", "collection"], "Waste Management Department"),
    "Road": (["road", "pothole", "street", "footpath", "sidewalk"], "Roads and Public Works Department"),
    "Streetlight": (["streetlight", "street light", "lamp", "light", "dark"], "Electricity Department"),
    "Electricity": (["electricity", "power", "wire", "transformer", "current"], "Electricity Department"),
    "Safety": (["unsafe", "accident", "danger", "signal", "traffic"], "Public Safety Department")
}

def classify_complaint(description):
    text = description.lower()
    # Personal safety reports take precedence over ordinary civic categories.
    safety_terms = ["abuse", "abusing", "abused", "assault", "violence", "violent",
                    "hitting", "hit her", "beating", "beating her", "molest", "molestation",
                    "harassment", "harassing", "stalking", "threat", "threatening",
                    "unsafe for a girl", "girl is being", "woman is being"]
    if any(term in text for term in safety_terms):
        return "Safety", "Public Safety Department"
    for category, (words, dept) in KEYWORDS.items():
        if any(word in text for word in words):
            return category, dept
    return "General", "General Administration"


def detect_priority(description):
    text = description.lower()
    # Treat reports of abuse/violence as urgent, rather than defaulting to Low.
    critical_terms = ["abuse", "abusing", "abused", "assault", "violence", "violent",
                      "hitting", "hit her", "beating", "molest", "molestation",
                      "physical attack", "being attacked", "in immediate danger",
                      "life threatening", "fire", "electric shock", "fallen wire",
                      "major accident", "collapse", "contaminated", "drinking water"]
    if any(term in text for term in critical_terms):
        return "Critical"
    if any(w in text for w in ["harassment", "harassing", "stalking", "threatening",
                               "threat", "unsafe", "overflow", "sewage", "burst pipe",
                               "no water", "blocked drain", "large pothole", "exposed wire"]):
        return "High"
    if any(w in text for w in ["pothole", "leak", "garbage", "broken", "not working"]):
        return "Medium"
    return "Low"

def apply_theme():
    if st.session_state.get("dark_theme", False):
        st.markdown("""<style>
        .stApp{background:#101827;color:#f5f7fb}
        [data-testid="stSidebar"]{background:#172235}
        div[data-testid="stMetric"]{background:#1c2b42;padding:14px;border-radius:12px}
        </style>""", unsafe_allow_html=True)
    else:
        st.markdown("""<style>
        .stApp{background:#f6f8fc}
        [data-testid="stSidebar"]{background:#ffffff}
        div[data-testid="stMetric"]{background:#ffffff;padding:14px;border-radius:12px}
        </style>""", unsafe_allow_html=True)

def show_header():
    st.markdown(
        f"""<div style="padding:18px;border-radius:16px;background:linear-gradient(110deg,#173b72,#2476a8);color:white;">
        <h1 style="margin:0;">🏙️ {tr('app_name')}</h1>
        <p style="margin:6px 0 0 0;">{tr('tagline')}</p>
        <p style="margin:2px 0 0 0;">{tr('motto')}</p></div>""",
        unsafe_allow_html=True
    )

def home_page():
    st.subheader("🏠 " + tr("welcome"))
    st.write(tr("intro"))
    st.write(tr("intro2"))
    a, b, c = st.columns(3)
    a.metric(tr("easy"), "24/7", tr("demo"))
    b.metric(tr("categories"), "7", tr("keyword"))
    c.metric(tr("tracking"), tr("track"), tr("by_id"))
    st.markdown("### " + tr("how"))
    st.markdown("\n".join([tr("step1"), tr("step2"), tr("step3")]))
    st.info(tr("demo_notice"))

def report_page():
    st.subheader("📝 " + tr("report"))
    st.write(tr("share"))
    st.markdown("**" + tr("gps_title") + "**")
    st.caption(tr("gps_help"))
    try:
        gps_location = streamlit_geolocation()
    except Exception:
        gps_location = None
    latitude = gps_location.get("latitude") if isinstance(gps_location, dict) else None
    longitude = gps_location.get("longitude") if isinstance(gps_location, dict) else None
    gps_confirmed = False
    if latitude is not None and longitude is not None:
        latitude, longitude = float(latitude), float(longitude)
        st.success(tr("gps_found"))
        accuracy = gps_location.get("accuracy")
        if accuracy is not None:
            st.caption(f"{tr('gps_accuracy')}: {accuracy} m")
        st.markdown("**" + tr("gps_map_title") + "**")
        map_df = pd.DataFrame({"latitude": [latitude], "longitude": [longitude]})
        st.map(map_df, latitude="latitude", longitude="longitude", zoom=16, use_container_width=True)
        st.caption(f"GPS coordinates: {latitude:.6f}, {longitude:.6f}")
        gps_confirmed = st.checkbox(tr("gps_confirm"), key="confirm_gps_location")
    else:
        st.info(tr("gps_wait"))

    with st.form("complaint_form", clear_on_submit=True):
        description = st.text_area(tr("description"), placeholder=tr("description_hint"), height=130)
        area = st.text_input(tr("area"), placeholder=tr("area_hint"))
        photo = st.file_uploader(tr("photo"), type=["png", "jpg", "jpeg"])
        submitted = st.form_submit_button(tr("submit"), use_container_width=True)

    if submitted:
        if not description.strip():
            st.error(tr("empty"))
        elif latitude is not None and longitude is not None and not gps_confirmed:
            st.warning(tr("gps_not_confirmed"))
        else:
            category, department = classify_complaint(description)
            priority = detect_priority(description)
            cid = "CP360-" + uuid.uuid4().hex[:8].upper()
            record = {
                "id": cid, "description": description.strip(),
                "area": area.strip() or tr("not_provided"),
                "category": category, "department": department,
                "priority": priority, "status": "Submitted",
                "latitude": latitude if latitude is not None and gps_confirmed else None,
                "longitude": longitude if longitude is not None and gps_confirmed else None,
                "photo_name": photo.name if photo else "",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            try:
                save_complaint(record)
                st.success(tr("success"))
                if category == "Safety" and priority == "Critical":
                    st.error(tr("safety_alert"))
                    st.caption(tr("safety_note"))
                st.markdown("### " + tr("receipt"))
                st.code(cid)
                x, y, z = st.columns(3)
                x.metric(tr("category"), tr(CATEGORY_KEYS.get(category, "general")))
                y.metric(tr("priority"), tr(PRIORITY_KEYS.get(priority, "low")))
                z.metric(tr("status"), tr("submitted"))
                st.info(tr("save_id"))
            except sqlite3.Error:
                st.error(tr("save_error"))

def track_page():
    st.subheader("🔎 " + tr("track"))
    cid = st.text_input(tr("enter_id"), placeholder="CP360-XXXXXXXX")
    if st.button(tr("track_button"), use_container_width=True):
        if not cid.strip():
            st.warning(tr("enter_id_warning"))
        else:
            conn = get_connection()
            row = conn.execute("SELECT * FROM complaints WHERE id=?", (cid.strip().upper(),)).fetchone()
            conn.close()
            if row:
                st.success(tr("found"))
                st.write(f"**{tr('enter_id')}:** {row['id']}")
                st.write(f"**{tr('issue')}:** {row['description']}")
                st.write(f"**{tr('area')}:** {row['area']}")
                st.write(f"**{tr('category')}:** {tr(CATEGORY_KEYS.get(row['category'], 'general'))}")
                st.write(f"**{tr('department')}:** {tr(DEPARTMENT_KEYS.get(row['department'], 'general_dept'))}")
                st.write(f"**{tr('priority')}:** {tr(PRIORITY_KEYS.get(row['priority'], 'low'))}")
                st.write(f"**{tr('current_status')}:** {tr(STATUS_KEYS.get(row['status'], 'submitted'))}")
                st.write(f"**{tr('submitted_at')}:** {row['created_at']}")
            else:
                st.error(tr("not_found"))

def admin_page():
    st.subheader("🛡️ " + tr("admin"))
    try:
        configured_password = st.secrets.get("ADMIN_PASSWORD", "")
    except Exception:
        configured_password = os.environ.get("ADMIN_PASSWORD", "")
    if not configured_password:
        st.warning(tr("admin_missing"))
        return
    if not st.session_state.get("admin_logged_in", False):
        password = st.text_input(tr("admin_password"), type="password")
        if st.button(tr("login"), use_container_width=True):
            if hmac.compare_digest(password, str(configured_password)):
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.error(tr("wrong_password"))
        return
    if st.button(tr("logout")):
        st.session_state.admin_logged_in = False
        st.rerun()

    df = get_complaints()
    if df.empty:
        st.info(tr("none"))
        return
    a, b, c = st.columns(3)
    a.metric(tr("total"), len(df))
    b.metric(tr("awaiting"), int((df["status"] == "Submitted").sum()))
    c.metric(tr("critical"), int((df["priority"] == "Critical").sum()))
    st.markdown("### " + tr("records"))
    display_df = df.copy()
    display_df["category"] = display_df["category"].map(lambda v: tr(CATEGORY_KEYS.get(v, "general")))
    display_df["department"] = display_df["department"].map(lambda v: tr(DEPARTMENT_KEYS.get(v, "general_dept")))
    display_df["priority"] = display_df["priority"].map(lambda v: tr(PRIORITY_KEYS.get(v, "low")))
    display_df["status"] = display_df["status"].map(lambda v: tr(STATUS_KEYS.get(v, "submitted")))
    column_labels = {
        "English": {"id": "Complaint ID", "description": "Description", "area": "Area",
                    "category": "Category", "department": "Department", "priority": "Priority",
                    "status": "Status", "latitude": "Latitude", "longitude": "Longitude",
                    "photo_name": "Photo", "created_at": "Submitted at"},
        "ಕನ್ನಡ": {"id": "ದೂರು ಸಂಖ್ಯೆ", "description": "ವಿವರಣೆ", "area": "ಸ್ಥಳ",
                  "category": "ವಿಭಾಗ", "department": "ಇಲಾಖೆ", "priority": "ಆದ್ಯತೆ",
                  "status": "ಸ್ಥಿತಿ", "latitude": "ಅಕ್ಷಾಂಶ", "longitude": "ರೇಖಾಂಶ",
                  "photo_name": "ಫೋಟೋ", "created_at": "ಸಲ್ಲಿಸಿದ ಸಮಯ"},
        "தமிழ்": {"id": "புகார் எண்", "description": "விவரம்", "area": "இடம்",
                  "category": "வகை", "department": "துறை", "priority": "முன்னுரிமை",
                  "status": "நிலை", "latitude": "அட்சரேகை", "longitude": "தீர்க்கரேகை",
                  "photo_name": "புகைப்படம்", "created_at": "சமர்ப்பித்த நேரம்"},
        "हिन्दी": {"id": "शिकायत संख्या", "description": "विवरण", "area": "स्थान",
                  "category": "श्रेणी", "department": "विभाग", "priority": "प्राथमिकता",
                  "status": "स्थिति", "latitude": "अक्षांश", "longitude": "देशांतर",
                  "photo_name": "फोटो", "created_at": "जमा करने का समय"},
        "मराठी": {"id": "तक्रार क्रमांक", "description": "वर्णन", "area": "ठिकाण",
                  "category": "प्रकार", "department": "विभाग", "priority": "प्राधान्य",
                  "status": "स्थिती", "latitude": "अक्षांश", "longitude": "रेखांश",
                  "photo_name": "फोटो", "created_at": "नोंदवण्याची वेळ"}
    }
    display_df = display_df.rename(columns=column_labels.get(st.session_state.language, column_labels["English"]))
    st.dataframe(display_df, use_container_width=True)
    st.download_button(tr("download"), data=df.to_csv(index=False).encode("utf-8"),
                       file_name="civicpulse_complaints.csv", mime="text/csv",
                       use_container_width=True)
    st.markdown("### " + tr("update"))
    ids = df["id"].astype(str).tolist()
    selected_id = st.selectbox(tr("select_id"), ids)
    current = df[df["id"] == selected_id].iloc[0]["status"]
    statuses = ["Submitted", "Under Review", "In Progress", "Resolved", "Rejected"]
    labels = [tr(STATUS_KEYS[s]) for s in statuses]
    chosen_label = st.selectbox(tr("new_status"), labels, index=statuses.index(current) if current in statuses else 0)
    new_status = statuses[labels.index(chosen_label)]
    if st.button(tr("save_status"), use_container_width=True):
        update_status(selected_id, new_status)
        st.success(tr("updated"))
        st.rerun()

def main():
    init_db()
    if "language" not in st.session_state:
        st.session_state.language = "English"
    if "dark_theme" not in st.session_state:
        st.session_state.dark_theme = False
    apply_theme()

    # Admin is kept separate from citizen navigation.
    if st.query_params.get("portal", "") == "admin":
        show_header()
        admin_page()
        return

    with st.sidebar:
        st.markdown("## ⚙️ " + tr("settings"))
        selected_language = st.selectbox(tr("language"), LANGUAGES,
                                         index=LANGUAGES.index(st.session_state.language))
        if selected_language != st.session_state.language:
            st.session_state.language = selected_language
            st.rerun()
        dark = st.toggle(tr("dark"), value=st.session_state.dark_theme)
        if dark != st.session_state.dark_theme:
            st.session_state.dark_theme = dark
            st.rerun()

    show_header()
    st.write("")
    st.caption(tr("complaint_nav"))
    page = st.radio(
        tr("navigation"),
        ["🏠 " + tr("home"), "📝 " + tr("report"), "🔎 " + tr("track")],
        horizontal=True, label_visibility="collapsed"
    )
    if page == "🏠 " + tr("home"):
        home_page()
    elif page == "📝 " + tr("report"):
        report_page()
    else:
        track_page()

if __name__ == "__main__":
    main()
