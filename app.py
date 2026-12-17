import streamlit as st

from services.auth_service import authenticate

if "user" not in st.session_state:
    st.title("Login")
    u = st.text_input("User")
    p = st.text_input("Password", type="password")

    if st.button("Login"):
        user = authenticate(u, p)
        if user:
            st.session_state["user"] = user["user_id"]
            st.session_state["role"] = user["role"]
            st.session_state["allowed_paths"] = user["allowed_paths"].split("|")
            st.rerun()
        else:
            st.error("Invalid credentials")
    st.stop()

 

# Phase 1 (1–2 days)

# ✅ Path table
# ✅ Path details
# ✅ Elevation graph
# ✅ GPX map overlay

# Phase 2

# ✅ Maintenance form
# ✅ CSV persistence
# ✅ Maintenance history

# Phase 3
# ✅ Authentication
# ✅ Permissions
# ✅ Deployment




 

# import os

# PHOTO_DIR = "data/photos"

# def save_photos(path_id, uploaded_files):
#     os.makedirs(f"{PHOTO_DIR}/{path_id}", exist_ok=True)
#     saved = []

#     for f in uploaded_files:
#         out = f"{PHOTO_DIR}/{path_id}/{f.name}"
#         with open(out, "wb") as w:
#             w.write(f.getbuffer())
#         saved.append(out)
#     return saved

# # photos TEXT   -- JSON array or "|" separated



# Prerequisites (one‑time setup)

# 1. Google Cloud project

 

# Create a Google Cloud project

# Enable Google Sheets API

# Enable Google Drive API

 

# 2. Create a Service Account

 

# Create a Service Account

# Create a JSON key

# Download the JSON file

 

# You will get a file like:

# Plain TextMostra più linee

# 3. Share your Google Sheet with the service account

 

# Create a Google Sheet

# Share it with:

 

# my-app@my-project.iam.gserviceaccount.com

 

# ➜ Editor access

 

# 2️⃣ Google Sheet structure (important!)

# Create one Google Sheet with multiple tabs.

# Sheet: maintenance

# First row = header (mandatory)

# report_id | path_id | user_id | date | path_clear | signage | issues | photo_links

 

# pip install streamlit gspread google-auth pandas uuid

 

# services/sheets_service.py 

# import gspread

# from google.oauth2.service_account import Credentials

# import pandas as pd

# SCOPES = [
#     "https://www.googleapis.com/auth/spreadsheets",
#     "https://www.googleapis.com/auth/drive",
# ]

# def get_gsheet_client():
#     creds = Credentials.from_service_account_file(
#         "service_account.json",
#         scopes=SCOPES,
#     )
#     return gspread.authorize(creds)

# def open_sheet(sheet_name):
#     client = get_gsheet_client()
#     return client.open(sheet_name)

# service_account.json use secrets

# import streamlit as st, pandas as pd


# from services.sheets_service import open_sheet

# @st.cache_data(ttl=60)

# def load_maintenance(sheet_name="trekking_app"):
#     sh = open_sheet(sheet_name)
#     ws = sh.worksheet("maintenance")
#     records = ws.get_all_records()
#     return pd.DataFrame(records)

 

# import uuid

# from datetime import date
# from services.sheets_service import open_sheet

# def append_maintenance_report(path_id: str, user_id: str, path_clear: str,
#                               signage: str, issues: str, photo_links: list[str], sheet_name="trekking_app"):
#     sh = open_sheet(sheet_name)
#     ws = sh.worksheet("maintenance")

#     row = [
#         str(uuid.uuid4()),          # report_id
#         path_id,
#         user_id,
#         date.today().isoformat(),
#         path_clear,
#         signage,
#         issues,
#         "|".join(photo_links),
#     ]

#     # ✅ SAFE: append_row is atomic on Google Sheets side
#     ws.append_row(
#         row,
#         value_input_option="USER_ENTERED",
#         insert_data_option="INSERT_ROWS",
#     )

 
# pages/3_Maintenance.py
 

# import streamlit as st

# from services.append_service import append_maintenance_report

# st.title("Maintenance Report")

# path_id = st.session_state.get("path_id")
# user_id = st.session_state.get("user")

# if not path_id or not user_id:
#     st.error("Missing context")
#     st.stop()

# with st.form("maintenance_form"):
#     path_clear = st.radio(
#         "Is the path clear?",
#         ["Yes", "Partially", "No"]
#     )

#     signage = st.radio(
#         "Signage condition",
#         ["Good", "Damaged", "Missing"]
#     )

#     issues = st.text_area("Issues found")

#     photos = st.file_uploader(
#         "Upload photos",
#         accept_multiple_files=True
#     )
#     submit = st.form_submit_button("Submit")

# if submit:
#     photo_links = []

#     # You would upload photos to Google Drive here
#     # and collect their shareable URLs

#     append_maintenance_report(
#         path_id=path_id,
#         user_id=user_id,
#         path_clear=path_clear,
#         signage=signage,
#         issues=issues,
#         photo_links=photo_links,
#     )
#     st.success("Maintenance report submitted ✅")

# Do NOT commit service_account.json

# export GOOGLE_APPLICATION_CREDENTIALS="service_account.json"

# [gcp_service_account]
# type = "service_account"
# client_email = "..."
# private_key = "..."