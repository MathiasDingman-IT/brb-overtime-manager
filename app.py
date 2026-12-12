
import streamlit as st
import json
import fitz
import hashlib
from pathlib import Path
from datetime import date, datetime

# --------------------------------------------------
# FILE LOCATIONS
# --------------------------------------------------

BASE_DIR = Path(__file__).parent

DATA_FILE = BASE_DIR / "contract_profile.json"
PRODUCTIONS_FILE = BASE_DIR / "productions.json"
CALL_SHEETS_DIR = BASE_DIR / "call_sheets"
CALL_SHEETS_FILE = BASE_DIR / "call_sheets.json"


# --------------------------------------------------
# DATA STORAGE FUNCTIONS
# --------------------------------------------------

def load_json(file_path, default):
    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            st.error(f"Could not read {file_path.name}.")
    return default


def save_json(file_path, data):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_contract():
    return load_json(DATA_FILE, {
        "category": "Principal",
        "salary": 70500,
        "start_date": "",
        "notes": ""
    })


def save_contract(profile):
    save_json(DATA_FILE, profile)


def load_productions():
    return load_json(PRODUCTIONS_FILE, [])


def save_productions(productions):
    save_json(PRODUCTIONS_FILE, productions)


def load_call_sheets():
    return load_json(CALL_SHEETS_FILE, [])


def save_call_sheets(call_sheets):
    save_json(CALL_SHEETS_FILE, call_sheets)


# --------------------------------------------------
# CALL SHEET PDF FUNCTIONS
# --------------------------------------------------


def extract_pdf_text(pdf_path):
    extracted_pages = []

    try:
        with fitz.open(pdf_path) as document:

            for page_number, page in enumerate(document, start=1):

                words = page.get_text("words")

                page_words = []

                for word in words:
                    x0, y0, x1, y1, text, block_no, line_no, word_no = word[:8]

                    page_words.append({
                        "x": round(x0, 1),
                        "y": round(y0, 1),
                        "x_end": round(x1, 1),
                        "y_end": round(y1, 1),
                        "text": text,
                        "block": block_no,
                        "line": line_no,
                        "word_number": word_no
                    })

                extracted_pages.append({
                    "page": page_number,
                    "words": page_words
                })

        return extracted_pages

    except Exception as error:
        st.error(f"PDF extraction failed: {error}")
        return []
def find_dancer_names(extracted_pages, surname):

    matches = []

    # Ignore older call sheets stored in a different format
    if not isinstance(extracted_pages, list):
        return matches

    for page in extracted_pages:

        if not isinstance(page, dict):
            continue

        page_number = page.get("page")
        words = page.get("words", [])

        for word in words:

            if not isinstance(word, dict):
                continue

            if (
                word.get("text", "").lower() == surname.lower()
                and word.get("block") is not None
            ):

                matches.append({
                    "page": page_number,
                    "name": word["text"],
                    "x": word["x"],
                    "y": word["y"],
                    "block": word.get("block"),
                    "line": word.get("line"),
                    "word_number": word.get("word_number")
                })

    return matches

def find_words_on_same_line(extracted_pages, match):
    
    if match.get("block") is None or match.get("line") is None:
        return []

    matching_words = []

    target_page = match["page"]

    target_block = match["block"]

    target_line = match["line"]

    for page in extracted_pages:

        if page.get("page") != target_page:
            continue

        for word in page.get("words", []):

            if (
                word.get("block") == target_block
                and word.get("line") == target_line
            ):

                matching_words.append(word)

    return matching_words

def find_words_in_same_block(extracted_pages, match):

    if match.get("block") is None:
        return []

    matching_words = []

    target_page = match["page"]
    target_block = match["block"]

    for page in extracted_pages:

        if page.get("page") != target_page:
            continue

        for word in page.get("words", []):

            if word.get("block") == target_block:
                matching_words.append(word)

    return matching_words

