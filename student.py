import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3

# ====================================================
# TITLE
# ====================================================

st.title("Student Performance Analytics and Management System")

# ====================================================
# LOAD DATASET
# ====================================================

df = pd.read_csv("StudentPerformanceReport.csv")

# ====================================================
# PART 1 : NUMPY + PANDAS
# ====================================================

st.header("Part 1 : NumPy and Pandas Analysis")

# Display first 10 records
st.subheader("First 10 Student Records")
st.dataframe(df.head(10))

# Dataset Information
st.subheader("Dataset Information")

info_df = pd.DataFrame({
    "Column Name": df.columns,
    "Data Type": df.dtypes.astype(str)
})

st.dataframe(info_df)

# Missing Values
st.subheader("Missing Values")

missing_df = pd.DataFrame({
    "Column": df.columns,
    "Missing Values": df.isnull().sum().values
})

st.dataframe(missing_df)

# Handle missing values

numeric_cols = df.select_dtypes(include=np.number).columns

for col in numeric_cols:
    df[col].fillna(df[col].mean(), inplace=True)

categorical_cols = df.select_dtypes(exclude=np.number).columns

for col in categorical_cols:
    df[col].fillna(df[col].mode()[0], inplace=True)

# NumPy Calculations

mean_score = np.mean(df["Exam_Score"])
median_score = np.median(df["Exam_Score"])
std_score = np.std(df["Exam_Score"])

min_hours = np.min(df["Hours_Studied"])
max_hours = np.max(df["Hours_Studied"])

students_above_80 = np.sum(df["Exam_Score"] > 80)

st.subheader("Statistical Analysis")

st.write("Mean Exam Score:", round(mean_score, 2))
st.write("Median Exam Score:", round(median_score, 2))
st.write("Standard Deviation:", round(std_score, 2))
st.write("Minimum Hours Studied:", min_hours)
st.write("Maximum Hours Studied:", max_hours)
st.write("Students Scoring Above 80:", students_above_80)

# New Columns

df["Study_Efficiency"] = (
    df["Exam_Score"] /
    df["Hours_Studied"]
)

df["Performance_Category"] = np.where(
    df["Exam_Score"] >= 80,
    "Excellent",
    np.where(
        df["Exam_Score"] >= 60,
        "Good",
        "Needs Improvement"
    )
)

st.subheader("Dataset with New Columns")

st.dataframe(
    df[
        [
            "Hours_Studied",
            "Exam_Score",
            "Study_Efficiency",
            "Performance_Category"
        ]
    ].head(10)
)

# ====================================================
# PART 2 : VISUALIZATION
# ====================================================

st.header("Part 2 : Data Exploration and Visualization")

# Sidebar Filters

st.sidebar.header("Filters")

gender_filter = st.sidebar.multiselect(
    "Gender",
    df["Gender"].unique(),
    default=df["Gender"].unique()
)

parent_filter = st.sidebar.multiselect(
    "Parental Involvement",
    df["Parental_Involvement"].unique(),
    default=df["Parental_Involvement"].unique()
)

resource_filter = st.sidebar.multiselect(
    "Access To Resources",
    df["Access_to_Resources"].unique(),
    default=df["Access_to_Resources"].unique()
)

motivation_filter = st.sidebar.multiselect(
    "Motivation Level",
    df["Motivation_Level"].unique(),
    default=df["Motivation_Level"].unique()
)

filtered_df = df[
    (df["Gender"].isin(gender_filter)) &
    (df["Parental_Involvement"].isin(parent_filter)) &
    (df["Access_to_Resources"].isin(resource_filter)) &
    (df["Motivation_Level"].isin(motivation_filter))
]

# Overall Statistics

st.subheader("Overall Statistics")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Average Exam Score",
    round(filtered_df["Exam_Score"].mean(), 2)
)

col2.metric(
    "Average Attendance",
    round(filtered_df["Attendance"].mean(), 2)
)

col3.metric(
    "Average Study Hours",
    round(filtered_df["Hours_Studied"].mean(), 2)
)

# Bar Chart

st.subheader("Average Exam Score by Gender")

fig, ax = plt.subplots()

filtered_df.groupby("Gender")["Exam_Score"].mean().plot(
    kind="bar",
    color="skyblue",
    ax=ax
)

ax.set_ylabel("Average Exam Score")

st.pyplot(fig)

# Pie Chart

st.subheader("Distribution of Performance Categories")

fig, ax = plt.subplots()

filtered_df["Performance_Category"].value_counts().plot(
    kind="pie",
    autopct="%1.1f%%",
    ax=ax
)

ax.set_ylabel("")

st.pyplot(fig)

# Histogram

st.subheader("Distribution of Examination Scores")

fig, ax = plt.subplots()

