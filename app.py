
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="AI-Powered WFM Feature Request Analyzer",
    page_icon="📊",
    layout="wide"
)

st.title("AI-Powered WFM Feature Request Analyzer")
st.subheader("Enhancement Request Management")

REQUIRED_COLUMNS = [
    "Request ID",
    "Customer",
    "Customer Tier",
    "Votes",
    "Business Impact",
    "Technical Complexity",
    "Request Description",
    "Reason/ Rationale"
]


def validate_data(df):
    errors = []

    # Validate required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        errors.append(
            f"Missing required columns: {', '.join(missing_columns)}"
        )
        return errors

    # Validate record count
    if df.empty:
        errors.append("The imported file contains no enhancement requests.")
        return errors

    # Validate required text fields
    required_fields = [
        "Request ID",
        "Customer",
        "Request Description",
        "Reason/ Rationale"
    ]

    for field in required_fields:
        missing = (
            df[field].isna()
            | df[field].astype(str).str.strip().eq("")
        )

        if missing.any():
            errors.append(
                f"{field}: {missing.sum()} missing value(s)."
            )

    # Validate unique Request IDs
    request_ids = (
        df["Request ID"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    duplicates = (
        request_ids.notna()
        & request_ids.ne("")
        & request_ids.duplicated(keep=False)
    )

    if duplicates.any():
        errors.append(
            f"{duplicates.sum()} records contain duplicate Request IDs."
        )

    # Validate Customer Tier
    tiers = pd.to_numeric(
        df["Customer Tier"],
        errors="coerce"
    )

    invalid_tiers = ~tiers.isin([1, 2, 3])

    if invalid_tiers.any():
        errors.append(
            f"{invalid_tiers.sum()} invalid Customer Tier rating(s). "
            "Accepted values are 1, 2, and 3."
        )

    # Validate Votes
    votes = pd.to_numeric(
        df["Votes"],
        errors="coerce"
    )

    invalid_votes = (
        votes.isna()
        | (votes < 0)
        | (votes % 1 != 0)
    )

    if invalid_votes.any():
        errors.append(
            f"{invalid_votes.sum()} invalid vote count(s). "
            "Votes must be non-negative whole numbers."
        )

    # Business Impact and Technical Complexity
    # are intentionally excluded from initial validation.
    # These ratings will be assigned by AI and
    # remain subject to human override.

    return errors


uploaded_file = st.file_uploader(
    "Import enhancement requests",
    type=["xlsx", "csv"]
)

if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".xlsx"):
            df = pd.read_excel(uploaded_file)
        else:
            df = pd.read_csv(uploaded_file)

        df.columns = df.columns.astype(str).str.strip()

        st.success("Enhancement requests imported successfully.")

        st.metric("Total Enhancement Requests", len(df))

        st.subheader("Data Validation")

        validation_errors = validate_data(df)

        if validation_errors:
            st.error("Data validation failed.")

            for error in validation_errors:
                st.warning(error)

        else:
            st.success(
                "Data validation passed. "
                "All enhancement requests are ready for AI analysis."
            )

        st.subheader("Imported Enhancement Requests")

        st.dataframe(df, width="stretch")

    except Exception as error:
        st.error(f"Unable to import file: {error}")

else:
    st.info("Upload an Excel or CSV file to begin.")
