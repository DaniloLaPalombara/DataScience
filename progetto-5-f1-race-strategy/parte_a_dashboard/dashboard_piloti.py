"""Dashboard piloti e componenti grafici condivisi con la dashboard scuderie."""
import base64
from html import escape
import pandas as pd
import plotly.express as px
import streamlit as st
from gestione_dati import ASSETS, COLORI, classifica, indicatori, colori, cumulata, distribuzione


# Etichette italiane dei paesi effettivamente presenti nelle anagrafiche.
PAESI = {'argentina':'Argentina', 'australia':'Australia', 'austria':'Austria',
         'canada':'Canada', 'china':'Cina', 'denmark':'Danimarca', 'finland':'Finlandia',
         'france':'Francia', 'germany':'Germania', 'italy':'Italia', 'japan':'Giappone',
         'mexico':'Messico', 'monaco':'Monaco', 'netherlands':'Paesi Bassi',
         'new-zealand':'Nuova Zelanda', 'spain':'Spagna', 'switzerland':'Svizzera',
         'thailand':'Thailandia', 'united-kingdom':'Regno Unito',
         'united-states-of-america':'Stati Uniti'}


def asset(tipo, ident):
    """Restituisce un PNG locale incorporato nel markup, oppure None.
    Nessun URL remoto; un file mancante o illeggibile non blocca il profilo.
    """
    try:
        dati = (ASSETS / tipo / f'{ident}.png').read_bytes()
        if dati.startswith(b'\x89PNG\r\n\x1a\n'):
            return 'data:image/png;base64,' + base64.b64encode(dati).decode('ascii')
    except OSError:
        pass
    return None


def immagine(tipo, ident, nome, piccola=False):
    """Riquadro con dimensioni coerenti e immagine non deformata (contain)."""
    classe = {'drivers':'f1-small' if piccola else 'f1-driver',
              'constructors':'f1-logo', 'cars':'f1-car'}[tipo]
    src = asset(tipo, ident)
    nome = escape(str(nome))
    interno = (f'<img src="{src}" alt="{nome}">' if src else
               f'<div class="f1-placeholder">{nome}<br>Asset non disponibile</div>')
    return f'<div class="f1-img {classe}">{interno}</div>'


def paese(ident):
    """Mostra sempre il paese, anche senza il PNG della bandiera."""
    nome = escape(PAESI.get(ident, str(ident).replace('-', ' ').title()))
    src = asset('flags', ident)
    flag = f'<img src="{src}" alt="Bandiera: {nome}">' if src else ''
    return f'<div class="f1-country">{flag}<span>{nome}</span></div>'


def squadra(ident, nome):
    """Logo e monoposto della stessa scuderia, in una scheda compatta."""
    return (f'<div class="f1-team">{immagine("constructors", ident, nome)}'
            f'<div><strong>{escape(nome)}</strong>{immagine("cars", ident, "Monoposto 2024")}</div></div>')


def formato(v):
    if v is None or pd.isna(v): return 'N/D'
    return f'{float(v):.2f}'.rstrip('0').rstrip('.').replace('.', ',')


def schede(k, accento='#E10600'):
    # Il contenitore consente al CSS di adattarsi alla larghezza reale.
    # Distinguiamo i sei KPI del profilo dalle quattro schede generali.
    classe = "f1-grid--six" if len(k) == 6 else "f1-grid--summary"
    celle = ''.join(f'<div class="f1-kpi"><div class="f1-label">{escape(nome)}</div>'
                    f'<div class="f1-value">{formato(valore)}</div></div>'
                    for nome, valore in k.items())
    st.markdown(f'<div class="f1-kpi-wrap"><div class="f1-grid {classe}" '
                f'style="--accent:{accento}">{celle}</div></div>', unsafe_allow_html=True)


def grafico(fig, altezza=None):
    fig.update_layout(template='plotly_dark', paper_bgcolor='#101218',
                      plot_bgcolor='#171A22', margin=dict(l=12,r=24,t=48,b=35),
                      legend_title_text='', font=dict(color='#F1F3F5',size=13),
                      legend=dict(orientation='h',y=-.22),
                      height=altezza or fig.layout.height or 340)
    st.plotly_chart(fig, width='stretch', config={'displaylogo':False, 'responsive':True})


def tabella(t):
    # Mostriamo N/D per metriche non disponibili, senza modificare il dataframe.
    st.dataframe(t, hide_index=True, width='stretch',
                 column_config={c:st.column_config.NumberColumn(c,format='%.2f')
                                for c in ['Posizione media GP','Percentuale'] if c in t and pd.api.types.is_numeric_dtype(t[c])})
    st.caption('Le celle numeriche vuote indicano N/D.')


