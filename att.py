import streamlit as st
import pandas as pd
import qrcode
from io import BytesIO
import os
import uuid
from datetime import datetime

# Files
SESSIONS_FILE = "sessions.csv"
ATTENDANCE_FILE = "attendance_records.xlsx"

st.set_page_config(page_title="QR Attendance", layout="centered")

# Helpers
def ensure_files():
    if not os.path.exists(SESSIONS_FILE):
        pd.DataFrame(columns=["session_id","class_name","date","time","created_at"]).to_csv(SESSIONS_FILE,index=False)
    if not os.path.exists(ATTENDANCE_FILE):
        pd.DataFrame(columns=["session_id","class_name","date","time","name","email","marked_at"]).to_excel(ATTENDANCE_FILE,index=False)

def load_sessions():
    try:
        return pd.read_csv(SESSIONS_FILE)
    except Exception:
        return pd.DataFrame(columns=["session_id","class_name","date","time","created_at"])

def save_session(session):
    df = load_sessions()
    df = pd.concat([df, pd.DataFrame([session])], ignore_index=True)
    df.to_csv(SESSIONS_FILE, index=False)

def append_attendance(row):
    if os.path.exists(ATTENDANCE_FILE):
        try:
            df = pd.read_excel(ATTENDANCE_FILE)
        except Exception:
            df = pd.DataFrame(columns=["session_id","class_name","date","time","name","email","marked_at"])
    else:
        df = pd.DataFrame(columns=["session_id","class_name","date","time","name","email","marked_at"])
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_excel(ATTENDANCE_FILE, index=False)

def generate_session_id():
    return uuid.uuid4().hex[:8].upper()

def make_qr(data: str):
    img = qrcode.make(data)
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

# Ensure storage files exist
ensure_files()

# Layout
st.title("📚 Streamlit QR Attendance")
mode = st.sidebar.radio("Mode", ["Admin","Student"])

# Updated: using st.query_params (experimental_get_query_params deprecated)
query_params = st.query_params
param_session = query_params.get("session") if query_params else None

if mode == "Admin":
    st.header("Admin — Create Attendance Session")

    with st.form("create_session"):
        class_name = st.text_input("Class / Course name", placeholder="e.g. CS101 - Digital Forensics")
        date = st.date_input("Date", value=datetime.today())
        time = st.time_input("Time", value=datetime.now().time())
        base_url = st.text_input("App base URL (used to build QR link)", value="https://your-app-url.com")
        submit = st.form_submit_button("Create session & generate QR")

    if submit:
        if not class_name:
            st.error("Please enter a class name.")
        else:
            session_id = generate_session_id()
            created_at = datetime.now().isoformat()
            session = {
                "session_id": session_id,
                "class_name": class_name,
                "date": date.isoformat(),
                "time": time.strftime("%H:%M:%S"),
                "created_at": created_at
            }
            save_session(session)
            link = f"{base_url.rstrip('/')}/?session={session_id}"
            st.success("Session created ✨")
            st.write("**Session ID:**", session_id)
            st.write("**Share this link or QR with students:**")
            st.write(link)

            qr_img = make_qr(link)
            st.image(qr_img, caption="Scan this QR to open the attendance form", use_column_width=False)
            st.download_button("Download QR (PNG)", data=qr_img.getvalue(), file_name=f"qr_{session_id}.png", mime="image/png")

    st.markdown("---")
    st.subheader("Existing sessions")
    sessions = load_sessions()
    if sessions.empty:
        st.info("No sessions found. Create one above.")
    else:
        try:
            st.dataframe(sessions.sort_values('created_at', ascending=False))
        except Exception:
            st.dataframe(sessions)

    st.markdown("---")
    st.subheader("Attendance Records")
    if os.path.exists(ATTENDANCE_FILE):
        try:
            att = pd.read_excel(ATTENDANCE_FILE)
            st.dataframe(att.sort_values('marked_at', ascending=False))
            towrite = BytesIO()
            att.to_excel(towrite, index=False)
            towrite.seek(0)
            st.download_button("Download attendance (Excel)", data=towrite.getvalue(), file_name="attendance_records.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        except Exception:
            st.info("No attendance recorded yet or file is corrupted.")
    else:
        st.info("No attendance recorded yet.")

else:
    st.header("Student — Mark Attendance")
    st.write("If you opened this from a QR code, the session will be pre-filled.")

    session_id = param_session or st.text_input("Enter Session ID (or scan QR to open this page with session parameter)")

    if session_id:
        sessions = load_sessions()
        matched = sessions[sessions['session_id'] == session_id]
        if matched.empty:
            st.error("Session not found. Please check Session ID or contact your instructor.")
        else:
            row = matched.iloc[0]
            st.markdown(f"**Class:** {row['class_name']}  \n**Date:** {row['date']}  \n**Time:** {row['time']}")

            with st.form("mark_attendance"):
                name = st.text_input("Full name")
                email = st.text_input("Email")
                submitted = st.form_submit_button("Mark Present")

            if submitted:
                if not name or not email:
                    st.error("Please provide both name and email.")
                else:
                    already_marked = False
                    if os.path.exists(ATTENDANCE_FILE):
                        try:
                            cur = pd.read_excel(ATTENDANCE_FILE)
                            if ((cur['session_id'] == session_id) & (cur['email'] == email)).any():
                                already_marked = True
                        except Exception:
                            pass

                    if already_marked:
                        st.warning("This email has already been marked present for this session.")
                    else:
                        marked_at = datetime.now().isoformat()
                        attendance_row = {
                            "session_id": session_id,
                            "class_name": row['class_name'],
                            "date": row['date'],
                            "time": row['time'],
                            "name": name,
                            "email": email,
                            "marked_at": marked_at
                        }
                        append_attendance(attendance_row)
                        st.success("Attendance recorded. Thank you!")
    else:
        st.info("Please scan the session QR code or enter the Session ID provided by your instructor.")

st.markdown("\n---\n*This app stores sessions in `sessions.csv` and attendance in `attendance_records.xlsx` in the app folder.*")
