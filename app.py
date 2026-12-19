import streamlit as st
import pandas as pd
import plotly.express as px
import random

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Student Academic Performance & Attendance Dashboard")
st.write("Analysis of student marks and attendance using Python.")
st.info("Note: This project uses illustrative sample data, not actual college records.")

# Generate sample data
random.seed(42)

data = []

for i in range(1, 61):
    data.append({
        "Student_ID": f"STU{i:03d}",
        "Department": random.choice(["Computer Science", "IT", "Data Science"]),
        "Semester": random.choice([1, 2, 3, 4]),
        "Attendance": random.randint(45, 100),
        "Maths": random.randint(25, 95),
        "Electronics": random.randint(25, 95),
        "Computer Science": random.randint(25, 98)
    })

df = pd.DataFrame(data)

# Data cleaning
df = df.drop_duplicates()
df = df.dropna()

subjects = ["Maths", "Electronics", "Computer Science"]
df["Overall_Marks"] = df[subjects].mean(axis=1)
df["Result"] = df["Overall_Marks"].apply(
    lambda x: "Pass" if x >= 40 else "Fail"
)

# Sidebar filters
st.sidebar.header("Dashboard Filters")

departments = st.sidebar.multiselect(
    "Select Department",
    options=df["Department"].unique(),
    default=list(df["Department"].unique())
)

semesters = st.sidebar.multiselect(
    "Select Semester",
    options=sorted(df["Semester"].unique()),
    default=sorted(df["Semester"].unique())
)

filtered = df[
    (df["Department"].isin(departments)) &
    (df["Semester"].isin(semesters))
]

if filtered.empty:
    st.warning("No data available. Please change the filters.")
    st.stop()

# KPI calculations
total_students = filtered["Student_ID"].nunique()
average_marks = filtered["Overall_Marks"].mean()
pass_percentage = (filtered["Result"] == "Pass").mean() * 100
average_attendance = filtered["Attendance"].mean()

st.subheader("Key Performance Indicators")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Students", total_students)
c2.metric("Average Marks", f"{average_marks:.1f}%")
c3.metric("Pass Percentage", f"{pass_percentage:.1f}%")
c4.metric("Average Attendance", f"{average_attendance:.1f}%")

# Subject-wise average marks
st.subheader("Subject-wise Average Marks")

subject_data = filtered[subjects].mean().reset_index()
subject_data.columns = ["Subject", "Average Marks"]

fig1 = px.bar(
    subject_data,
    x="Subject",
    y="Average Marks",
    color="Subject",
    title="Average Marks by Subject"
)
st.plotly_chart(fig1, use_container_width=True)

# Pass and fail distribution
st.subheader("Pass and Fail Distribution")

result_data = filtered["Result"].value_counts().reset_index()
result_data.columns = ["Result", "Count"]

fig2 = px.pie(
    result_data,
    names="Result",
    values="Count",
    title="Student Pass and Fail Percentage",
    hole=0.35
)
st.plotly_chart(fig2, use_container_width=True)

# Marks distribution
st.subheader("Overall Marks Distribution")

fig3 = px.histogram(
    filtered,
    x="Overall_Marks",
    nbins=10,
    title="Distribution of Overall Marks"
)
st.plotly_chart(fig3, use_container_width=True)

# Attendance and marks relationship
st.subheader("Attendance vs Overall Marks")

fig4 = px.scatter(
    filtered,
    x="Attendance",
    y="Overall_Marks",
    color="Result",
    hover_data=["Student_ID"],
    title="Attendance and Academic Performance"
)
st.plotly_chart(fig4, use_container_width=True)

# Insights
st.subheader("Important Insights")

highest_subject = subject_data.loc[
    subject_data["Average Marks"].idxmax(), "Subject"
]
lowest_subject = subject_data.loc[
    subject_data["Average Marks"].idxmin(), "Subject"
]

st.write(f"1. Students scored the highest average marks in **{highest_subject}**.")
st.write(f"2. Students scored the lowest average marks in **{lowest_subject}**.")
st.write(f"3. The average attendance of the selected students is **{average_attendance:.1f}%**.")

# Data table
st.subheader("Student Data Table")
st.dataframe(filtered, use_container_width=True)

st.caption("Pass rule used in this dashboard: overall average marks of 40 or above.")
