import os

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# --------------------------------------------------
# STEP 1: PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Restaurant Business Intelligence",
    page_icon="🍽️",
    layout="wide"
)


# --------------------------------------------------
# STEP 2: CUSTOM DASHBOARD DESIGN
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #F4F7FB;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #17365D;
    text-align: center;
}

.subtitle {
    font-size: 16px;
    color: #64748B;
    text-align: center;
    margin-bottom: 25px;
}

[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #E2E8F0;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 3px 10px rgba(0,0,0,0.04);
}

[data-testid="stSidebar"] {
    background-color: #EAF0F8;
}

h2, h3 {
    color: #17365D;
}

hr {
    border-color: #DCE4EF;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# STEP 3: LOAD DATASET
# --------------------------------------------------

@st.cache_data
def load_data():

    data = pd.read_csv("data/tips.csv")

    return data


df = load_data()

# Create charts folder if it does not exist
os.makedirs("charts", exist_ok=True)


# --------------------------------------------------
# STEP 4: DASHBOARD HEADER
# --------------------------------------------------

st.markdown("""
<div class="main-title">
    🍽️ Restaurant Business Intelligence Dashboard
</div>

<div class="subtitle">
    Customer Spending & Dining Behaviour Analysis
</div>
""", unsafe_allow_html=True)

st.write(
    "An interactive dashboard to explore restaurant bills, "
    "customer tips, dining patterns and business insights."
)

st.divider()


# --------------------------------------------------
# STEP 5: DATASET PREVIEW
# --------------------------------------------------

with st.expander("📋 View Dataset Preview"):

    st.dataframe(
        df.head(10),
        use_container_width=True
    )

    st.write("Dataset Shape:", df.shape)

    st.write("Missing Values:")

    st.dataframe(df.isnull().sum())

    st.write("Duplicate Rows:", df.duplicated().sum())


# --------------------------------------------------
# STEP 6: SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("🔍 Dashboard Filters")

st.sidebar.write("Filter restaurant data below.")

selected_days = st.sidebar.multiselect(
    "Select Day",
    options=sorted(df["day"].unique()),
    default=sorted(df["day"].unique())
)

selected_times = st.sidebar.multiselect(
    "Select Meal Time",
    options=sorted(df["time"].unique()),
    default=sorted(df["time"].unique())
)

selected_smokers = st.sidebar.multiselect(
    "Select Smoker Status",
    options=sorted(df["smoker"].unique()),
    default=sorted(df["smoker"].unique())
)

selected_sizes = st.sidebar.multiselect(
    "Select Group Size",
    options=sorted(df["size"].unique()),
    default=sorted(df["size"].unique())
)


# Apply filters

filtered_df = df[
    (df["day"].isin(selected_days)) &
    (df["time"].isin(selected_times)) &
    (df["smoker"].isin(selected_smokers)) &
    (df["size"].isin(selected_sizes))
]


st.sidebar.divider()

st.sidebar.metric(
    "Filtered Dining Parties",
    len(filtered_df)
)


# --------------------------------------------------
# STEP 7: KPI CARDS
# --------------------------------------------------

st.markdown("## 📊 Restaurant Performance Overview")

st.caption(
    "Key performance indicators based on the selected filters."
)

col1, col2, col3, col4 = st.columns(4)

if not filtered_df.empty:

    total_revenue = filtered_df["total_bill"].sum()

    average_bill = filtered_df["total_bill"].mean()

    average_tip = filtered_df["tip"].mean()

    total_parties = len(filtered_df)

else:

    total_revenue = 0
    average_bill = 0
    average_tip = 0
    total_parties = 0


col1.metric(
    "💰 Total Bill Amount",
    f"${total_revenue:.2f}"
)

col2.metric(
    "🧾 Average Bill",
    f"${average_bill:.2f}"
)

col3.metric(
    "💵 Average Tip",
    f"${average_tip:.2f}"
)

col4.metric(
    "👥 Total Dining Parties",
    total_parties
)


st.divider()


# --------------------------------------------------
# STEP 8: CHART 1 - AVERAGE BILL BY DAY
# --------------------------------------------------

st.header("📅 Average Restaurant Bill by Day")

if not filtered_df.empty:

    day_analysis = (
        filtered_df.groupby("day")["total_bill"]
        .mean()
        .reindex(["Thur", "Fri", "Sat", "Sun"])
        .dropna()
    )

    fig, ax = plt.subplots(figsize=(8, 4))

    sns.barplot(
        x=day_analysis.index,
        y=day_analysis.values,
        hue=day_analysis.index,
        palette="viridis",
        legend=False,
        ax=ax
    )

    ax.set_title(
        "Average Customer Bill by Day",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Day")

    ax.set_ylabel("Average Bill ($)")

    plt.tight_layout()

    fig.savefig(
        "charts/average_bill_by_day.png",
        dpi=150,
        bbox_inches="tight"
    )

    st.pyplot(fig)

    st.caption(
        "Takeaway: This chart compares average customer spending "
        "across the selected days."
    )

    plt.close(fig)

else:
    st.warning("No data available for this chart.")


# --------------------------------------------------
# STEP 9: CHART 2 - AVERAGE TIP BY MEAL TIME
# --------------------------------------------------

st.header("🍽️ Average Tip by Meal Time")

if not filtered_df.empty:

    time_analysis = (
        filtered_df.groupby("time")["tip"]
        .mean()
        .reindex(["Lunch", "Dinner"])
        .dropna()
    )

    fig, ax = plt.subplots(figsize=(8, 4))

    sns.barplot(
        x=time_analysis.index,
        y=time_analysis.values,
        hue=time_analysis.index,
        palette="Set2",
        legend=False,
        ax=ax
    )

    ax.set_title(
        "Average Customer Tip by Meal Time",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Meal Time")

    ax.set_ylabel("Average Tip ($)")

    plt.tight_layout()

    fig.savefig(
        "charts/average_tip_by_meal_time.png",
        dpi=150,
        bbox_inches="tight"
    )

    st.pyplot(fig)

    st.caption(
        "Takeaway: This chart compares average tips received "
        "during lunch and dinner."
    )

    plt.close(fig)

else:
    st.warning("No data available for this chart.")


# --------------------------------------------------
# STEP 10: CHART 3 - BILL BY GROUP SIZE
# --------------------------------------------------

st.header("👥 Average Bill by Dining Group Size")

if not filtered_df.empty:

    group_analysis = (
        filtered_df.groupby("size")["total_bill"]
        .mean()
        .sort_index()
    )

    fig, ax = plt.subplots(figsize=(8, 4))

    sns.barplot(
        x=group_analysis.index,
        y=group_analysis.values,
        hue=group_analysis.index,
        palette="magma",
        legend=False,
        ax=ax
    )

    ax.set_title(
        "Average Bill According to Group Size",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Number of People")

    ax.set_ylabel("Average Bill ($)")

    plt.tight_layout()

    fig.savefig(
        "charts/average_bill_by_group_size.png",
        dpi=150,
        bbox_inches="tight"
    )

    st.pyplot(fig)

    st.caption(
        "Takeaway: This chart shows how average bill amounts "
        "vary with dining group size."
    )

    plt.close(fig)

else:
    st.warning("No data available for this chart.")


st.divider()


# --------------------------------------------------
# STEP 11: SCATTER PLOT - BILL VS TIP
# --------------------------------------------------

st.header("📈 Relationship Between Total Bill and Tip")

if len(filtered_df) >= 2:

    fig, ax = plt.subplots(figsize=(9, 5))

    sns.scatterplot(
        data=filtered_df,
        x="total_bill",
        y="tip",
        hue="time",
        palette="viridis",
        s=100,
        alpha=0.75,
        ax=ax
    )

    sns.regplot(
        data=filtered_df,
        x="total_bill",
        y="tip",
        scatter=False,
        color="red",
        ax=ax
    )

    ax.set_title(
        "Customer Tip Compared with Total Bill",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Total Bill ($)")

    ax.set_ylabel("Tip ($)")

    plt.tight_layout()

    fig.savefig(
        "charts/bill_vs_tip_scatter.png",
        dpi=150,
        bbox_inches="tight"
    )

    st.pyplot(fig)

    correlation = filtered_df["total_bill"].corr(
        filtered_df["tip"]
    )

    st.metric(
        "Bill-Tip Correlation",
        f"{correlation:.3f}"
    )

    st.caption(
        "Takeaway: The scatter plot displays the relationship "
        "between customer bill amounts and tips. "
        "Correlation does not prove causation."
    )

    plt.close(fig)

else:
    st.warning("At least two records are required for the scatter plot.")


# --------------------------------------------------
# STEP 12: BOX PLOT - BILL DISTRIBUTION
# --------------------------------------------------

st.header("📦 Distribution of Customer Bills by Day")

if not filtered_df.empty:

    fig, ax = plt.subplots(figsize=(9, 5))

    sns.boxplot(
        data=filtered_df,
        x="day",
        y="total_bill",
        hue="day",
        palette="Set2",
        legend=False,
        ax=ax
    )

    ax.set_title(
        "Customer Bill Distribution Across Days",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Day")

    ax.set_ylabel("Total Bill ($)")

    plt.tight_layout()

    fig.savefig(
        "charts/bill_distribution_by_day.png",
        dpi=150,
        bbox_inches="tight"
    )

    st.pyplot(fig)

    median_by_day = (
        filtered_df.groupby("day")["total_bill"]
        .median()
        .sort_values(ascending=False)
    )

    if not median_by_day.empty:

        highest_day = median_by_day.index[0]

        highest_median = median_by_day.iloc[0]

        st.info(
            f"Highest median bill: {highest_day} "
            f"(${highest_median:.2f})."
        )

    st.caption(
        "Takeaway: The box plot compares bill distributions, "
        "medians and possible outliers across days."
    )

    plt.close(fig)

else:
    st.warning("No data available for the box plot.")


st.divider()


# --------------------------------------------------
# STEP 13: CORRELATION HEATMAP
# --------------------------------------------------

st.header("🔥 Correlation Heatmap")

if len(filtered_df) >= 2:

    numeric_columns = [
        "total_bill",
        "tip",
        "size"
    ]

    correlation_matrix = filtered_df[
        numeric_columns
    ].corr()

    fig, ax = plt.subplots(figsize=(7, 5))

    sns.heatmap(
        correlation_matrix,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        linewidths=0.5,
        vmin=-1,
        vmax=1,
        square=True,
        ax=ax
    )

    ax.set_title(
        "Correlation Between Restaurant Variables",
        fontsize=14,
        fontweight="bold"
    )

    plt.tight_layout()

    fig.savefig(
        "charts/correlation_heatmap.png",
        dpi=150,
        bbox_inches="tight"
    )

    st.pyplot(fig)

    # Find strongest off-diagonal correlation

    correlation_values = (
        correlation_matrix
        .where(~pd.DataFrame(
            1,
            index=correlation_matrix.index,
            columns=correlation_matrix.columns
        ).astype(bool))
        .abs()
        .stack()
    )

    if not correlation_values.empty:

        strongest_pair = correlation_values.idxmax()

        strongest_value = correlation_values.max()

        st.info(
            f"Strongest correlation: {strongest_pair[0]} "
            f"and {strongest_pair[1]} "
            f"({strongest_value:.2f})."
        )

    st.caption(
        "Takeaway: The heatmap shows the strength and direction "
        "of relationships between numerical variables. "
        "Correlation does not mean causation."
    )

    plt.close(fig)

else:
    st.warning("At least two records are required for the heatmap.")


# --------------------------------------------------
# STEP 14: BUSINESS INSIGHTS
# --------------------------------------------------

st.divider()

st.header("💡 Business Insights & Recommendations")

st.write(
    "Automatically generated observations based on the selected restaurant data."
)

if not filtered_df.empty:

    # Highest average spending day

    day_bill = (
        filtered_df.groupby("day")["total_bill"]
        .mean()
        .sort_values(ascending=False)
    )

    if not day_bill.empty:

        best_day = day_bill.index[0]

        best_bill = day_bill.iloc[0]

        st.success(
            f"📅 Highest Average Spending Day: "
            f"{best_day} with an average bill of ${best_bill:.2f}."
        )

    # Highest average tip by meal time

    time_tip = (
        filtered_df.groupby("time")["tip"]
        .mean()
        .sort_values(ascending=False)
    )

    if not time_tip.empty:

        best_time = time_tip.index[0]

        best_tip = time_tip.iloc[0]

        st.info(
            f"🍽️ Highest Average Tip: "
            f"{best_time} with an average tip of ${best_tip:.2f}."
        )

    # Average spending

    average_spending = filtered_df["total_bill"].mean()

    st.info(
        f"💰 Average Dining Party Spending: "
        f"${average_spending:.2f}."
    )

    # Correlation

    if len(filtered_df) >= 2:

        correlation_value = filtered_df[
            "total_bill"
        ].corr(filtered_df["tip"])

        if pd.notna(correlation_value):

            st.info(
                f"📈 Bill-Tip Correlation: "
                f"{correlation_value:.3f}. "
                "This describes a linear relationship, "
                "not a causal effect."
            )

    # Most common group size

    common_size = filtered_df["size"].mode().iloc[0]

    st.success(
        f"👥 Most Common Dining Group: "
        f"{common_size} people."
    )

else:

    st.warning(
        "No records match your selected filters. "
        "Please change your filters to view business insights."
    )


# --------------------------------------------------
# STEP 15: DOWNLOAD FILTERED DATASET
# --------------------------------------------------

st.divider()

st.header("⬇️ Download Your Data")

st.write(
    "Download the restaurant records currently displayed "
    "after applying the sidebar filters."
)

if not filtered_df.empty:

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download Filtered Dataset (CSV)",
        data=csv_data,
        file_name="filtered_restaurant_data.csv",
        mime="text/csv"
    )

else:

    st.warning(
        "No data available to download. "
        "Please change your filters."
    )


# --------------------------------------------------
# STEP 16: FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#64748B; padding:15px;">

        <h4>🍽️ Restaurant Business Intelligence Dashboard</h4>

        <p>
            Developed using Python, Pandas, Matplotlib,
            Seaborn and Streamlit.
        </p>

        <p>
            Data Analysis | Data Visualization | Business Insights
        </p>

    </div>
    """,
    unsafe_allow_html=True
)