def panoramica(d, entita, gp):
    t = classifica(d, entita, gp)
    st.subheader('Classifica per punti')
    st.caption('Classifica competitiva: 1, 2, 2, 4. Non applica gli spareggi ufficiali FIA.')
    colonne = ['Posizione',entita,'Punti totali','Vittorie GP','Podi GP','Pole position GP','Ritiri GP']
    if entita=='pilota': colonne.insert(-1,'Posizione media GP')
    vista = t[colonne].rename(columns={entita:entita.capitalize()}).copy()
    for c in vista.columns[3:]:
        vista[c] = vista[c].map(formato)
    tabella(vista)
    fig = px.bar(t,x='Punti totali',y=entita,color=entita,orientation='h',
                 color_discrete_map=colori(d,entita),text='Punti totali',title=f'Punti per {entita}', labels={entita:entita.capitalize()})
    fig.update_traces(textposition='outside',cliponaxis=False)
    fig.update_xaxes(range=[0,max(1,t['Punti totali'].max()*1.12)])
    fig.update_yaxes(categoryorder='array',categoryarray=t[entita].tolist(),autorange='reversed',title=None)
    fig.update_layout(showlegend=False,height=max(220, 24*len(t)+85))
    grafico(fig)
    return t


def selezioni(t, entita):
    ident = 'driverId' if entita=='pilota' else 'constructorId'
    nomi = dict(zip(t[ident],t[entita]))
    opzioni = list(nomi)
    # I widget possono conservare selezioni non più valide dopo un filtro.
    pk, ck = f'{entita}_profilo', f'{entita}_confronto'
    if pk in st.session_state and st.session_state[pk] not in opzioni:
        del st.session_state[pk]
    if ck in st.session_state:
        validi = [x for x in st.session_state[ck] if x in opzioni]
        if validi != st.session_state[ck]: st.session_state[ck] = validi
    sinistra, destra = st.columns(2)
    profilo = sinistra.selectbox('Profilo individuale',opzioni,format_func=nomi.get,key=pk)
    etichetta = ('Piloti aggiuntivi da confrontare' if entita == 'pilota'
                 else 'Scuderie aggiuntive da confrontare')
    aggiuntivi = destra.multiselect(
        etichetta, opzioni,
        default=None if ck in st.session_state else [x for x in opzioni[:3] if x != profilo],
        format_func=nomi.get, key=ck,
        help='Il soggetto del profilo è incluso automaticamente, anche se non selezioni altri soggetti.')
    # Ricalcola a ogni interazione: profilo sempre incluso, senza duplicati.
    # Conserva le scelte aggiuntive anche quando cambia il profilo individuale.
    confronto = list(dict.fromkeys([profilo, *aggiuntivi]))
    return profilo, confronto


