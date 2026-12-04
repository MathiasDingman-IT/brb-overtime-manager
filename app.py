
import streamlit as st
import json
from pathlib import Path

# Application settings
st.set_page_config(
    page_title="BRB Overtime Manager",
    page_icon="🩰",
    layout="wide"
)

# Permanent storage location
DATA_FILE = Path(__file__).parent / "contract_profile.json"


# Load saved contract information
def load_contract():
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return {}

    return {}


# Save contract information
def save_contract(profile):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(profile, file, indent=4)


# Load existing information
contract = load_contract()


# Main heading
st.title("🩰 BRB Overtime Manager")
st.subheader("2026/27 Season")
st.caption("The Nutcracker | Personal Overtime Dashboard")


# Navigation
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a section",
    ["Dashboard", "My Contract"]
)


# Dashboard
if page == "Dashboard":

    st.header("My Overtime Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Overtime Hours", "0.0")
    col2.metric("Estimated Overtime Value", "£0.00")
    col3.metric("Outstanding Claims", "0")

    st.divider()

    st.subheader("Welcome")
    st.write("Your personal BRB overtime management dashboard.")


# My Contract
elif page == "My Contract":

    st.header("📄 My Contract")
    st.write("Your personal contract profile.")

    st.subheader("Employment Details")

    dancer_category = st.text_input(
        "Dancer category",
        value=contract.get("category", "Principal")
    )

    annual_salary = st.number_input(
        "Annual salary (£)",
        min_value=0.0,
        value=float(contract.get("salary", 70500.0)),
        step=500.0
    )

    contract_start = st.text_input(
        "Contract start date",
        value=contract.get("start_date", ""),
        placeholder="Enter date"
    )

    st.divider()

    st.subheader("Contract Notes")

    contract_notes = st.text_area(
        "Notes about your contract or negotiated terms",
        value=contract.get("notes", ""),
        placeholder="Add any relevant notes here..."
    )

    if st.button("Save Contract Profile"):

        updated_profile = {
            "category": dancer_category,
            "salary": annual_salary,
            "start_date": contract_start,
            "notes": contract_notes
        }

        try:
            save_contract(updated_profile)
            st.success("Your contract profile has been saved permanently.")
        except OSError as error:
            st.error(f"Could not save your profile: {error}")

st.divider()
st.caption("BRB Overtime Manager | Prototype Version 0.3")
