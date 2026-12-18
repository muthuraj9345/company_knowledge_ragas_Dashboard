
import streamlit as st
import pandas as pd
import plotly.express as px


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="RAGAS Evaluation Dashboard",
    page_icon="📊",
    layout="wide"
)


# ==================================================
# 2. CUSTOM CSS
# ==================================================

st.markdown("""
<style>

/* Main background */

.stApp {
    background-color: #F4F7F6;
}

/* Main headings */

h1, h2, h3, h4 {
    color: #123D32 !important;
}

/* General text */

p, label {
    color: #334155;
}

/* Main title */

.main-title {
    font-size: 34px;
    font-weight: bold;
    color: #123D32 !important;
}

/* Subtitle */

.sub-title {
    font-size: 16px;
    color: #64748B !important;
}

/* Metric cards */

div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    padding: 22px;
    border-radius: 14px;
    border-left: 5px solid #16866A;
    box-shadow: 0px 3px 12px rgba(0,0,0,0.06);
}

/* Metric labels */

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {
    color: #64748B !important;
    font-size: 15px;
}

/* Metric values */

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] div {
    color: #123D32 !important;
    font-size: 28px;
    font-weight: bold;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background-color: #E8F1ED;
}

/* Sidebar text */

section[data-testid="stSidebar"] * {
    color: #123D32 !important;
}

/* Expanders */

div[data-testid="stExpander"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

/* Download button */

.stDownloadButton button {
    background-color: #16866A;
    color: white !important;
    border-radius: 8px;
    border: none;
}

.stDownloadButton button p {
    color: white !important;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. SIDEBAR
# ==================================================

st.sidebar.title("📊 RAGAS Dashboard")

st.sidebar.write(
    "Company Knowledge Assistant"
)

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Metric Analysis",
        "Question Analysis",
        "Dataset"
    ]
)

st.sidebar.markdown("---")

st.sidebar.success(
    "Evaluation Results Available"
)


# ==================================================
# 4. LOAD CSV DATA
# ==================================================

@st.cache_data
def load_data():

    return pd.read_csv(
        "company_knowledge_ragas_results.csv"
    )


try:

    df = load_data()

except FileNotFoundError:

    st.error(
        "CSV file not found! Keep the CSV file "
        "in the same folder as this Python file."
    )

    st.stop()


# ==================================================
# 5. METRIC COLUMNS
# ==================================================

metrics = [
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
    "answer_correctness"
]


metric_names = {

    "faithfulness": "Faithfulness",

    "answer_relevancy": "Answer Relevancy",

    "context_precision": "Context Precision",

    "context_recall": "Context Recall",

    "answer_correctness": "Answer Correctness"

}


# ==================================================
# 6. CALCULATE SCORES
# ==================================================

for metric in metrics:

    if metric not in df.columns:

        st.error(
            f"Missing column in CSV: {metric}"
        )

        st.stop()

    df[metric] = pd.to_numeric(
        df[metric],
        errors="coerce"
    )


averages = df[metrics].mean()

total_questions = len(df)

overall_score = averages.mean() * 100

missing_values = df[metrics].isnull().sum().sum()


# ==================================================
# 7. HEADER
# ==================================================

st.markdown(
    '<div class="main-title">'
    'RAGAS Evaluation Dashboard'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'Company Knowledge Assistant | AI Performance Analytics'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ==================================================
# 8. OVERVIEW PAGE
# ==================================================

if page == "Overview":

    st.markdown(
        "## 📌 Evaluation Overview"
    )

    # Overview cards

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Questions",
        total_questions
    )

    col2.metric(
        "Overall Average",
        f"{overall_score:.2f}%"
    )

    col3.metric(
        "Missing Values",
        missing_values
    )

    st.write("")

    # Average metric scores

    st.markdown(
        "## 📊 Average Metric Scores"
    )

    cols = st.columns(3)

    for i, metric in enumerate(metrics):

        with cols[i % 3]:

            value = averages[metric] * 100

            st.metric(
                label=metric_names[metric],
                value=f"{value:.2f}%"
            )

    st.write("")

    # Performance chart

    st.markdown(
        "## 📈 Performance Comparison"
    )

    chart_df = pd.DataFrame({

        "Metric": [
            metric_names[m] for m in metrics
        ],

        "Score": [
            averages[m] * 100 for m in metrics
        ]

    })

    fig = px.bar(

        chart_df,

        x="Metric",

        y="Score",

        text="Score",

        color="Score",

        color_continuous_scale=[
            "#B7DCCF",
            "#16866A",
            "#123D32"
        ],

        range_y=[0, 110]

    )

    fig.update_traces(

        texttemplate="%{text:.2f}%",

        textposition="outside"

    )

    fig.update_layout(

        plot_bgcolor="#FFFFFF",

        paper_bgcolor="#FFFFFF",

        font_color="#123D32",

        yaxis_title="Score (%)",

        xaxis_title="",

        showlegend=False

    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==================================================
# 9. METRIC ANALYSIS PAGE
# ==================================================

elif page == "Metric Analysis":

    st.markdown(
        "## 📊 Detailed Metric Analysis"
    )

    selected_metric = st.selectbox(

        "Select Metric",

        metrics,

        format_func=lambda x: metric_names[x]

    )

    score = averages[selected_metric] * 100

    st.metric(
        "Average Score",
        f"{score:.2f}%"
    )

    st.progress(
        float(
            max(0, min(1, averages[selected_metric]))
        )
    )

    st.write("")

    st.markdown(
        "### Individual Question Scores"
    )

    individual_df = pd.DataFrame({

        "Question": [
            f"Q{i+1}" for i in range(len(df))
        ],

        "Score": df[selected_metric]

    })

    fig = px.bar(

        individual_df,

        x="Question",

        y="Score",

        text="Score",

        color="Score",

        range_y=[0, 1.1],

        color_continuous_scale="Greens"

    )

    fig.update_traces(

        texttemplate="%{text:.2f}",

        textposition="outside"

    )

    fig.update_layout(

        plot_bgcolor="#FFFFFF",

        paper_bgcolor="#FFFFFF",

        font_color="#123D32",

        showlegend=False

    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==================================================
# 10. QUESTION ANALYSIS PAGE
# ==================================================

elif page == "Question Analysis":

    st.markdown(
        "## 🔍 Question-wise Evaluation"
    )

    for index, row in df.iterrows():

        with st.expander(
            f"Question {index + 1}"
        ):

            if "question" in df.columns:

                st.markdown("**Question**")

                st.write(row["question"])

            if "answer" in df.columns:

                st.markdown("**Generated Answer**")

                st.write(row["answer"])

            if "ground_truth" in df.columns:

                st.markdown("**Ground Truth**")

                st.write(row["ground_truth"])

            st.markdown(
                "### Metric Scores"
            )

            cols = st.columns(3)

            for i, metric in enumerate(metrics):

                value = row[metric]

                with cols[i % 3]:

                    st.metric(

                        metric_names[metric],

                        (
                            f"{value * 100:.2f}%"
                            if pd.notna(value)
                            else "N/A"
                        )

                    )


# ==================================================
# 11. DATASET PAGE
# ==================================================

elif page == "Dataset":

    st.markdown(
        "## 📁 Evaluation Dataset"
    )

    st.dataframe(
        df,
        width="stretch"
    )

    st.write("")

    st.markdown(
        "### Average Scores"
    )

    average_df = pd.DataFrame({

        "Metric": [
            metric_names[m] for m in metrics
        ],

        "Average Score": [
            round(averages[m], 4)
            for m in metrics
        ]

    })

    st.dataframe(
        average_df,
        width="stretch"
    )

    # Download CSV

    csv = df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(

        label="⬇ Download Evaluation Results",

        data=csv,

        file_name="company_knowledge_ragas_results.csv",

        mime="text/csv"

    )


# ==================================================
# 12. FOOTER
# ==================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#64748B;
        padding:15px;
    ">
        RAGAS Evaluation Dashboard
        <br>
        Powered by Python | Streamlit | Ollama
    </div>
    """,
    unsafe_allow_html=True
)