def save_uploaded_pdf(uploaded_file, week, call_sheets):
    CALL_SHEETS_DIR.mkdir(exist_ok=True)

    pdf_bytes = uploaded_file.getvalue()
    file_hash = hashlib.sha256(pdf_bytes).hexdigest()

    # Prevent an identical PDF being uploaded twice
    for sheet in call_sheets:
        if sheet.get("file_hash") == file_hash:
            return False, "This exact PDF has already been uploaded."

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{week}_{timestamp}.pdf"
    pdf_path = CALL_SHEETS_DIR / filename

    with open(pdf_path, "wb") as file:
        file.write(pdf_bytes)

    extracted_text = extract_pdf_text(pdf_path)

    if not extracted_text:
        pdf_path.unlink(missing_ok=True)
        return False, (
            "No readable text was found in this PDF. "
            "It may be a scanned document."
        )

    # Automatically make the newest upload the current version
    for sheet in call_sheets:
        if sheet.get("week") == week:
            sheet["is_current"] = False

    new_sheet = {
        "id": file_hash,
        "week": week,
        "filename": uploaded_file.name,
        "stored_filename": filename,
        "uploaded_at": datetime.now().isoformat(timespec="seconds"),
        "file_hash": file_hash,
        "is_current": True,
        "extracted_text": extracted_text
    }

    call_sheets.append(new_sheet)
    save_call_sheets(call_sheets)

    return True, "Call sheet uploaded successfully."


# --------------------------------------------------
# APPLICATION SETUP
# --------------------------------------------------

st.set_page_config(
    page_title="BRB Overtime Manager",
    page_icon="🩰",
    layout="wide"
)

st.title("BRB Overtime Manager")
st.caption("Personal Overtime Management System – Prototype Version 0.5")

contract = load_contract()
productions = load_productions()
call_sheets = load_call_sheets()


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "My Contract",
        "Productions & Casting",
        "Weekly Call Sheets"
    ]
)



# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.header("Dashboard")

    st.write("Welcome to your BRB Overtime Manager.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Saved Productions", len(productions))

    with col2:
        st.metric("Call Sheet Versions", len(call_sheets))

    with col3:
        st.metric("Overtime Paid This Season", "Not yet tracked")

    st.info(
        "Your personal overtime management dashboard. "
        "Further features will be added as development continues."
    )


# --------------------------------------------------
# MY CONTRACT
# --------------------------------------------------

elif page == "My Contract":

    st.header("My Contract")

    with st.form("contract_form"):

        category = st.text_input(
            "Dancer Category",
            value=contract.get("category", "Principal")
        )

        salary = st.number_input(
            "Annual Salary (£)",
            min_value=0.0,
            value=float(contract.get("salary", 70500)),
            step=500.0
        )

        start_date = st.text_input(
            "Contract Start Date",
            value=contract.get("start_date", "")
        )

        notes = st.text_area(
            "Contract Notes",
            value=contract.get("notes", "")
        )

        submitted = st.form_submit_button("Save Contract Profile")

        if submitted:

            updated_profile = {
                "category": category,
                "salary": salary,
                "start_date": start_date,
                "notes": notes
            }

            save_contract(updated_profile)

            st.success("Contract profile saved successfully.")


# --------------------------------------------------
# PRODUCTIONS & CASTING
# --------------------------------------------------

elif page == "Productions & Casting":

    st.header("Productions & Casting")

    st.subheader("Add a Production")

    with st.form("production_form"):

        production_name = st.text_input(
            "Production Name",
            value="The Nutcracker"
        )

        season = st.text_input(
            "Season",
            value="2026/27"
        )

        role = st.text_input("Your Role")

        casting_notes = st.text_area("Casting Notes")

        submitted = st.form_submit_button("Save Production")

        if submitted:

            if production_name.strip():

                new_production = {
                    "production": production_name,
                    "season": season,
                    "role": role,
                    "casting_notes": casting_notes
                }

                productions.append(new_production)
                save_productions(productions)

                st.success("Production saved successfully.")

                st.rerun()

            else:
                st.error("Please enter a production name.")

    st.divider()

    st.subheader("My Saved Productions")

    if productions:

        for index, production in enumerate(productions):

            with st.expander(production.get("production", "Unnamed Production")):

                st.write("Season:", production.get("season", ""))
                st.write("Role:", production.get("role", ""))
                st.write("Casting Notes:", production.get("casting_notes", ""))

    else:
        st.info("No productions have been saved yet.")