def confronti(d, selezionati, entita, gp):
    ident = 'driverId' if entita=='pilota' else 'constructorId'
    selezione = d[d[ident].isin(selezionati)]
    st.subheader('Confronto interattivo')
    if selezione.empty:
        st.info('Seleziona almeno un soggetto per il confronto.'); return
    t = classifica(selezione,entita,gp).drop(columns='Posizione')
    metriche = ['Punti totali','Vittorie GP','Podi GP','Pole position GP','Ritiri GP']
    if entita=='pilota': metriche.append('Posizione media GP')
    disponibili = metriche if gp else metriche[:1]
    chiave = f'{entita}_metrica'
    if chiave in st.session_state and st.session_state[chiave] not in disponibili:
        del st.session_state[chiave]
    metrica = st.selectbox('Indicatore da confrontare', disponibili, key=chiave)
    palette = colori(d,entita)
    fig = px.bar(t,x=entita,y=metrica,color=entita,color_discrete_map=palette,title=f'Confronto — {metrica}', labels={entita:entita.capitalize()})
    fig.update_layout(showlegend=False); grafico(fig)
    serie = cumulata(selezione,entita,calendario=d)
    ordine = serie.Sessione.drop_duplicates().tolist()
    fig = px.line(serie,x='Sessione',y='Cumulata',color=entita,markers=True,
                  color_discrete_map=palette,category_orders={'Sessione':ordine},
                  hover_data=['grandPrixName','points'],title='Andamento cumulativo dei punti',
                  labels={'Cumulata':'Punti cumulativi','grandPrixName':'Gran Premio','points':'Punti sessione',entita:entita.capitalize()})
    fig.update_xaxes(tickangle=-45, tickmode='array', tickvals=ordine[::max(1,len(ordine)//12)])
    # Tratteggi diversi distinguono anche compagni con lo stesso colore.
    for i, traccia in enumerate(fig.data):
        traccia.line.dash = ['solid','dash','dot','dashdot'][i % 4]
    grafico(fig, 380)
    st.caption('La cumulata parte da zero nel periodo selezionato. Nei weekend Sprint: Sprint prima del GP.')
    sessioni = distribuzione(selezione,entita)
    grafico(px.bar(sessioni,x=entita,y='points',color='sessionType',barmode='group',
                   color_discrete_map={'GP':'#A78BFA','SPRINT':'#FBBF24'},
                   labels={'points':'Punti','sessionType':'Sessione',entita:entita.capitalize()},title='Distribuzione punti GP e Sprint'))
    if entita=='pilota':
        arrivi = selezione[selezione.sessionType.eq('GP')].dropna(subset=['gridPositionNumber','positionNumber'])
        if arrivi.empty:
            st.info('Confronto partenza/arrivo non disponibile per i filtri selezionati.')
        else:
            fig = px.scatter(arrivi,x='gridPositionNumber',y='positionNumber',color='pilota',
                             color_discrete_map=palette,hover_data=['grandPrixName','scuderia'],
                             labels={'gridPositionNumber':'Partenza','positionNumber':'Arrivo','grandPrixName':'Gran Premio','scuderia':'Scuderia','pilota':'Pilota'},title='Partenza e arrivo nei GP')
            massimo = max(arrivi.gridPositionNumber.max(),arrivi.positionNumber.max())
            fig.add_shape(type='line',x0=1,y0=1,x1=massimo,y1=massimo,line=dict(color='#999999',dash='dash'))
            fig.update_yaxes(autorange='reversed',dtick=2); grafico(fig)
            st.caption('Solo risultati con entrambe le posizioni numeriche; la diagonale indica posizione invariata.')


def dettaglio(d):
    with st.expander('Risultati dettagliati e stati di gara'):
        colonne = ['round','grandPrixName','sessionType','pilota','scuderia','gridPositionNumber',
                   'positionNumber','positionText','points','polePosition','laps','giri_gara','pitStops','reasonRetired']
        tabella(d[colonne].rename(columns={'round':'Round','grandPrixName':'Gran Premio','sessionType':'Sessione','pilota':'Pilota','scuderia':'Scuderia','gridPositionNumber':'Partenza','positionNumber':'Arrivo','positionText':'Stato','points':'Punti','polePosition':'Pole position','laps':'Giri pilota','giri_gara':'Giri gara','pitStops':'Pit stop','reasonRetired':'Motivo ritiro'}))
        st.caption('Giri gara = giri effettivi del GP; non indica la distanza della Sprint. DNF, DNS e DSQ restano distinti.')


def mostra(d,gp):
    st.header('Piloti · Prestazioni 2024')
    # La classifica è sempre costruita sull'intero insieme filtrato.
    t = classifica(d, 'pilota', gp)
    if t.empty:
        st.info('Nessun pilota disponibile.')
        return
    profilo, confronto = selezioni(t, 'pilota')
    p = d[d.driverId.eq(profilo)]
    r = p.iloc[0]
    accento = colori(d, 'pilota')[r.pilota]
    teams = p[['constructorId','scuderia']].drop_duplicates()
    cards = ''.join(squadra(team.constructorId, team.scuderia) for team in teams.itertuples())
    tab_p, tab_c, tab_f = st.tabs(['Profilo individuale','Classifica generale','Confronti multipli'])
    with tab_p:
        st.markdown(f'<div class="f1-profile" style="--accent:{accento}">'
                    f'{immagine("drivers",profilo,r.pilota)}<div><div class="f1-label">PROFILO PILOTA</div>'
                    f'<h2>{escape(r.pilota)}</h2>{paese(r.nationalityCountryId)}'
                    f'<div class="f1-label">Scuderie rappresentate nel periodo · Monoposto 2024</div>'
                    f'<div class="f1-teams">{cards}</div></div></div>', unsafe_allow_html=True)
        schede(indicatori(p,gp), accento)
        dettaglio(p)
    with tab_c:
        panoramica(d,'pilota',gp)
    with tab_f:
        confronti(d,confronto,'pilota',gp)
