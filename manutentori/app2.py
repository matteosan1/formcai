import os, streamlit as st

from datetime import date

from ingrandita.interventi_client import InterventiAPI
from ingrandita.photo_utils import encode_attachments

st.set_page_config(page_title="Nuovo Intervento — C.A.I. Siena", page_icon="📝", layout="wide",)
st.title("Manutenzione Sentieri C.A.I. Siena — Inserimento Intervento")
st.caption("Compila i dati dell'intervento. Data e ora di inserimento vengono registrate automaticamente.")

def get_api_url() -> str:
    if hasattr(st, "secrets") and "APPS_SCRIPT_URL" in st.secrets:
        return str(st.secrets["APPS_SCRIPT_URL"]).strip()
    return os.getenv("APPS_SCRIPT_URL", "").strip()

api_url = get_api_url()
if not api_url:
    st.error("Configura `APPS_SCRIPT_URL` in `.streamlit/secrets.toml`.")
    st.stop()

with st.form("form_intervento", clear_on_submit=True):
    st.subheader("1. Operatore e sentiero")
    cf = st.text_input("Codice fiscale operatore *", placeholder="es. RSSMRA80A01I726Z").strip().upper()

    c1, c2 = st.columns(2)
    with c1:
        numero_sentiero = st.text_input("Numero del sentiero *", placeholder="es. 100C")
    with c2:
        tratto = st.text_input("Tratto del sentiero oggetto di manutenzione *")

    tipo_intervento = st.radio("Tipo intervento *", options=["Ordinario", "Straordinario"], horizontal=True,)

    st.subheader("2. Descrizione intervento straordinario")
    descrizione_straordinario = st.text_area("Descrizione intervento straordinario (obbligatoria se Straordinario)", height=90,)

    st.subheader("3. Dati sull'intervento effettuato e stato del sentiero")
    data_intervento = st.date_input("Data intervento *", value=date.today())

    opzioni_lavori = ["Sfalsamento / decespugliamento vegetazione", "Rimozione alberi caduti", "Rifacimento / rinfresco segnavia",
                      "Ripristino paleria / cartellonistica", "Sistemazione fondo / drenaggio", "Altro",]
    lavori_scelti = st.multiselect("Intervento effettuato *", options=opzioni_lavori)
    lavoro_altro = st.text_input("Specifica altro intervento (se selezionato)")

    stato_attuale = st.selectbox(
        "Stato attuale del tratto *",
        options=["Percorribile senza problemi","Percorribile con attenzione", "Parzialmente percorribile", "Non percorribile / chiuso",],
    )

    foto_files = st.file_uploader("Foto georeferenziate ante e post intervento",
                                  type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True,)

    st.subheader("4. Informazioni aggiuntive per il ripristino del sentiero")
    motivi_non_percorribilita = st.text_area("Motivi della non sufficiente percorribilità", height=75)
    interventi_da_effettuare = st.text_area("Interventi da effettuare", height=75)

    st.subheader("5. Spese sostenute")
    km_auto = st.number_input(
        "Km effettuati con la propria auto per l'effettuazione della manutenzione",
        min_value=0.0,
        step=1.0,
        value=0.0,
    )
    spese_files = st.file_uploader(
        "Documentazione comprovante la spesa (scontrini, fatture, ecc.)",
        type=["jpg", "jpeg", "png", "pdf"],
        accept_multiple_files=True,
    )

    st.subheader("6. Note ed osservazioni")
    note = st.text_area("Note ed osservazioni", height=80)

    submitted = st.form_submit_button("Salva intervento", type="primary")

if submitted:
    errori = []
    if not cf:
        errori.append("Il campo **Codice fiscale operatore** è obbligatorio.")
    if not numero_sentiero.strip():
        errori.append("Il campo **Numero del sentiero** è obbligatorio.")
    if not tratto.strip():
        errori.append("Il campo **Tratto del sentiero** è obbligatorio.")
    if tipo_intervento == "Straordinario" and not descrizione_straordinario.strip():
        errori.append("Per un intervento **Straordinario** la descrizione è obbligatoria.")
    if not lavori_scelti:
        errori.append("Seleziona almeno una voce in **Intervento effettuato**.")

    if errori:
        for err in errori:
            st.error(err)
    else:
        lavori_finali = [l for l in lavori_scelti if l != "Altro"]
        if lavoro_altro.strip():
            lavori_finali.append(f"Altro: {lavoro_altro.strip()}")

        payload_data = {
            "cf": cf,
            "numero_sentiero": numero_sentiero.strip(),
            "tratto": tratto.strip(),
            "tipo_intervento": tipo_intervento,
            "descrizione_straordinario": descrizione_straordinario.strip(),
            "data_intervento": data_intervento.isoformat(),
            "intervento_effettuato": "; ".join(lavori_finali),
            "stato_attuale": stato_attuale,
            "foto_files": encode_attachments(foto_files, compress_images=True),
            "motivi_non_percorribilita": motivi_non_percorribilita.strip(),
            "interventi_da_effettuare": interventi_da_effettuare.strip(),
            "km_auto": km_auto,
            "spese_files": encode_attachments(spese_files, compress_images=True),
            "note": note.strip(),
        }

        try:
            with st.spinner("Salvataggio in corso..."):
                res = InterventiAPI(api_url, verify=False).create(payload_data)
            st.cache_data.clear()
            st.success(f"Intervento salvato correttamente ({res.get('timestamp', '')}).")
        except Exception as exc:
            st.error(f"Errore durante il salvataggio: {exc}")