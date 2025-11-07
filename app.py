import streamlit as st
import pandas as pd

# Timetable data
sem1_data = [
    ["10.00 - 11.00", "P5\nL2, RJ", "Library/Mentoring", "P2", "P5", "RL"],
    ["11.00 - 12.00", "P3\nRJ", "P1\nHP", "P3\nRJ", "P4\nJD", ""],
    ["12.00 - 01.00", "P1\nHP", "P5\nRL", "P5\nRL", "P2\nCK", "P1\nHP"],
    ["01.00 - 02.00", "Lunch break", "Lunch break", "Lunch break", "Lunch break", "Lunch break"],
    ["02.00 - 03.00", "P2\nCK", "P4\nJD", "L1\nHP", "P4\nCK", "P2\nJD"],
    ["03.00 - 04.00", "Library/Mentoring", "P3\nRJ", "Library/Mentoring", "Library/Mentoring", "Library/Mentoring"],
]

sem3_data = [
    ["10.00 - 11.00", "P2\nPC", "P2\nPC", "L4\nPC/RJ", "P2\nPC", "Library/Mentoring"],
    ["11.00 - 12.00", "P3\nRK", "P3\nRK", "P5\nHP", "P5\nHP", ""],
    ["12.00 - 01.00", "P1\nTK", "P4\nPC", "P4\nRJ", "P4\nRJ", "P4\nRJ"],
    ["01.00 - 02.00", "Lunch break", "Lunch break", "Lunch break", "Lunch break", "Lunch break"],
    ["02.00 - 03.00", "", "L5\nHP", "L2\nPC", "P1\nTK", "L1\nTK", "L3\nRK"],
    ["03.00 - 04.00", "P3\nRK", "", "", "", ""],
    ["04.00 - 05.00", "Library/Mentoring", "P4\nPC", "Library/Mentoring", "P1\nTK", "P5\nHP"],
]

days = ["Time", "MON", "TUE", "WED", "THU", "FRI"]

# Faculty mapping
faculty_map = {
    "Mr. Harsh Panchal": ["HP"],
    "Mr. Charudatta Korde": ["CK"],
    "Dr. Raj Kumar Jaiswal": ["RJ"],
    "Dr. Jovi D'Silva": ["JD"],
    "Dr. Rakhee Lohia": ["RL"],
    "Mr. T K Gundoor": ["TK"],
    "Dr. Panem Charanarur": ["PC"],
    "Dr. Ranji Kolakr": ["RK"],
}

# Function to filter by faculty
def filter_by_faculty(data, faculty_codes):
    df = pd.DataFrame(data, columns=days)
    for i in range(1, len(df.columns)):
        df.iloc[:, i] = df.iloc[:, i].apply(lambda cell: cell if any(code in str(cell) for code in faculty_codes) else "")
    return df

# Streamlit UI
st.title("MSc DFIS Timetable Viewer (2025–26)")

st.sidebar.header("Select Options")
view_option = st.sidebar.radio("View", ["Full Timetable", "Faculty-wise Timetable"])

semester = st.sidebar.selectbox("Select Semester", ["Semester I", "Semester III"])

if semester == "Semester I":
    timetable_data = sem1_data
else:
    timetable_data = sem3_data

if view_option == "Full Timetable":
    st.subheader(f"{semester} - Full Timetable")
    df = pd.DataFrame(timetable_data, columns=days)
    st.dataframe(df, use_container_width=True)

else:
    faculty_name = st.sidebar.selectbox("Select Faculty", list(faculty_map.keys()))
    codes = faculty_map[faculty_name]
    filtered_df = filter_by_faculty(timetable_data, codes)
    st.subheader(f"{semester} - Timetable for {faculty_name}")
    st.dataframe(filtered_df, use_container_width=True)