# --------------------------------------------------
# WEEKLY CALL SHEETS
# --------------------------------------------------

elif page == "Weekly Call Sheets":

    st.header("Weekly Call Sheets")
    # --------------------------------------------------
    # IDENTIFIED CALL SHEET ENTRIES
    # --------------------------------------------------

    if call_sheets:

        st.subheader("Identified Entries")

        for sheet in call_sheets:

            extracted_pages = sheet.get("extracted_text", [])

            matches = find_dancer_names(extracted_pages, "Dingman")

            for match in matches:

                full_block = find_words_in_same_block(
                    extracted_pages,
                    match
                )

                block_text = " ".join(
                    word.get("text", "")
                    for word in full_block
                )

                st.write(f"PDF page {match['page']}")
                st.write(block_text)
                st.divider()

                
    st.write(
        "Upload and manage your weekly BRB call sheets. "
        "Every revision is retained."
    )

    st.subheader("Upload a Call Sheet")

    with st.form("call_sheet_upload_form", clear_on_submit=True):

        upload_week = st.date_input(
    "Week Commencing (Monday)",
    value=date.today(),
    format="DD/MM/YYYY"

        )

        uploaded_pdf = st.file_uploader(
            "Select BRB Call Sheet PDF",
            type=["pdf"]
        )

        upload_submitted = st.form_submit_button("Upload Call Sheet")

        if upload_submitted:

            if upload_week.weekday() != 0:
                st.error("Please select a Monday as the week commencing date.")

            elif uploaded_pdf is None:
                st.error("Please select a PDF file.")

            else:
                week_string = upload_week.isoformat()

                success, message = save_uploaded_pdf(
                    uploaded_pdf,
                    week_string,
                    call_sheets
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    st.divider()

    st.subheader("Saved Call Sheets")

    if call_sheets:

        weeks = sorted(
            set(sheet["week"] for sheet in call_sheets),
            reverse=True
        )

        for week in weeks:

            weekly_sheets = [
                sheet for sheet in call_sheets
                if sheet["week"] == week
            ]

            weekly_sheets.sort(
                key=lambda sheet: sheet["uploaded_at"],
                reverse=True
            )

            current_sheet = next(
                (sheet for sheet in weekly_sheets if sheet.get("is_current")),
                None
            )

            with st.expander(
                f"Week commencing {week} – {len(weekly_sheets)} version(s)"
            ):

                if current_sheet:
                    st.success(
                        f"Current version: {current_sheet['filename']}"
                    )
                else:
                    st.warning("No version is currently marked as current.")

                for sheet in weekly_sheets:

                    st.write("---")

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.write(f"**{sheet['filename']}**")

                        st.caption(
                            "Uploaded: " + sheet["uploaded_at"].replace("T", " ")
                        )

                        if sheet.get("is_current"):
                            st.success("Current version")
                        else:
                            st.caption("Previous version")

                    with col2:

                        if not sheet.get("is_current"):

                            if st.button(
                                "Mark as current",
                                key=f"current_{sheet['id']}"
                            ):

                                for item in call_sheets:
                                    if item["week"] == week:
                                        item["is_current"] = (
                                            item["id"] == sheet["id"]
                                        )

                                save_call_sheets(call_sheets)
                                st.rerun()

                    with st.expander(
                        f"View extracted text – {sheet['filename']}"
                    ):
                        st.json(sheet.get("extracted_text", []))

    else:

        st.info(
            "No call sheets uploaded yet. "
            "Upload your first weekly PDF above."
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "BRB Overtime Manager | Personal Prototype | Version 0.5"
)
