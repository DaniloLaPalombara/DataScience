"""Punto di ingresso Streamlit. Avviare dalla directory principale del progetto."""
import streamlit as st
from gestione_dati import carica_dati, filtra
import dashboard_piloti
import dashboard_scuderie

st.set_page_config(page_title='F1 Performance Analytics 2024',page_icon='🏁',layout='wide')
st.markdown('''<style>
.block-container {max-width: 1500px; padding-top: 2rem;}
[data-testid="stMetric"] {background: #1C2029; border-top: 3px solid #E10600; border-radius: 8px; padding: 12px;}
.f1-header {border-left: 6px solid #E10600; padding: 8px 18px; margin-bottom: 20px;}
.f1-header p {color: #B5BDC9; margin: 0;}
</style><div class="f1-header"><h1>F1 Performance Analytics</h1><p>STAGIONE 2024 · DATA SCIENCE · ANALISI DELLE PRESTAZIONI</p></div>''',unsafe_allow_html=True)

@st.cache_data
def dati():
    return carica_dati()


def main():
    try:
        d = dati()
    except (OSError,ValueError,KeyError) as e:
        st.error(f'Impossibile caricare i dati: {e}'); return
    if d.empty:
        st.info('Nessun risultato della stagione 2024 disponibile.'); return
    with st.sidebar:
        st.header('🏁 Race control')
        pagina = st.radio('Dashboard',['Piloti','Scuderie'])
        st.divider()
        minimo,massimo = int(d['round'].min()),int(d['round'].max())
        intervallo = st.slider('Intervallo di round',minimo,massimo,(minimo,massimo)) if minimo!=massimo else (minimo,massimo)
        scelta = st.radio('Sessioni',['Entrambe le sessioni','Solo GP','Solo Sprint'])
        sessioni = {'Entrambe le sessioni':['GP','SPRINT'],'Solo GP':['GP'],'Solo Sprint':['SPRINT']}[scelta]
        st.caption('Fonte: quattro CSV locali · stagione 2024')
    filtrati = filtra(d,intervallo,sessioni)
    st.caption(f'Round {intervallo[0]}–{intervallo[1]} | {scelta} | {len(filtrati)} risultati')
    if filtrati.empty:
        st.info('Nessun risultato per questi filtri. Seleziona un altro intervallo o tipo di sessione.'); return
    gp = 'GP' in sessioni
    if not gp: st.info('Sessioni Sprint: gli indicatori specifici dei GP sono N/D.')
    if pagina=='Piloti': dashboard_piloti.mostra(filtrati,gp)
    else: dashboard_scuderie.mostra(filtrati,gp)

if __name__=='__main__':
    main()
