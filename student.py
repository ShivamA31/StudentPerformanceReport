import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3

st.title("Student Performance Analytics and Management System")

student_data = pd.read_csv("StudentPerformanceReport.csv")

st.header("Part 1 : NumPy and Pandas Analysis")
st.subheader("First 10 Student Records")
st.dataframe(student_data.head(10))
st.subheader("Dataset Information")

dataset_info = pd.DataFrame({
    "Column Name": student_data.columns,
    "Data Type": student_data.dtypes.astype(str)
})

st.dataframe(dataset_info)
st.subheader("Missing Values")

missing_values = pd.DataFrame({
    "Column": student_data.columns,
    "Missing Values": student_data.isnull().sum().values
})

st.dataframe(missing_values)

numeric_columns = student_data.select_dtypes(include=np.number).columns

for column_name in numeric_columns:
    student_data[column_name].fillna(student_data[column_name].mean(), inplace=True)

category_columns = student_data.select_dtypes(exclude=np.number).columns

for column_name in category_columns:
    student_data[column_name].fillna(student_data[column_name].mode()[0], inplace=True)

st.subheader("After Handling Missing Values")

remaining_missing_values = pd.DataFrame({
    "Column": student_data.columns,
    "Missing Values": student_data.isnull().sum().values
})

st.dataframe(remaining_missing_values)

average_exam_score = np.mean(student_data["Exam_Score"])
median_exam_score = np.median(student_data["Exam_Score"])
exam_score_standard_deviation = np.std(student_data["Exam_Score"])

minimum_study_hours = np.min(student_data["Hours_Studied"])
maximum_study_hours = np.max(student_data["Hours_Studied"])

students_scoring_above_80 = np.sum(student_data["Exam_Score"] > 80)

st.subheader("Statistical Analysis")

st.write("Mean Exam Score:", round(average_exam_score, 2))
st.write("Median Exam Score:", round(median_exam_score, 2))
st.write("Standard Deviation:", round(exam_score_standard_deviation, 2))
st.write("Minimum Hours Studied:", minimum_study_hours)
st.write("Maximum Hours Studied:", maximum_study_hours)
st.write("Students Scoring Above 80:", students_scoring_above_80)

student_data["Study_Efficiency"] = (
    student_data["Exam_Score"] /
    student_data["Hours_Studied"]
)

student_data["Performance_Category"] = np.where(
    student_data["Exam_Score"] >= 80,
    "Excellent",
    np.where(
        student_data["Exam_Score"] >= 60,
        "Good",
        "Needs Improvement"
    )
)

st.subheader("Dataset with New Columns")

st.dataframe(
    student_data[
        [
            "Hours_Studied",
            "Exam_Score",
            "Study_Efficiency",
            "Performance_Category"
        ]
    ].head(10)
)

st.header("Part 2 : Data Exploration and Visualization")

st.sidebar.header("Filters")

gender_filter = st.sidebar.multiselect(
    "Gender",
    student_data["Gender"].unique(),
    default=student_data["Gender"].unique()
)

parent_filter = st.sidebar.multiselect(
    "Parental Involvement",
    student_data["Parental_Involvement"].unique(),
    default=student_data["Parental_Involvement"].unique()
)

resource_filter = st.sidebar.multiselect(
    "Access To Resources",
    student_data["Access_to_Resources"].unique(),
    default=student_data["Access_to_Resources"].unique()
)

motivation_filter = st.sidebar.multiselect(
    "Motivation Level",
    student_data["Motivation_Level"].unique(),
    default=student_data["Motivation_Level"].unique()
)

filtered_data = student_data[
    (student_data["Gender"].isin(gender_filter)) &
    (student_data["Parental_Involvement"].isin(parent_filter)) &
    (student_data["Access_to_Resources"].isin(resource_filter)) &
    (student_data["Motivation_Level"].isin(motivation_filter))
]

st.subheader("Overall Statistics")

average_score_metric, average_attendance_metric, average_study_hours_metric = st.columns(3)

average_score_metric.metric(
    "Average Exam Score",
    round(filtered_data["Exam_Score"].mean(), 2)
)

average_attendance_metric.metric(
    "Average Attendance",
    round(filtered_data["Attendance"].mean(), 2)
)

