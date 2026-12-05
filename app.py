
import streamlit as st
import json
from pathlib import Path

# Application settings
st.set_page_config(
    page_title="BRB Overtime Manager",
    page_icon="🩰",
    layout="wide"
)

# Local storage files
DATA_FILE = Path(__file__).parent / "contract_profile.json"
PRODUCTIONS_FILE = Path(__file__).parent / "productions.json"


# Load contract information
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


# Load productions
def load_productions():
    if PRODUCTIONS_FILE.exists():
        try:
            with open(PRODUCTIONS_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return []
    return []


# Save productions
def save_productions(productions):
    with open(PRODUCTIONS_FILE, "w", encoding="utf-8") as file:
        json.dump(productions, file, indent=4)


# Load saved information
contract = load_contract()
productions = load_productions()


# Main heading
st.title("🩰 BRB Overtime Manager")
st.subheader("2026/27 Season")
st.caption("The Nutcracker | Personal Overtime Dashboard")


# Navigation
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a section",
    ["Dashboard", "My Contract", "Productions & Casting"]
)


# DASHBOARD
if page == "Dashboard":

    st.header("My Overtime Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Overtime Hours", "0.0")
    col2.metric("Estimated Overtime Value", "£0.00")
    col3.metric("Outstanding Claims", "0")

    st.divider()

    st.subheader("Welcome")
    st.write("Your personal BRB overtime management dashboard.")


# MY CONTRACT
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


# PRODUCTIONS AND CASTING
elif page == "Productions & Casting":

    st.header("🎭 Productions & Casting")
    st.write("Manage your productions and personal casting information.")

    st.subheader("Add a Production")

    with st.form("production_form"):

        production_name = st.text_input(
            "Production name",
            value="The Nutcracker"
        )

        season = st.text_input(
            "Season",
            value="2026/27"
        )

        role = st.text_input(
            "Your role",
            placeholder="Enter your role"
        )

        casting_notes = st.text_area(
            "Casting notes",
            placeholder="Add any relevant casting information..."
        )

        submitted = st.form_submit_button("Save Production")

        if submitted:

            if production_name.strip() and role.strip():

                new_production = {
                    "production": production_name,
                    "season": season,
                    "role": role,
                    "casting_notes": casting_notes
                }

                productions.append(new_production)

                try:
                    save_productions(productions)
                    st.success("Production saved successfully.")
                except OSError as error:
                    productions.pop()
                    st.error(f"Could not save production: {error}")

            else:
                st.warning("Please enter a production name and your role.")

    st.divider()

    st.subheader("My Saved Productions")

    if productions:

        for number, production in enumerate(productions, start=1):

            with st.expander(
                f"{production['production']} – {production['season']}"
            ):

                st.write(f"**Your role:** {production['role']}")
                st.write(
                    f"**Casting notes:** {production['casting_notes'] or 'None added'}"
                )

    else:
        st.info("No productions have been added yet.")


st.divider()
st.caption("BRB Overtime Manager | Prototype Version 0.4")
