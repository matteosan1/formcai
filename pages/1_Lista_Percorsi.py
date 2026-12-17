import streamlit as st, pandas as pd

from utils.gsheets_handler import get_sheet

st.set_page_config(page_title="Trekking Paths", layout="wide")
st.title("Trekking Paths")

try:
    sheet = get_sheet("spreadsheet_percorsi")
    data = sheet.get_all_records()
    paths = pd.DataFrame(data)
    print (paths.head())
    paths['ref'] = paths['ref'].astype('str')
    st.write("Select a path to view details")

    # id,source,cai_scale,from,to,ref,sda,issues_status,issues_description,issues_last_update,updated_at,
    # ascent,ele_to,osm_id,descent,ele_max,ele_min,distance,ele_from,roundtrip,
    # duration_forward,duration_backward,validation_date,ref_REI

    cols_to_show = ["ref", "from", "to", "cai_scale", "issues_status"]
    good_paths = paths.loc[paths['sda'] == 4, cols_to_show]
    good_paths = good_paths.sort_values(by=['ref'])
    selection = st.dataframe(good_paths, width='stretch', hide_index=True,
                             selection_mode="single-row", on_select="rerun")

    if selection and selection["selection"]["rows"]:
        idx = selection["selection"]["rows"][0]
        real_index = good_paths.index[idx]
        selected_path = paths.iloc[real_index].to_dict()
        st.session_state["selected_path"] = selected_path
        st.switch_page("pages/2_Path_Details.py")

except Exception as e:
    st.error(f"Errore di connessione: {e}")