ax.hist(
    filtered_df["Exam_Score"],
    bins=10,
    color="orange"
)

ax.set_xlabel("Exam Score")
ax.set_ylabel("Frequency")

st.pyplot(fig)

# Scatter Plot

st.subheader("Hours Studied vs Exam Score")

fig, ax = plt.subplots()

ax.scatter(
    filtered_df["Hours_Studied"],
    filtered_df["Exam_Score"],
    color="green"
)

ax.set_xlabel("Hours Studied")
ax.set_ylabel("Exam Score")

st.pyplot(fig)

# Comparative Summary Table

st.subheader(
    "Average Exam Scores Based on Parental Involvement"
)

summary = filtered_df.groupby(
    "Parental_Involvement"
)["Exam_Score"].mean().reset_index()

st.dataframe(summary)

# Download CSV

csv = filtered_df.to_csv(index=False)

st.download_button(
    "Download Filtered Records",
    csv,
    "Filtered_Students.csv",
    "text/csv"
)

# ====================================================
# PART 3 : SQLITE + CRUD
# ====================================================

st.header("Part 3 : Database Management System")

conn = sqlite3.connect(
    "student_performance.db",
    check_same_thread=False
)

cursor = conn.cursor()

# Create Table

cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
StudentID INTEGER PRIMARY KEY,
Gender TEXT,
Hours_Studied REAL,
Attendance REAL,
Exam_Score REAL
)
""")

conn.commit()

# Insert Data Once

count = cursor.execute(
    "SELECT COUNT(*) FROM students"
).fetchone()[0]

if count == 0:

    for i, row in df.iterrows():

        cursor.execute("""
        INSERT INTO students
        (StudentID, Gender, Hours_Studied, Attendance, Exam_Score)
        VALUES(?,?,?,?,?)
        """,
                       (
                           i + 1,
                           row["Gender"],
                           row["Hours_Studied"],
                           row["Attendance"],
                           row["Exam_Score"]
                       ))

    conn.commit()

# CRUD Menu

menu = st.selectbox(
    "Choose Operation",
    [
        "Create",
        "Read",
        "Update",
        "Delete",
        "Search"
    ]
)

# CREATE

if menu == "Create":

    st.subheader("Add Student")

    gender = st.text_input("Gender")

    hours = st.number_input(
        "Hours Studied",
        min_value=0.0
    )

    attendance = st.number_input(
        "Attendance",
        min_value=0.0
    )

    score = st.number_input(
        "Exam Score",
        min_value=0.0
    )

    if st.button("Add Student"):

        cursor.execute("""
        INSERT INTO students
        (Gender, Hours_Studied, Attendance, Exam_Score)
        VALUES(?,?,?,?)
        """,
                       (
                           gender,
                           hours,
                           attendance,
                           score
                       ))

        conn.commit()

        st.success("Student Added Successfully")

# READ

elif menu == "Read":

    st.subheader("Student Records")

    records = pd.read_sql_query(
        "SELECT * FROM students",
        conn
    )

    st.dataframe(records)

# UPDATE

elif menu == "Update":

    st.subheader("Update Student")

    sid = st.number_input(
        "Student ID",
        min_value=1
    )

    gender = st.text_input("New Gender")

    hours = st.number_input(
        "New Hours Studied",
        min_value=0.0
    )

    attendance = st.number_input(
        "New Attendance",
        min_value=0.0
    )

    score = st.number_input(
        "New Exam Score",
        min_value=0.0
    )

    if st.button("Update Student"):

        cursor.execute("""
        UPDATE students
        SET Gender=?,
            Hours_Studied=?,
            Attendance=?,
            Exam_Score=?
        WHERE StudentID=?
        """,
                       (
                           gender,
                           hours,
                           attendance,
                           score,
                           sid
                       ))

        conn.commit()

        st.success("Record Updated Successfully")

# DELETE

elif menu == "Delete":

    st.subheader("Delete Student")

    sid = st.number_input(
        "Student ID To Delete",
        min_value=1
    )

    if st.button("Delete Student"):

        cursor.execute("""
        DELETE FROM students
        WHERE StudentID=?
        """,
                       (sid,)
                       )

        conn.commit()

        st.success("Record Deleted Successfully")

# SEARCH

elif menu == "Search":

    st.subheader("Search Student")

    sid = st.number_input(
        "Enter Student ID",
        min_value=1
    )

    if st.button("Search"):

        cursor.execute("""
        SELECT * FROM students
        WHERE StudentID=?
        """,
                       (sid,)
                       )

        record = cursor.fetchone()

        if record:

            st.write({
                "StudentID": record[0],
                "Gender": record[1],
                "Hours_Studied": record[2],
                "Attendance": record[3],
                "Exam_Score": record[4]
            })

        else:
            st.error("Student Not Found")
