import os, pandas as pd, streamlit as st

from pydantic import ValidationError

from api_client import ManutentoriAPI
from models import Manutentore

st.set_page_config(page_title="Anagrafica Manutentori", page_icon="🥾", layout="wide")
st.title("Gestione Anagrafica Manutentori")

def get_api_url() -> str:
    if hasattr(st, "secrets") and "APPS_SCRIPT_URL" in st.secrets:
        return str(st.secrets["APPS_SCRIPT_URL"]).strip()
    return os.getenv("APPS_SCRIPT_URL", "").strip()

api_url = get_api_url()

with st.sidebar:
    st.header("Azioni")
    if st.button("🔄 Ricarica dati", width="stretch"):
        st.cache_data.clear()
        st.rerun()

if not api_url:
    st.info("Inserisci l'URL `/exec` della Web App nella barra laterale o in `.streamlit/secrets.toml`.")
    st.stop()

api = ManutentoriAPI(api_url)

@st.cache_data(ttl=30, show_spinner="Caricamento anagrafica...")
def load_records(url: str) -> list[Manutentore]:
    return ManutentoriAPI(url, verify=False).list_all()

try:
    records = load_records(api_url)
except Exception as exc:
    st.error(f"Errore nel caricamento dati: {exc}")
    st.stop()

def clear_and_rerun():
    st.cache_data.clear()
    st.rerun()

def _format_sentieri(sentieri: list[str]) -> str:
    if not sentieri:
        return ""
    puliti = [str(s).strip().strip("[]'\"") for s in sentieri if str(s).strip().strip("[]'\"")]
    return "; ".join(puliti)

def _label(r: Manutentore) -> str:
    full_name = f"{r.cognome} {r.nome}".strip() or "(Senza nome)"
    return f"[{r.cf}] {full_name}" if r.cf else full_name   

tab_elenco, tab_nuovo, tab_modifica, tab_elimina = st.tabs(
    ["📋 Elenco", "➕ Nuovo", "✏️ Modifica", "🗑️ Elimina"]
)

with tab_elenco:
    c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
    with c1:
        query = st.text_input("Cerca (cognome, nome, cf, sentieri, note...)", "").strip().lower()
    with c2:
        filtro_attivo = st.selectbox("Attivo", ["Tutti", "Solo attivi", "Solo non attivi"])
    with c3:
        filtro_piattaforma = st.selectbox("Piattaforma", ["Tutti", "Sì", "No"])
    with c4:
        st.metric("Record totali", len(records))

    filtered = records
    if filtro_attivo == "Solo attivi":
        filtered = [r for r in filtered if r.attivo]
    elif filtro_attivo == "Solo non attivi":
        filtered = [r for r in filtered if not r.attivo]

    if filtro_piattaforma == "Sì":
        filtered = [r for r in filtered if r.piattaforma]
    elif filtro_piattaforma == "No":
        filtered = [r for r in filtered if not r.piattaforma]

    #if query:
    rows_for_df = [
        {
            "cognome": r.cognome,
            "nome": r.nome,
            "cf": r.cf,
            "gilet": r.gilet,
            "piattaforma": r.piattaforma,
            "attivo": r.attivo,
            "telefono": r.telefono,
            "email": r.email,
            "sentieri": _format_sentieri(r.sentieri),
            "note": r.note,
        }
        for r in filtered
        ]   

    df = pd.DataFrame(rows_for_df)
    if not df.empty:
        st.dataframe(
            df,
            width="stretch",
            hide_index=True,
            column_config={
                "piattaforma": st.column_config.CheckboxColumn("Piattaforma"),
                "attivo": st.column_config.CheckboxColumn("Attivo"),
            },
        )
        st.caption(
            f"Visualizzati: **{len(filtered)}** | "
            f"Attivi: **{sum(1 for r in filtered if r.attivo)}** | "
            f"Piattaforma: **{sum(1 for r in filtered if r.piattaforma)}**"
        )
    else:
        st.warning("Nessun record trovato con i filtri attuali.")

