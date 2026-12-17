import streamlit as st, gspread

from oauth2client.service_account import ServiceAccountCredentials

def get_sheet(sheet_label):
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds_dict = dict(st.secrets["connections"]["gsheets"])
    creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    client = gspread.authorize(creds)
    return client.open_by_key(st.secrets["connections"]["gsheets"][sheet_label]).sheet1
