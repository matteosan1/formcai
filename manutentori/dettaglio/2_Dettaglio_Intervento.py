import streamlit as st

st.set_page_config(page_title="Dettaglio Intervento — C.A.I. Siena", page_icon="🔍", layout="wide",)
st.title("Dettaglio Intervento")

def split_urls(raw: object) -> list[str]:
    if not raw:
        return []
    return [u.strip() for u in str(raw).split(";") if u.strip()]

def drive_view_to_direct_image_url(url: str) -> str:
    if "drive.google.com/file/d/" in url:
        parts = url.split("/file/d/", 1)[1].split("/", 1)
        file_id = parts[0].strip()
        if file_id:
            return f"https://drive.google.com/uc?export=view&id={file_id}"
    return url

record = st.session_state.get("selected_intervento")

if not record:
    st.info("Nessun intervento selezionato. Vai alla pagina **Elenco Interventi** e clicca su una riga.")
    if st.button("Vai all'elenco interventi"):
        st.switch_page("pages/1_Elenco_Interventi.py")
    st.stop()

if st.button("← Torna all'elenco interventi"):
    st.switch_page("pages/1_Elenco_Interventi.py")

st.divider()

col_dati, col_allegati = st.columns([1.2, 1.8])

with col_dati:
    st.subheader("Informazioni intervento")
    st.markdown(f"**Data/Ora inserimento:** {record.get('timestamp', '-')}")
    st.markdown(f"**CF Operatore:** {record.get('cf', '-')}")
    st.markdown(f"**Data intervento:** {record.get('data_intervento', '-')}")
    st.markdown(f"**Sentiero:** {record.get('numero_sentiero', '-')}")
    st.markdown(f"**Tratto:** {record.get('tratto', '-')}")
    st.markdown(f"**Tipo intervento:** {record.get('tipo_intervento', '-')}")
    st.markdown(f"**Stato attuale del tratto:** {record.get('stato_attuale', '-')}")
    st.markdown(f"**Intervento effettuato:** {record.get('intervento_effettuato', '-')}")
    if record.get("descrizione_straordinario"):
        st.markdown(f"**Descrizione straordinario:** {record.get('descrizione_straordinario')}")
    if record.get("motivi_non_percorribilita"):
        st.markdown(f"**Motivi non sufficiente percorribilità:** {record.get('motivi_non_percorribilita')}")
    if record.get("interventi_da_effettuare"):
        st.markdown(f"**Interventi da effettuare:** {record.get('interventi_da_effettuare')}")
    st.markdown(f"**Km auto:** {record.get('km_auto', 0)}")
    if record.get("note"):
        st.markdown(f"**Note ed osservazioni:** {record.get('note')}")

with col_allegati:
    st.subheader("Foto allegate (thumbnail)")
    foto_urls = split_urls(record.get("foto_urls", ""))
    spese_urls = split_urls(record.get("spese_urls", ""))

    if "zoomed_foto_idx" not in st.session_state:
        st.session_state["zoomed_foto_idx"] = None

    if foto_urls:
        st.caption("Clicca su 'Ingrandisci' sotto una thumbnail per aprirla a dimensione maggiore.")
        thumb_cols = st.columns(min(4, len(foto_urls)))
        for idx, raw_url in enumerate(foto_urls):
            direct_url = drive_view_to_direct_image_url(raw_url)
            with thumb_cols[idx % len(thumb_cols)]:
                st.image(direct_url, caption=f"Foto {idx + 1}", width=180)
                if st.button(f"🔍 Ingrandisci #{idx + 1}", key=f"zoom_btn_{idx}"):
                    st.session_state["zoomed_foto_idx"] = idx

        zoom_idx = st.session_state.get("zoomed_foto_idx")
        if zoom_idx is not None and 0 <= zoom_idx < len(foto_urls):
            st.divider()
            st.markdown(f"### Vista ingrandita — Foto #{zoom_idx + 1}")
            c_close, c_link = st.columns([1, 3])
            with c_close:
                if st.button("Chiudi ingrandimento"):
                    st.session_state["zoomed_foto_idx"] = None
                    st.rerun()
            with c_link:
                st.markdown(f"[Apri file originale su Google Drive]({foto_urls[zoom_idx]})")
            st.image(drive_view_to_direct_image_url(foto_urls[zoom_idx]), width="stretch")
    else:
        st.caption("Nessuna foto allegata per questo intervento.")

    if spese_urls:
        st.divider()
        st.markdown("**Documentazione spese**")
        for i, u in enumerate(spese_urls):
            st.markdown(f"- [Allegato spesa {i + 1}]({u})")