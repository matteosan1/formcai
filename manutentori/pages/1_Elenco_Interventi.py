import os, pandas as pd, streamlit as st

from ingrandita.interventi_client import InterventiAPI

st.set_page_config(page_title="Elenco Interventi — C.A.I. Siena", page_icon="📋", layout="wide",)
st.title("Elenco Interventi Effettuati")

def get_api_url() -> str:
    if hasattr(st, "secrets") and "APPS_SCRIPT_URL" in st.secrets:
        return str(st.secrets["APPS_SCRIPT_URL"]).strip()
    return os.getenv("APPS_SCRIPT_URL", "").strip()

api_url = get_api_url()
if not api_url:
    st.error("Configura `APPS_SCRIPT_URL` in `.streamlit/secrets.toml`.")
    st.stop()

with st.sidebar:
    st.header("Azioni")
    if st.button("🔄 Aggiorna elenco", width="stretch"):
        st.cache_data.clear()
        st.rerun()

@st.cache_data(ttl=30, show_spinner="Caricamento interventi...")
def load_interventi(url: str) -> list[dict]:
    return InterventiAPI(url, verify=False).list_all()

try:
    interventi = load_interventi(api_url)
except Exception as exc:
    st.error(f"Errore nel caricamento interventi: {exc}")
    st.stop()

if not interventi:
    st.info("Nessun intervento presente.")
    st.stop()

c1, c2, c3 = st.columns([2, 1, 1])
with c1:
    filtro = st.text_input("Cerca per sentiero, tratto, CF o note", "").strip().lower()
with c2:
    tipo_filtro = st.selectbox("Tipo intervento", ["Tutti", "Ordinario", "Straordinario"])
with c3:
    st.metric("Totale interventi", len(interventi))

filtered = interventi
if tipo_filtro != "Tutti":
    filtered = [r for r in filtered if str(r.get("tipo_intervento", "")).lower() == tipo_filtro.lower()]

if filtro:
    filtered = [
        r
        for r in filtered
        if filtro
        in " ".join(
            str(r.get(k, ""))
            for k in (
                "timestamp",
                "cf",
                "numero_sentiero",
                "tratto",
                "tipo_intervento",
                "data_intervento",
                "intervento_effettuato",
                "stato_attuale",
                "note",
            )
        ).lower()
    ]

if not filtered:
    st.warning("Nessun intervento corrisponde ai filtri.")
    st.stop()

df = pd.DataFrame(filtered)
st.caption("Clicca su una riga della tabella per aprire la pagina di dettaglio dell'intervento.")

event = st.dataframe(df, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row",)

#selected_rows = event.selection.rows if event and event.selection else []
selection = event.get("selection") if isinstance(event, dict) else getattr(event, "selection", None)
selected_rows = selection.get("rows", []) if isinstance(selection, dict) else getattr(selection, "rows", [])
if selected_rows:
    chosen = filtered[selected_rows[0]]
    st.session_state["selected_intervento"] = chosen
    st.switch_page("pages/2_Dettaglio_Intervento.py")