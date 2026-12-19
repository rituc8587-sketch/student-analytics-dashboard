import streamlit as st
import pandas as pd
import plotly.express as px
import random

# Page configuration
st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Student Academic Performance & Attendance Dashboard")
st.write("An interactive analysis of student academic performance and attendance.")
st.info("Dataset: 60 illustrative sample student records created for this project. These are not actual college records.")

# --------------------------------
# 1. DATASET CREATION
# --------------------------------

random.seed(42)

data = []

for i in range(1, 61):
    data.append({
        "Student_ID": f"STU{i:03d}",
        "Department": random.choice([
            "Computer Science", "IT", "Data Science"
        ]),
        "Semester": random.choice([1, 2, 3, 4]),
        "Attendance": random.randint(45, 100),
        "Maths": random.randint(25, 95),
        "Electronics": random.randint(25, 95),
        "Computer Science": random.randint(25, 98)
    })

raw_df = pd.DataFrame(data)

# --------------------------------
# 2. DATA CLEANING AND VALIDATION
# --------------------------------

df = raw_df.copy()

required_columns = [
    "Student_ID", "Department", "Semester",
    "Attendance", "Maths", "Electronics",
    "Computer Science"
]

# Convert numeric columns
numeric_columns = [
    "Attendance", "Maths",
    "Electronics", "Computer Science"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Count missing values
missing_count = int(df[required_columns].isna().sum().sum())

# Count duplicate records
duplicate_count = int(df.duplicated().sum())

# Check invalid marks and attendance
invalid_mask = (
    ~df["Attendance"].between(0, 100) |
    ~df["Maths"].between(0, 100) |
    ~df["Electronics"].between(0, 100) |
    ~df["Computer Science"].between(0, 100)
)

invalid_count = int(invalid_mask.sum())

# Remove missing, duplicate and invalid records
df = df.dropna(subset=required_columns)
df = df.drop_duplicates()
df = df[
    df["Attendance"].between(0, 100) &
    df["Maths"].between(0, 100) &
    df["Electronics"].between(0, 100) &
    df["Computer Science"].between(0, 100)
]

# Calculate overall marks
subjects = ["Maths", "Electronics", "Computer Science"]

df["Overall_Marks"] = df[subjects].mean(axis=1)

# Pass rule: overall average marks >= 40
df["Result"] = df["Overall_Marks"].apply(
    lambda x: "Pass" if x >= 40 else "Fail"
)

# --------------------------------
# 3. DATA QUALITY REPORT
# --------------------------------

with st.expander("Data Cleaning and Validation Report"):
    st.write("The following checks were performed on the dataset.")

    st.write(f"Original records: {len(raw_df)}")
    st.write(f"Missing values found: {missing_count}")
    st.write(f"Duplicate records found: {duplicate_count}")
    st.write(f"Invalid records found: {invalid_count}")
    st.write(f"Valid records after cleaning: {len(df)}")

    st.write("Validation rules:")
    st.write("- Marks must be between 0 and 100.")
    st.write("- Attendance must be between 0 and 100.")
    st.write("- Missing and duplicate records are removed.")
    st.write("- Numeric columns are converted into numeric format.")

# --------------------------------
# 4. SIDEBAR FILTERS
# --------------------------------

st.sidebar.header("Dashboard Filters")

departments = st.sidebar.multiselect(
    "Select Department",
    options=sorted(df["Department"].unique()),
    default=sorted(df["Department"].unique())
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
    st.warning("No records found. Please change your filters.")
    st.stop()

# --------------------------------
# 5. KEY PERFORMANCE INDICATORS
# --------------------------------

total_students = filtered["Student_ID"].nunique()
average_marks = filtered["Overall_Marks"].mean()
pass_percentage = (
    (filtered["Result"] == "Pass").sum()
    / len(filtered) * 100
)
average_attendance = filtered["Attendance"].mean()

st.subheader("Key Performance Indicators")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Students", total_students)
c2.metric("Average Marks", f"{average_marks:.1f}%")
c3.metric("Pass Percentage", f"{pass_percentage:.1f}%")
c4.metric("Average Attendance", f"{average_attendance:.1f}%")

# --------------------------------
# 6. SUBJECT-WISE ANALYSIS
# --------------------------------

st.subheader("Subject-wise Average Marks")

subject_data = filtered[subjects].mean().reset_index()
subject_data.columns = ["Subject", "Average Marks"]

fig1 = px.bar(
    subject_data,
    x="Subject",
    y="Average Marks",
    color="Subject",
    title="Average Marks by Subject",
    text_auto=".1f"
)

fig1.update_yaxes(range=[0, 100])
st.plotly_chart(fig1, use_container_width=True)

# --------------------------------
# 7. PASS AND FAIL ANALYSIS
# --------------------------------

st.subheader("Pass and Fail Distribution")

result_data = (
    filtered["Result"]
    .value_counts()
    .reset_index()
)

result_data.columns = ["Result", "Count"]

fig2 = px.pie(
    result_data,
    names="Result",
    values="Count",
    title="Pass and Fail Distribution",
    hole=0.35
)

st.plotly_chart(fig2, use_container_width=True)

# --------------------------------
# 8. MARKS DISTRIBUTION
# --------------------------------

st.subheader("Overall Marks Distribution")

fig3 = px.histogram(
    filtered,
    x="Overall_Marks",
    nbins=10,
    title="Distribution of Overall Marks"
)

st.plotly_chart(fig3, use_container_width=True)

# --------------------------------
# 9. ATTENDANCE VS PERFORMANCE
# --------------------------------

st.subheader("Attendance vs Academic Performance")

fig4 = px.scatter(
    filtered,
    x="Attendance",
    y="Overall_Marks",
    color="Result",
    hover_data=["Student_ID"],
    title="Attendance vs Overall Marks"
)

st.plotly_chart(fig4, use_container_width=True)

# --------------------------------
# 10. DEPARTMENT COMPARISON
# --------------------------------

st.subheader("Department-wise Performance")

department_data = (
    filtered.groupby("Department")["Overall_Marks"]
    .mean()
    .reset_index()
)

fig5 = px.bar(
    department_data,
    x="Department",
    y="Overall_Marks",
    color="Department",
    title="Average Marks by Department",
    text_auto=".1f"
)

fig5.update_yaxes(range=[0, 100])
st.plotly_chart(fig5, use_container_width=True)

# --------------------------------
# 11. IMPORTANT INSIGHTS
# --------------------------------

st.subheader("Important Insights")

highest_subject = subject_data.loc[
    subject_data["Average Marks"].idxmax(), "Subject"
]

lowest_subject = subject_data.loc[
    subject_data["Average Marks"].idxmin(), "Subject"
]

highest_department = department_data.loc[
    department_data["Overall_Marks"].idxmax(), "Department"
]

st.write(
    f"1. The highest average marks were recorded in **{highest_subject}**."
)

st.write(
    f"2. The lowest average marks were recorded in **{lowest_subject}**."
)

st.write(
    f"3. **{highest_department}** has the highest average overall marks among the selected departments."
)

# --------------------------------
# 12. STUDENT DATA TABLE
# --------------------------------

st.subheader("Student Data Table")

st.dataframe(
    filtered.round(2),
    use_container_width=True
)

st.caption(
    "Pass criteria: overall average marks of 40 or above. "
    "All figures are based on illustrative sample data."
)
