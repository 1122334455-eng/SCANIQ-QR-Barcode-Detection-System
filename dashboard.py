
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="QR & Barcode Detection Dashboard",
    page_icon="📊",
    layout="wide"
)

# -----------------------------------------
# PROJECT PATHS
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent

CSV_PATH = (
    PROJECT_ROOT
    / "output"
    / "history"
    / "detection_history.csv"
)

# -----------------------------------------
# CUSTOM CSS
# -----------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }

    .block-container {
        padding-top: 2rem;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
    }

    h1, h2, h3 {
        color: #172554;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------------------
# LOAD CSV DATA
# -----------------------------------------

@st.cache_data
def load_data(file_path, modified_time):

    df = pd.read_csv(
    file_path,
    dtype={"Detection ID": str}
    )  

    required_columns = [
        "Detection ID",
        "Date",
        "Time",
        "Code Type",
        "Decoded Data"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing CSV columns: {missing}"
        )

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df["Decoded Data"] = (
        df["Decoded Data"].fillna("").astype(str)
    )

    df["Code Type"] = (
        df["Code Type"].fillna("Unknown").astype(str)
    )

    return df


# -----------------------------------------
# HEADER
# -----------------------------------------

st.title("📊 QR & Barcode Detection Dashboard")

st.caption(
    "Professional Multi-Code Scanner | "
    "Detection History & Analytics"
)

st.divider()


# -----------------------------------------
# CHECK CSV FILE
# -----------------------------------------

if not CSV_PATH.exists():

    st.error(
        "Detection history CSV file was not found."
    )

    st.info(
        f"Expected location: {CSV_PATH}"
    )

    st.stop()


# -----------------------------------------
# REFRESH DATA
# -----------------------------------------

if st.sidebar.button("🔄 Refresh Dashboard"):

    st.cache_data.clear()
    st.rerun()


# -----------------------------------------
# LOAD DATA SAFELY
# -----------------------------------------

try:

    df = load_data(
        str(CSV_PATH),
        CSV_PATH.stat().st_mtime
    )

except Exception as error:

    st.error(f"Unable to load CSV: {error}")
    st.stop()


if df.empty:

    st.warning(
        "No detection records available yet."
    )

    st.info(
        "Start the webcam scanner to generate records."
    )

    st.stop()


# -----------------------------------------
# SIDEBAR
# -----------------------------------------

st.sidebar.title("Dashboard Filters")

st.sidebar.caption("Filter your detection history")

# Code type filter

available_types = sorted(
    df["Code Type"].unique().tolist()
)

selected_types = st.sidebar.multiselect(
    "Code Type",
    available_types,
    default=available_types
)

# Date filter

valid_dates = df["Date"].dropna()

if not valid_dates.empty:

    min_date = valid_dates.min().date()
    max_date = valid_dates.max().date()

    date_range = st.sidebar.date_input(
        "Detection Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

else:
    date_range = None


# Search filter

search_text = st.sidebar.text_input(
    "Search Decoded Data",
    placeholder="Enter QR or barcode data..."
)


# -----------------------------------------
# APPLY FILTERS
# -----------------------------------------

filtered_df = df.copy()

filtered_df = filtered_df[
    filtered_df["Code Type"].isin(selected_types)
]

if date_range and len(date_range) == 2:

    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= start_date)
        & (filtered_df["Date"].dt.date <= end_date)
    ]


if search_text:

    filtered_df = filtered_df[
        filtered_df["Decoded Data"].str.contains(
            search_text,
            case=False,
            na=False,
            regex=False
        )
    ]


# -----------------------------------------
# CALCULATE STATISTICS
# -----------------------------------------

total_scans = len(filtered_df)

qr_scans = filtered_df[
    filtered_df["Code Type"].str.contains(
        "QR", case=False, na=False
    )
].shape[0]

barcode_scans = total_scans - qr_scans

unique_codes = filtered_df[
    ["Code Type", "Decoded Data"]
].drop_duplicates().shape[0]


# -----------------------------------------
# METRICS
# -----------------------------------------

st.subheader("Detection Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Scan Events",
    total_scans
)

col2.metric(
    "QR Code Scans",
    qr_scans
)

col3.metric(
    "Barcode Scans",
    barcode_scans
)

col4.metric(
    "Unique Codes",
    unique_codes
)


st.divider()


# -----------------------------------------
# ANALYTICS
# -----------------------------------------

st.subheader("Detection Analytics")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:

    st.markdown("**Scans by Code Type**")

    type_counts = (
        filtered_df["Code Type"]
        .value_counts()
    )

    if not type_counts.empty:
        st.bar_chart(type_counts)

    else:
        st.info("No data available for this chart.")


with chart_col2:

    st.markdown("**Daily Scan Activity**")

    daily_counts = (
        filtered_df
        .dropna(subset=["Date"])
        .groupby(
            filtered_df["Date"].dt.date
        )
        .size()
    )

    if not daily_counts.empty:
        st.line_chart(daily_counts)

    else:
        st.info("No date information available.")


st.divider()


# -----------------------------------------
# DETECTION HISTORY TABLE
# -----------------------------------------

st.subheader("Detection History")

st.caption(
    f"Showing {len(filtered_df)} matching scan events"
)

display_df = filtered_df.copy()

display_df["Date"] = (
    display_df["Date"].dt.strftime("%Y-%m-%d")
)

display_df = display_df.sort_values(
    by="Detection ID",
    ascending=False
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# -----------------------------------------
# CSV DOWNLOAD
# -----------------------------------------

st.divider()

st.subheader("Export Detection History")

csv_data = filtered_df.copy()

csv_data["Date"] = (
    csv_data["Date"].dt.strftime("%Y-%m-%d")
)

csv_bytes = csv_data.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered CSV",
    data=csv_bytes,
    file_name="detection_history_export.csv",
    mime="text/csv"
)


# -----------------------------------------
# FOOTER
# -----------------------------------------

st.divider()

st.caption(
    "QR & Barcode Detection System | "
    "Detection History Dashboard"
)
