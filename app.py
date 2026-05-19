import streamlit as st
import pandas as pd
from datetime import datetime, timezone

# -----------------------------------
# Page Configuration
# -----------------------------------
st.set_page_config(
    page_title="Esteem Kings Court",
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

[data-testid="stFileUploader"] {
    display: none;
}

/* Responsive page title & header */
[data-testid="stHeading"],
[data-testid="stMarkdownContainer"] h1 {
    font-size: clamp(1.35rem, 3.5vw + 0.5rem, 2.5rem) !important;
    line-height: 1.2 !important;
}

[data-testid="stHeading"] * {
    font-size: inherit !important;
}

[data-testid="stCaptionContainer"] p {
    font-size: clamp(0.85rem, 1.8vw + 0.25rem, 1.15rem) !important;
}

[data-testid="stMetricLabel"] {
    font-size: clamp(0.75rem, 1.6vw + 0.2rem, 1rem) !important;
}

[data-testid="stMetricValue"] {
    font-size: clamp(1.25rem, 2.8vw + 0.35rem, 2rem) !important;
}

[data-testid="stMetricLabel"] p,
[data-testid="stMetricValue"] p {
    font-size: inherit !important;
}

.block-tile {
    background-color: var(--secondary-background-color);
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-radius: 14px;
    padding: 1.1rem 1.25rem 1.25rem;
    margin-bottom: 0.75rem;
    min-height: 8.5rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

@media (prefers-color-scheme: dark) {
    .block-tile {
        border-color: rgba(255, 255, 255, 0.12);
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.35);
    }
}

.tile-title {
    font-size: clamp(1rem, 2.2vw + 0.25rem, 1.35rem);
    font-weight: 700;
    color: var(--text-color);
    margin-bottom: 0.35rem;
    line-height: 1.25;
}

.tile-pct {
    font-size: clamp(1.75rem, 4vw + 0.25rem, 2.5rem);
    font-weight: 800;
    color: var(--text-color);
    line-height: 1.1;
    margin: 0.25rem 0 0.75rem;
}

.tile-bar-track {
    width: 100%;
    height: 10px;
    border-radius: 999px;
    background: rgba(128, 128, 128, 0.2);
    overflow: hidden;
}

.tile-bar-fill {
    height: 100%;
    border-radius: 999px;
    min-width: 0;
}

</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_data_store():
    return {
        "summary": None,
        "metrics": None,
        "loaded_at": None,
    }


def process_csv(uploaded_file):
    df = pd.read_csv(uploaded_file)

    required_columns = ["Unit", "Block", "pValue"]
    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]
    if missing_columns:
        raise ValueError(f"Missing columns: {', '.join(missing_columns)}")

    df["pValue"] = (
        df["pValue"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    completed_values = ["yes"]
    df["CompletedFlag"] = df["pValue"].isin(completed_values)

    summary = (
        df.groupby("Block")
        .agg(
            Total_Units=("Unit", "count"),
            Completed_Units=("CompletedFlag", "sum")
        )
        .reset_index()
    )

    summary["Completion %"] = (
        summary["Completed_Units"]
        / summary["Total_Units"]
        * 100
    ).round(1)

    summary = summary.sort_values(
        by="Completion %",
        ascending=False
    ).reset_index(drop=True)

    total_units = summary["Total_Units"].sum()
    total_completed = summary["Completed_Units"].sum()
    overall_completion = round(
        (total_completed / total_units) * 100,
        1
    )

    metrics = {
        "total_units": total_units,
        "total_completed": total_completed,
        "overall_completion": overall_completion,
    }

    return summary, metrics


def block_label(rank_index, block):
    medals = ["🥇", "🥈", "🥉"]
    medal = medals[rank_index] if rank_index < 3 else "🏢"
    return f"{medal} Block {block}"


def block_color(rank_index):
    rank_colors = ["#FFD700", "#C0C0C0", "#CD7F32"]
    accent_colors = [
        "#4E79A7", "#F28E2B", "#E15759", "#76B7B2", "#59A14F",
        "#EDC948",
    ]
    if rank_index < 3:
        return rank_colors[rank_index]
    return accent_colors[(rank_index - 3) % len(accent_colors)]


def render_block_tile(row, rank_index, bar_width_pct):
    color = block_color(rank_index)
    title = block_label(rank_index, row["Block"])
    pct = row["Completion %"]

    st.markdown(
        f"""
        <div class="block-tile" style="border-left: 6px solid {color};">
            <div class="tile-title">{title}</div>
            <div class="tile-pct">{pct:.1f}%</div>
            <div class="tile-bar-track">
                <div class="tile-bar-fill" style="width: {bar_width_pct:.1f}%; background: {color};"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard(store):
    summary = store["summary"]
    metrics = store["metrics"]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("🏢 Total Units", metrics["total_units"])

    with col2:
        st.metric("✅ Completed", metrics["total_completed"])

    with col3:
        st.metric(
            "📈 Overall Completion",
            f"{metrics['overall_completion']}%",
        )

    st.divider()

    max_pct = summary["Completion %"].max()
    blocks = list(summary.iterrows())

    for row_start in range(0, len(blocks), 3):
        cols = st.columns(3)
        for col_index, col in enumerate(cols):
            block_index = row_start + col_index
            if block_index >= len(blocks):
                break
            rank_index, row = blocks[block_index]
            bar_width = (
                (row["Completion %"] / max_pct * 100) if max_pct > 0 else 0
            )
            with col:
                render_block_tile(row, rank_index, bar_width)

    st.caption("🔒 Individual unit data is never displayed.")


# -----------------------------------
# Header
# -----------------------------------
st.title("🏢 Maintenance Payments Leaderboard")
st.caption("Community completion tracker")

st.divider()

store = get_data_store()

uploaded_file = st.file_uploader(
    "Upload CSV File",
    type=["csv"],
    label_visibility="collapsed",
)

if uploaded_file is not None:
    try:
        summary, metrics = process_csv(uploaded_file)
        store["summary"] = summary
        store["metrics"] = metrics
        store["loaded_at"] = datetime.now(timezone.utc)
        st.toast("Leaderboard data updated.", icon="✅")
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")

if store["summary"] is not None:
    render_dashboard(store)
else:
    st.info("Leaderboard data is not available yet.")
