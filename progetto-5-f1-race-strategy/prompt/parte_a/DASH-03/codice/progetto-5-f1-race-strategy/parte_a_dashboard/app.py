"""Ingresso Streamlit: navigazione, filtri globali e riepilogo della stagione."""
import streamlit as st
from gestione_dati import carica_dati, filtra
import dashboard_piloti
import dashboard_scuderie

st.set_page_config(page_title='Formula 1 Analytics | 2024', page_icon='🏁', layout='wide')
# Larghezza fluida, senza il limite di 1500 px della versione precedente.
st.markdown('''<style>
.block-container {max-width: 100%; padding: 2rem clamp(1rem, 3vw, 3rem) 2rem;}
.f1-header {border-left: 6px solid #E10600; padding: 4px 18px; margin: 0 0 12px;}
.f1-header h1 {font-size: clamp(1.7rem, 3vw, 2.8rem); margin:0; padding:0; letter-spacing:-.04em; font-weight:850;}
.f1-header p {color:#B5BDC9; margin:4px 0; font-size:.85rem; letter-spacing:.12em;}
.f1-grid {display:grid; grid-template-columns:repeat(auto-fit,minmax(min(150px,100%),1fr)); gap:12px; margin:8px 0 16px;}
.f1-kpi {background:#1C2029; border:1px solid #343946; border-top:3px solid var(--accent); border-radius:8px; padding:12px 15px; min-height:92px;}
.f1-label {color:#BEC5D0; font-size:.85rem;}
.f1-value {font-size:clamp(1.45rem,2vw,2rem); font-weight:750; font-variant-numeric:tabular-nums;}
.f1-profile {display:grid; grid-template-columns: minmax(150px, 220px) minmax(0,1fr); gap:18px; align-items:center; background:#171A22; border:1px solid #343946; border-left:4px solid var(--accent); border-radius:10px; padding:16px; margin:8px 0;}
.f1-profile h2 {margin:0; padding:0; font-size:clamp(1.35rem,2.4vw,2.15rem);}
.f1-teams {display:grid; grid-template-columns:repeat(auto-fit,minmax(min(250px,100%),1fr)); gap:10px; margin-top:10px;}
.f1-team {background:#1C2029; border:1px solid #343946; border-radius:8px; padding:10px; display:grid; grid-template-columns:65px minmax(0,1fr); align-items:center; gap:10px;}
.f1-team strong {display:block;}
.f1-img {display:flex; align-items:center; justify-content:center; width:100%; overflow:hidden; min-width:0;}
.f1-img img {width:100%; height:100%; object-fit:contain; object-position:center;}
.f1-driver {height:155px; max-width:200px; margin:auto;} .f1-logo {height:65px;} .f1-car {height:100px; max-width:480px;} .f1-small {height:105px;}
.f1-placeholder {height:100%; width:100%; display:flex; align-items:center; justify-content:center; background:#202531; border:1px dashed #49505d; border-radius:7px; color:#AEB7C6; font-size:.76rem; text-align:center; padding:5px;}
.f1-country {display:flex; align-items:center; gap:8px; color:#CDD3DD; font-size:.9rem; margin:6px 0;}
.f1-country img {width:28px; height:18px; object-fit:contain;}
.f1-roster {display:grid; grid-template-columns:repeat(auto-fit,minmax(min(235px,100%),1fr)); gap:12px; margin:8px 0 16px;}
.f1-person {background:#1C2029; border:1px solid #343946; border-radius:8px; padding:12px; display:grid; grid-template-columns:90px minmax(0,1fr); gap:12px; align-items:center;}
.f1-person strong {font-size:1rem;} .f1-person .f1-value {font-size:1.45rem;}
.f1-track {height:7px; border-radius:5px; background:#343946; overflow:hidden; margin-top:6px;}
.f1-fill {height:100%; border-radius:5px; background:var(--accent);}
@media(max-width:700px) {.f1-profile {grid-template-columns:1fr;} .f1-profile > .f1-img {max-width:200px; margin:auto;} .f1-grid {grid-template-columns:repeat(2,minmax(0,1fr));}}
</style><div class="f1-header"><p>DATA SCIENCE / STAGIONE 2024</p><h1>FORMULA 1 ANALYTICS</h1><p>ANALISI DELLE PRESTAZIONI · PILOTI E SCUDERIE</p></div>''', unsafe_allow_html=True)

@st.cache_data
def dati():
    return carica_dati()


def main():
    try:
        d = dati()
    except (OSError, ValueError, KeyError) as e:
        st.error(f'Impossibile caricare i dati: {e}')
        return
    if d.empty:
        st.info('Nessun risultato della stagione 2024 disponibile.')
        return
    with st.sidebar:
        st.header('Controllo gara')
        pagina = st.radio('Dashboard', ['Piloti', 'Scuderie'])
        st.divider()
        st.subheader('Filtri globali')
        minimo, massimo = int(d['round'].min()), int(d['round'].max())
        intervallo = st.slider('Intervallo di round', minimo, massimo, (minimo, massimo)) if minimo != massimo else (minimo, massimo)
        scelta = st.radio('Sessioni', ['Entrambe le sessioni', 'Solo GP', 'Solo Sprint'])
        sessioni = {'Entrambe le sessioni':['GP','SPRINT'], 'Solo GP':['GP'], 'Solo Sprint':['SPRINT']}[scelta]
        st.caption('Fonte: quattro CSV locali · stagione 2024')
    filtrati = filtra(d, intervallo, sessioni)
    # Un weekend può contenere due sessioni: contiamo separatamente le chiavi.
    dashboard_piloti.schede({'Weekend':filtrati.raceId.nunique(), 'Piloti':filtrati.driverId.nunique(),
                             'Scuderie':filtrati.constructorId.nunique(),
                             'Punti assegnati':filtrati.points.sum()})
    n_sessioni = len(filtrati[['raceId','sessionType']].drop_duplicates())
    st.caption(f'Round {intervallo[0]}–{intervallo[1]} · {scelta} · {n_sessioni} sessioni · {len(filtrati)} risultati')
    if filtrati.empty:
        st.info('Nessun risultato per questi filtri. Seleziona un altro intervallo o tipo di sessione.')
        return
    gp = 'GP' in sessioni
    if not gp:
        st.info('Sessioni Sprint: gli indicatori specifici dei GP sono N/D.')
    if pagina == 'Piloti':
        dashboard_piloti.mostra(filtrati, gp)
    else:
        dashboard_scuderie.mostra(filtrati, gp)

if __name__ == '__main__':
    main()