with tab_nuovo:
    with st.form("form_create", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            cognome = st.text_input("Cognome")
            nome = st.text_input("Nome")
            cf = st.text_input("CF *")
            gilet = st.text_input("Gilet")
            telefono = st.text_input("Telefono")
        with c2:
            email = st.text_input("Email")
            sentieri_raw = st.text_input(
                "Sentieri (separati da virgola o punto e virgola)",
                placeholder="es. 100C, 105",
            )
            note = st.text_input("Note")
            piattaforma = st.checkbox("Piattaforma", value=False)
            attivo = st.checkbox("Attivo", value=True)

        if st.form_submit_button("Salva", type="primary"):
            try:
                record = Manutentore(
                    cognome=cognome,
                    nome=nome,
                    cf=cf,
                    gilet=gilet,
                    piattaforma=piattaforma,
                    attivo=attivo,
                    telefono=telefono,
                    email=email,
                    sentieri=sentieri_raw.split(","),
                    note=note,
                )
                api.create(record)
                st.success("Record inserito correttamente.")
                clear_and_rerun()
            except ValidationError as ve:
                st.error(f"Errore di validazione:\n{ve}")
            except Exception as exc:
                st.error(f"Errore salvataggio: {exc}")

with tab_modifica:
    updatable = [r for r in records if r.cf]
    if not updatable:
        st.info("Nessun record con CF disponibile per la modifica.")
    else:
        options = {_label(r): r for r in updatable}
        selected_key = st.selectbox("Seleziona manutentore", list(options.keys()))
        curr = options[selected_key]

        with st.form("form_update"):
            c1, c2 = st.columns(2)
            with c1:
                cognome = st.text_input("Cognome", value=curr.cognome)
                nome = st.text_input("Nome", value=curr.nome)
                cf = st.text_input("CF", value=curr.cf)
                gilet = st.text_input("Gilet", value=curr.gilet)
                telefono = st.text_input("Telefono", value=curr.telefono)
            with c2:
                email = st.text_input("Email", value=curr.email)
                sentieri_raw = st.text_input(
                    "Sentieri (separati da virgola o punto e virgola)",
                    value="; ".join(curr.sentieri),
                )
                note = st.text_input("Note", value=curr.note)
                piattaforma = st.checkbox("Piattaforma", value=curr.piattaforma)
                attivo = st.checkbox("Attivo", value=curr.attivo)

            if st.form_submit_button("Aggiorna", type="primary") and curr.cf:
                try:
                    updated = Manutentore(
                        cognome=cognome,
                        nome=nome,
                        cf=cf,
                        gilet=gilet,
                        piattaforma=piattaforma,
                        attivo=attivo,
                        telefono=telefono,
                        email=email,
                        sentieri=sentieri_raw.split(","),
                        note=note,
                    )
                    api.update(curr.cf, updated)
                    st.success(f"Record [{curr.cf}] aggiornato.")
                    clear_and_rerun()
                except ValidationError as ve:
                    st.error(f"Errore di validazione:\n{ve}")
                except Exception as exc:
                    st.error(f"Errore aggiornamento: {exc}")

with tab_elimina:
    deletable = [r for r in records if r.cf]
    if not deletable:
        st.info("Nessun record con CF disponibile per l'eliminazione.")
    else:
        del_options = {_label(r): r for r in deletable}
        del_key = st.selectbox("Seleziona manutentore da eliminare", list(del_options.keys()))
        target = del_options[del_key]

        st.warning(f"Confermi l'eliminazione di **{_label(target)}**?")
        ok_del = st.checkbox("Sì, elimina definitivamente")
        if st.button("Elimina", type="primary", disabled=not ok_del) and target.cf:
            try:
                api.delete(target.cf)
                st.success(f"Record [{target.cf}] eliminato.")
                clear_and_rerun()
            except Exception as exc:
                st.error(f"Errore eliminazione: {exc}")