average_study_hours_metric.metric(
    "Average Study Hours",
    round(filtered_data["Hours_Studied"].mean(), 2)
)

st.subheader("Average Exam Score by Gender")

plot_figure, plot_axes = plt.subplots()

filtered_data.groupby("Gender")["Exam_Score"].mean().plot(
    kind="bar",
    color="skyblue",
    ax=plot_axes
)

plot_axes.set_ylabel("Average Exam Score")

st.pyplot(plot_figure)

st.subheader("Distribution of Performance Categories")

plot_figure, plot_axes = plt.subplots()

filtered_data["Performance_Category"].value_counts().plot(
    kind="pie",
    autopct="%1.1f%%",
    ax=plot_axes
)

plot_axes.set_ylabel("")

st.pyplot(plot_figure)

st.subheader("Distribution of Examination Scores")

plot_figure, plot_axes = plt.subplots()

plot_axes.hist(
    filtered_data["Exam_Score"],
    bins=10,
    color="orange"
)

plot_axes.set_xlabel("Exam Score")
plot_axes.set_ylabel("Frequency")

st.pyplot(plot_figure)

st.subheader("Hours Studied vs Exam Score")

plot_figure, plot_axes = plt.subplots()

plot_axes.scatter(
    filtered_data["Hours_Studied"],
    filtered_data["Exam_Score"],
    color="green"
)

plot_axes.set_xlabel("Hours Studied")
plot_axes.set_ylabel("Exam Score")

st.pyplot(plot_figure)

st.subheader(
    "Average Exam Scores Based on Parental Involvement"
)

parental_summary = filtered_data.groupby(
    "Parental_Involvement"
)["Exam_Score"].mean().reset_index()

st.dataframe(parental_summary)

filtered_records_csv = filtered_data.to_csv(index=False)

st.download_button(
    "Download Filtered Records",
    filtered_records_csv,
    "Filtered_Students.csv",
    "text/csv"
)

st.header("Part 3 : Database Management System")

database_connection = sqlite3.connect(
    "student_performance.db",
    check_same_thread=False
)

database_cursor = database_connection.cursor()

database_cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
StudentID INTEGER PRIMARY KEY,
Gender TEXT,
Hours_Studied REAL,
Attendance REAL,
Exam_Score REAL
)
""")

database_connection.commit()

existing_student_count = database_cursor.execute(
    "SELECT COUNT(*) FROM students"
).fetchone()[0]

if existing_student_count == 0:

    for student_index, student_record in student_data.iterrows():

        database_cursor.execute("""
        INSERT INTO students
        (StudentID, Gender, Hours_Studied, Attendance, Exam_Score)
        VALUES(?,?,?,?,?)
        """,
                       (
                           student_index + 1,
                           student_record["Gender"],
                           student_record["Hours_Studied"],
                           student_record["Attendance"],
                           student_record["Exam_Score"]
                       ))

    database_connection.commit()

selected_operation = st.selectbox(
    "Choose Operation",
    [
        "Create",
        "Read",
        "Update",
        "Delete",
        "Search"
    ]
)

if selected_operation == "Create":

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

        database_cursor.execute("""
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

        database_connection.commit()

        st.success("Student Added Successfully")

elif selected_operation == "Read":

    st.subheader("Student Records")

    records = pd.read_sql_query(
        "SELECT * FROM students",
        database_connection
    )

    st.dataframe(records)

elif selected_operation == "Update":

    st.subheader("Update Student")

    student_id = st.number_input(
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

        database_cursor.execute("""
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
                           student_id
                       ))

        database_connection.commit()

        st.success("Record Updated Successfully")

elif selected_operation == "Delete":

    st.subheader("Delete Student")

    student_id = st.number_input(
        "Student ID To Delete",
        min_value=1
    )

    if st.button("Delete Student"):

        database_cursor.execute("""
        DELETE FROM students
        WHERE StudentID=?
        """,
                       (student_id,)
                       )

        database_connection.commit()

        st.success("Record Deleted Successfully")

elif selected_operation == "Search":

    st.subheader("Search Student")

    student_id = st.number_input(
        "Enter Student ID",
        min_value=1
    )

    if st.button("Search"):

        database_cursor.execute("""
        SELECT * FROM students
        WHERE StudentID=?
        """,
                       (student_id,)
                       )

        record = database_cursor.fetchone()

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
