import streamlit as st, pandas as pd

from utils.gsheets_handler import get_sheet

st.set_page_config(page_title="Trekking Paths", layout="wide")
st.title("Trekking Paths")

#try:
if True:
    sheet = get_sheet("spreadsheet_manutenzione")
    data = sheet.get_all_records()
    paths = pd.DataFrame(data)
    
# Index(['Data_ Inserimento', 'Manutentori', 'Percorso', 'Sezione_Percorso',
#        'Tipo', 'Note Straordinarie', 'Data Sopralluogo', 'Intervento', 'Km',
#        'Percorribilità', 'Note', 'link_foto', 'link_spese'],
#       dtype='str')
    cols_to_show = ["Data Inserimento", "Manutentori", "Percorso", "Tipo", "Intervento"]
    good_paths = paths[cols_to_show]
    good_paths = good_paths.sort_values(by=['Data Inserimento'])
    selection = st.dataframe(good_paths, width='stretch', hide_index=True,
                             selection_mode="single-row", on_select="rerun")

    if selection.selection.rows:
        selected_idx = selection.selection.rows[0]
        row_data = paths.iloc[selected_idx]
        st.markdown("---")
        st.subheader(f"Dettagli Intervento: {row_data['Percorso']}")

        col1, col2 = st.columns(2)

        with col1:
            st.write(f"**📍 Sezione:** {row_data['Sezione Percorso']}")
            st.write(f"**🔧 Manutentori:** {row_data['Manutentori']}")
            st.write(f"**📝 Note:** {row_data['Note']}")
            if row_data['Note Straordinarie']:
                st.warning(f"Note Straord.: {row_data['Note Straordinarie']}")

        with col2:
            st.write(f"**🛣️ Km:** {row_data['Km']}")
            st.write(f"**✅ Percorribilità:** {row_data['Percorribilità']}")
            
            # Gestione Foto
            if row_data['link_foto']:
                st.image(row_data['link_foto'], caption="Foto del sopralluogo", use_container_width=True)
            else:
                st.info("Nessuna foto disponibile")

        # Link aggiuntivi
        if row_data['link_spese']:
            st.link_button("Visualizza Spese", row_data['link_spese'])

# except Exception as e:
#     st.error(f"Errore di connessione: {e}")
