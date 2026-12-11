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
/* La griglia risponde alla larghezza reale del contenuto, anche con sidebar aperta. */
.f1-kpi-wrap {container-name:f1-kpis; container-type:inline-size; width:100%;}
.f1-grid {display:grid; grid-template-columns:minmax(0,1fr); gap:12px; margin:8px 0 16px;}
.f1-kpi {background:#1C2029; border:1px solid #343946; border-top:3px solid var(--accent); border-radius:8px; padding:12px 15px; min-height:92px; min-width:0; overflow-wrap:anywhere;}
.f1-label {color:#BEC5D0; font-size:.85rem;}
.f1-value {font-size:clamp(1.45rem,2vw,2rem); font-weight:750; font-variant-numeric:tabular-nums;}
/* Sei KPI: solo 1, 2, 3 o 6 colonne. Il riepilogo generale resta separato. */
@container f1-kpis (min-width:340px) {
    .f1-grid {grid-template-columns:repeat(2,minmax(0,1fr));}
}
@container f1-kpis (min-width:580px) {
    .f1-grid--six {grid-template-columns:repeat(3,minmax(0,1fr));}
}
@container f1-kpis (min-width:680px) {
    .f1-grid--summary {grid-template-columns:repeat(4,minmax(0,1fr));}
}
@container f1-kpis (min-width:960px) {
    .f1-grid--six {grid-template-columns:repeat(6,minmax(0,1fr));}
}
/* Flex-wrap adatta il profilo allo spazio effettivo, non alla sola finestra. */
.f1-profile {display:flex; flex-wrap:wrap; gap:16px; align-items:center; background:#171A22; border:1px solid #343946; border-left:4px solid var(--accent); border-radius:10px; padding:16px; margin:8px 0;}
.f1-profile > .f1-img {flex:0 1 250px; max-width:100%; margin:0 auto;}
.f1-profile > div:not(.f1-img) {flex:1 1 320px; min-width:0;}
.f1-profile h2 {margin:0; padding:0; font-size:clamp(1.35rem,2.4vw,2.15rem);}
/* Per Bearman (o altri sostituti), le schede team si affiancano solo se capienti. */
.f1-teams {display:grid; grid-template-columns:repeat(auto-fit,minmax(min(470px,100%),1fr)); gap:10px; margin-top:10px;}
.f1-team {background:#1C2029; border:1px solid #343946; border-radius:8px; padding:10px; display:flex; flex-wrap:wrap; align-items:center; gap:12px;}
/* Nome e logo formano un unico blocco centrato rispetto alla monoposto. */
.f1-team > .f1-team-brand {flex:0 1 110px; min-width:0; max-width:100%; margin:0 auto; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:5px; text-align:center;}
.f1-team-brand strong {display:block; margin:0; overflow-wrap:anywhere;}
.f1-team > .f1-car {flex:1 1 220px; min-width:0;}
/* Se lo spazio è insufficiente, il blocco del marchio e la vettura vanno a capo. */
/* Dimensioni massime dei riquadri, senza forzare le proporzioni dei PNG. */
.f1-img {display:flex; align-items:center; justify-content:center; width:100%; min-width:0; border-radius:8px;}
.f1-img img {display:block; width:auto; height:auto; max-width:100%; max-height:100%; object-fit:contain; object-position:center; border-radius:8px;}
.f1-driver {height:250px; max-width:250px; margin:auto;}
.f1-logo {height:110px;}
.f1-profile > .f1-logo {height:180px;}
.f1-car {height:180px; max-width:100%;}
.f1-small {height:160px; max-width:160px; margin:auto;}
.f1-placeholder {height:100%; width:100%; display:flex; align-items:center; justify-content:center; background:#202531; border:1px dashed #49505d; border-radius:7px; color:#AEB7C6; font-size:.76rem; text-align:center; padding:5px;}
.f1-country {display:flex; align-items:center; gap:8px; color:#CDD3DD; font-size:.9rem; margin:6px 0;}
.f1-country img {width:28px; height:18px; object-fit:contain;}
/* Le schede contributi accolgono anche tre o più piloti, senza tagliare il testo. */
.f1-roster {display:grid; grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr)); gap:12px; margin:8px 0 16px;}
.f1-person {background:#1C2029; border:1px solid #343946; border-radius:8px; padding:12px; display:flex; flex-wrap:wrap; gap:12px; align-items:center;}
.f1-person > .f1-img {flex:0 1 160px;}
.f1-person > div:not(.f1-img) {flex:1 1 140px; min-width:0; overflow-wrap:anywhere;}
.f1-person strong {font-size:1rem;} .f1-person .f1-value {font-size:1.45rem;}
.f1-track {height:7px; border-radius:5px; background:#343946; overflow:hidden; margin-top:6px;}
.f1-fill {height:100%; border-radius:5px; background:var(--accent);}
/* Pulsanti nativi: solo il selezionato ha il colore della sessione. */
.f1-sidebar-title {border-left:4px solid #E10600; padding-left:12px; margin:4px 0 18px;}
.f1-sidebar-title strong {font-size:1.35rem; letter-spacing:-.03em;}
.f1-sidebar-title span {font-size:.75rem; color:#B5BDC9; letter-spacing:.12em;}
[data-testid="stSidebar"] button[kind="primary"] {font-weight:700;}
[data-testid="stSidebar"] .st-key-f1_gp button[kind="primary"] {background:#A78BFA; border-color:#A78BFA; color:#101218;}
[data-testid="stSidebar"] .st-key-f1_sprint button[kind="primary"] {background:#FBBF24; border-color:#FBBF24; color:#101218;}
[data-testid="stSidebar"] .st-key-f1_both button[kind="primary"] {background:#E10600; border-color:#E10600; color:white;}
</style><div class="f1-header"><p>DATA SCIENCE / STAGIONE 2024</p><h1>FORMULA 1 ANALYTICS</h1><p>ANALISI DELLE PRESTAZIONI · PILOTI E SCUDERIE</p></div>''', unsafe_allow_html=True)

@st.cache_data
def dati():
    return carica_dati()


SESSIONI = {'Entrambe le sessioni': ['GP','SPRINT'], 'Solo GP': ['GP'], 'Solo Sprint': ['SPRINT']}


def imposta(chiave, valore):
    st.session_state[chiave] = valore


def aggiorna_inizio():
    """Il cambio del round iniziale non può lasciare la fine prima dell'inizio."""
    stato = st.session_state
    stato['f1_dal'] = stato['_widget_f1_dal']
    stato['f1_al'] = max(stato['f1_dal'], stato['f1_al'])


def ripristina_filtri(minimo, massimo):
    st.session_state.update({'f1_dal': minimo, 'f1_al': massimo,
                             'f1_sessione': 'Entrambe le sessioni'})


def barra_laterale(d):
    # Calendario ricavato dai risultati integrati, indipendente dai filtri.
    calendario = d[['round','grandPrixName']].drop_duplicates().sort_values('round')
    nomi = dict(zip(calendario['round'].astype(int), calendario.grandPrixName))
    rounds = list(nomi)
    minimo, massimo = rounds[0], rounds[-1]
    stato = st.session_state
    if stato.get('f1_pagina') not in ('Piloti','Scuderie'):
        stato['f1_pagina'] = 'Piloti'
    if stato.get('f1_sessione') not in SESSIONI:
        stato['f1_sessione'] = 'Entrambe le sessioni'
    if stato.get('f1_dal') not in rounds:
        stato['f1_dal'] = minimo
    if stato.get('f1_al') not in rounds or stato['f1_al'] < stato['f1_dal']:
        stato['f1_al'] = massimo
    with st.sidebar:
        st.markdown('<div class="f1-sidebar-title"><strong>F1 ANALYTICS</strong><br>'
                    '<span>STAGIONE 2024</span></div>', unsafe_allow_html=True)
        st.caption('DASHBOARD')
        for pagina in ('Piloti','Scuderie'):
            st.button(pagina, key=f'f1_nav_{pagina}', width='stretch',
                      type='primary' if stato['f1_pagina']==pagina else 'secondary',
                      on_click=imposta, args=('f1_pagina',pagina))
        st.divider()
        st.subheader('Filtri globali')
        st.caption('TIPO DI SESSIONE')
        for scelta, chiave in zip(SESSIONI, ('f1_both','f1_gp','f1_sprint')):
            with st.container(key=chiave):
                st.button(scelta, key=f'{chiave}_button', width='stretch',
                          type='primary' if stato['f1_sessione']==scelta else 'secondary',
                          on_click=imposta, args=('f1_sessione',scelta))
        # Chiavi permanenti separate da quelle dei widget, come nelle dashboard.
        stato['_widget_f1_dal'] = stato['f1_dal']
        st.selectbox('Dal round', rounds, format_func=lambda r: f'{r} · {nomi[r]}',
                     key='_widget_f1_dal', on_change=aggiorna_inizio)
        finali = [r for r in rounds if r >= stato['f1_dal']]
        dashboard_piloti.scelta_persistente('f1_al', finali, 'Al round',
                                            format_func=lambda r: f'{r} · {nomi[r]}')
        intervallo = (stato['f1_dal'], stato['f1_al'])
        numero = sum(intervallo[0] <= r <= intervallo[1] for r in rounds)
        st.caption(f'Round compresi nell’intervallo: {numero}')
        st.button('Ripristina filtri', key='f1_reset', width='stretch',
                  on_click=ripristina_filtri, args=(minimo,massimo))
        st.caption('Fonte: F1DB · CSV locali · stagione 2024')
    scelta = stato['f1_sessione']
    return stato['f1_pagina'], intervallo, scelta, SESSIONI[scelta]


def main():
    try:
        d = dati()
    except (OSError, ValueError, KeyError) as e:
        st.error(f'Impossibile caricare i dati: {e}')
        return
    if d.empty:
        st.info('Nessun risultato della stagione 2024 disponibile.')
        return
    pagina, intervallo, scelta, sessioni = barra_laterale(d)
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
