import streamlit as st
import pandas as pd

# -----------------------------------
# Page Configuration
# -----------------------------------
st.set_page_config(
    page_title="Society Leaderboard",
    page_icon="🏢",
    layout="wide"
)

# -----------------------------------
# Custom Styling
# -----------------------------------
st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.metric-card {
    background-color: #f8f9fa;
    padding: 1rem;
    border-radius: 12px;
    border: 1px solid #e6e6e6;
    margin-bottom: 1rem;
}

.rank-card {
    background-color: #ffffff;
    padding: 1rem;
    border-radius: 14px;
    border: 1px solid #ececec;
    margin-bottom: 1rem;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}

.big-font {
    font-size: 24px;
    font-weight: 700;
}

.small-font {
    font-size: 14px;
    color: #666666;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------------
# Header
# -----------------------------------
st.title("🏢 Society Leaderboard")
st.caption("Community completion tracker")

st.divider()

# -----------------------------------
# File Upload
# -----------------------------------
uploaded_file = st.file_uploader(
    "Upload CSV File",
    type=["csv"]
)

# -----------------------------------
# Main App
# -----------------------------------
if uploaded_file:

    try:

        # -----------------------------------
        # Read CSV
        # -----------------------------------
        df = pd.read_csv(uploaded_file)

        # -----------------------------------
        # Validate Columns
        # -----------------------------------
        required_columns = ["Unit", "Block", "pValue"]

        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:
            st.error(
                f"Missing columns: {', '.join(missing_columns)}"
            )
            st.stop()

        # -----------------------------------
        # Clean pValue
        # -----------------------------------
        df["pValue"] = (
            df["pValue"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        # -----------------------------------
        # Completion Logic
        # -----------------------------------
        completed_values = ["yes"]

        df["CompletedFlag"] = (
            df["pValue"]
            .isin(completed_values)
        )

        # -----------------------------------
        # Aggregate Block Data
        # -----------------------------------
        summary = (
            df.groupby("Block")
            .agg(
                Total_Units=("Unit", "count"),
                Completed_Units=("CompletedFlag", "sum")
            )
            .reset_index()
        )

        # -----------------------------------
        # Completion %
        # -----------------------------------
        summary["Completion %"] = (
            summary["Completed_Units"]
            / summary["Total_Units"]
            * 100
        ).round(1)

        # -----------------------------------
        # Sort Leaderboard
        # -----------------------------------
        summary = summary.sort_values(
            by="Completion %",
            ascending=False
        ).reset_index(drop=True)

        # -----------------------------------
        # Overall Metrics
        # -----------------------------------
        total_units = summary["Total_Units"].sum()

        total_completed = summary["Completed_Units"].sum()

        overall_completion = round(
            (total_completed / total_units) * 100,
            1
        )

        # -----------------------------------
        # Top Metrics
        # -----------------------------------
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "🏢 Total Units",
                total_units
            )

        with col2:
            st.metric(
                "✅ Completed",
                total_completed
            )

        with col3:
            st.metric(
                "📈 Overall Completion",
                f"{overall_completion}%"
            )

        st.divider()

        # -----------------------------------
        # Leaderboard
        # -----------------------------------
        st.subheader("🏆 Block Rankings")

        medals = ["🥇", "🥈", "🥉"]

        for idx, row in summary.iterrows():

            medal = medals[idx] if idx < 3 else "🏢"

            st.markdown(
                f"""
                <div class="rank-card">
                    <div class="big-font">
                        {medal} Block {row['Block']}
                    </div>
                    <div class="small-font">
                        {row['Completed_Units']} / {row['Total_Units']} Completed
                    </div>
                    <br>
                    <div class="big-font">
                        {row['Completion %']}%
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.progress(
                float(row["Completion %"]) / 100
            )

        st.divider()

        # -----------------------------------
        # Chart
        # -----------------------------------
        st.subheader("📊 Completion Overview")

        chart_data = summary.set_index("Block")["Completion %"]

        st.bar_chart(chart_data)

        st.divider()

        # -----------------------------------
        # Safe Summary Table
        # -----------------------------------
        st.subheader("📋 Block-wise Summary")

        safe_summary = summary[
            [
                "Block",
                "Completed_Units",
                "Total_Units",
                "Completion %"
            ]
        ].rename(
            columns={
                "Completed_Units": "Completed",
                "Total_Units": "Total Units"
            }
        )

        st.dataframe(
            safe_summary,
            use_container_width=True,
            hide_index=True
        )

        # -----------------------------------
        # Footer
        # -----------------------------------
        st.caption(
            "🔒 Individual unit data is never displayed."
        )

    except Exception as e:

        st.error(
            f"Error processing file: {str(e)}"
        )

else:

    st.info(
        "Upload a CSV file to view the leaderboard."
    )