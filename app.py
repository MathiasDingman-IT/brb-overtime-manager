
import streamlit as st

st.set_page_config(
    page_title="BRB Overtime Manager",
    page_icon="🩰",
    layout="wide"
)

st.title("🩰 BRB Overtime Manager")
st.subheader("2026/27 Season")
st.caption("The Nutcracker | Personal Overtime Dashboard")

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Choose a section",
    ["Dashboard", "My Contract"]
)

if page == "Dashboard":
    st.header("My Overtime Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Overtime Hours", "0.0")
    col2.metric("Estimated Overtime Value", "£0.00")
    col3.metric("Outstanding Claims", "0")

    st.divider()
    st.subheader("Welcome")
    st.write("Your personal BRB overtime management dashboard.")

elif page == "My Contract":
    st.header("📄 My Contract")
    st.write("Your personal contract profile.")

    st.subheader("Employment Details")

    dancer_category = st.text_input(
        "Dancer category",
        value="Principal"
    )

    annual_salary = st.number_input(
        "Annual salary (£)",
        min_value=0.0,
        value=70500.0,
        step=500.0
    )

    contract_start = st.text_input(
        "Contract start date",
        placeholder="Enter date"
    )

    st.divider()

    st.subheader("Contract Notes")

    contract_notes = st.text_area(
        "Notes about your contract or negotiated terms",
        placeholder="Add any relevant notes here..."
    )

    if st.button("Save Contract Profile"):
        st.session_state["contract_profile"] = {
            "category": dancer_category,
            "salary": annual_salary,
            "start_date": contract_start,
            "notes": contract_notes
        }
        st.success("Contract profile saved for this session.")

    if "contract_profile" in st.session_state:
        st.info("Your contract profile has been saved for this session.")

st.divider()
st.caption("BRB Overtime Manager | Prototype Version 0.2")
