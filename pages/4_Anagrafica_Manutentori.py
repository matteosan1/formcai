import streamlit as st
import pandas as pd
from utils.gsheets_handler import get_sheet

st.set_page_config(page_title="Gestione Manutentori", layout="wide")

st.title("🌲 Gestione Anagrafica Manutentori")

try:
    sheet = get_sheet("spreadsheet_anagrafica")
    
    data = sheet.get_all_records()
    df = pd.DataFrame(data)

    if "cognome e nome" in df.columns:
        df = df.sort_values(by="cognome e nome").reset_index(drop=True)

    st.info("💡 **Istruzioni:** Fai doppio clic sulle celle per modificare, usa l'ultima riga per aggiungere, seleziona una riga e premi 'Canc' per eliminare.")
    edited_df = st.data_editor(df, num_rows="dynamic", use_container_width=True, key="editor_anagrafica")

    if st.button("💾 Salva modifiche su Google Sheets"):
        try:
            header = edited_df.columns.tolist()
            values = edited_df.fillna("").values.tolist()            
            all_values = [header] + values
            sheet.clear()
            sheet.update('A1', all_values)
            
            st.success("✅ Foglio aggiornato con successo!")
            st.rerun() # Ricarica per confermare l'ordinamento e i dati
            
        except Exception as save_error:
            st.error(f"Errore durante il salvataggio: {save_error}")

except Exception as e:
    st.error(f"Errore di connessione: {e}")