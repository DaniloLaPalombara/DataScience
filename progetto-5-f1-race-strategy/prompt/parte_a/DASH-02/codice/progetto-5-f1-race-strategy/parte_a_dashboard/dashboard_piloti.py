"""Dashboard piloti e componenti grafici condivisi con la dashboard scuderie."""
import pandas as pd
import plotly.express as px
import streamlit as st
from gestione_dati import ASSETS, classifica, indicatori, colori, cumulata, distribuzione


def immagine(tipo, ident, nome):
    """Asset locale; in sua assenza una scheda testuale, senza richieste web."""
    percorso = ASSETS / tipo / f'{ident}.png'
    if percorso.is_file():
        try:
            st.image(str(percorso), caption=nome, width='stretch')
            return
        except Exception:
            pass
    simbolo = {'drivers':'👤','constructors':'🏁','cars':'🏎️'}[tipo]
    with st.container(border=True):
        st.markdown(f'### {simbolo}')
        st.write(nome)
        st.caption('Immagine non disponibile')


def formato(v):
    if v is None or pd.isna(v): return 'N/D'
    return f'{float(v):.2f}'.rstrip('0').rstrip('.').replace('.', ',')


def schede(k):
    for col, (nome, valore) in zip(st.columns(len(k)), k.items()):
        col.metric(nome, formato(valore), border=True)


def grafico(fig):
    fig.update_layout(template='plotly_dark', paper_bgcolor='#101218',
                      plot_bgcolor='#171A22', margin=dict(l=12,r=20,t=55,b=20),
                      legend_title_text='', font=dict(color='#F1F3F5'))
    st.plotly_chart(fig, width='stretch', config={'displaylogo':False})


def tabella(t):
    # Mostriamo N/D per metriche non disponibili, senza modificare il dataframe.
    st.dataframe(t, hide_index=True, width='stretch',
                 column_config={c:st.column_config.NumberColumn(c,format='%.2f')
                                for c in ['Posizione media GP','Percentuale'] if c in t and pd.api.types.is_numeric_dtype(t[c])})
    st.caption('Le celle numeriche vuote indicano N/D.')


def panoramica(d, entita, gp):
    t = classifica(d, entita, gp)
    id_col = 'driverId' if entita=='pilota' else 'constructorId'
    st.subheader('Classifica per punti')
    st.caption('Classifica competitiva: 1, 2, 2, 4. Non applica gli spareggi ufficiali FIA.')
    colonne = ['Posizione',entita,'Punti totali','Vittorie GP','Podi GP','Pole position GP','Ritiri GP']
    if entita=='pilota': colonne.insert(-1,'Posizione media GP')
    vista = t[colonne].rename(columns={entita:entita.capitalize()}).copy()
    for c in vista.columns[3:]:
        vista[c] = vista[c].map(formato)
    tabella(vista)
    fig = px.bar(t,x='Punti totali',y=entita,color=entita,orientation='h',
                 color_discrete_map=colori(d,entita),text='Punti totali',title=f'Punti per {entita}')
    fig.update_yaxes(categoryorder='array',categoryarray=t[entita].tolist(),autorange='reversed',title=None)
    fig.update_layout(showlegend=False,height=max(390,28*len(t)+100))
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
    profilo = st.selectbox(f'Profilo {entita}',opzioni,format_func=nomi.get,key=f'{entita}_profilo')
    confronto = st.multiselect(f'Confronta {entita} (selezione multipla)',opzioni,
                               default=None if ck in st.session_state else opzioni[:min(3,len(opzioni))],format_func=nomi.get,key=f'{entita}_confronto')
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
    metrica = st.selectbox('Indicatore da confrontare',metriche if gp else metriche[:1],key=f'{entita}_metrica')
    palette = colori(d,entita)
    fig = px.bar(t,x=entita,y=metrica,color=entita,color_discrete_map=palette,title=f'Confronto — {metrica}')
    fig.update_layout(showlegend=False); grafico(fig)
    serie = cumulata(selezione,entita,calendario=d)
    ordine = serie.Sessione.drop_duplicates().tolist()
    fig = px.line(serie,x='Sessione',y='Cumulata',color=entita,markers=True,
                  color_discrete_map=palette,category_orders={'Sessione':ordine},
                  hover_data=['grandPrixName','points'],title='Andamento cumulativo dei punti')
    fig.update_xaxes(tickangle=-60); grafico(fig)
    st.caption('La cumulata parte da zero nel periodo selezionato. Nei weekend Sprint: Sprint prima del GP.')
    sessioni = distribuzione(selezione,entita)
    grafico(px.bar(sessioni,x=entita,y='points',color='sessionType',barmode='group',
                   color_discrete_map={'GP':'#E10600','SPRINT':'#A3B4D3'},
                   labels={'points':'Punti','sessionType':'Sessione'},title='Distribuzione punti GP e Sprint'))
    if entita=='pilota':
        arrivi = selezione[selezione.sessionType.eq('GP')].dropna(subset=['gridPositionNumber','positionNumber'])
        if arrivi.empty:
            st.info('Confronto partenza/arrivo non disponibile per i filtri selezionati.')
        else:
            fig = px.scatter(arrivi,x='gridPositionNumber',y='positionNumber',color='pilota',
                             color_discrete_map=palette,hover_data=['grandPrixName','scuderia'],
                             labels={'gridPositionNumber':'Partenza','positionNumber':'Arrivo'},title='Partenza e arrivo nei GP')
            massimo = max(arrivi.gridPositionNumber.max(),arrivi.positionNumber.max())
            fig.add_shape(type='line',x0=1,y0=1,x1=massimo,y1=massimo,line=dict(color='#999999',dash='dash'))
            fig.update_yaxes(autorange='reversed',dtick=2); grafico(fig)
            st.caption('Solo risultati con entrambe le posizioni numeriche; la diagonale indica posizione invariata.')


def dettaglio(d):
    with st.expander('Risultati dettagliati e stati di gara'):
        colonne = ['round','grandPrixName','sessionType','pilota','scuderia','gridPositionNumber',
                   'positionNumber','positionText','points','polePosition','laps','giri_gara','pitStops','reasonRetired']
        tabella(d[colonne])
        st.caption('Giri gara = giri effettivi del GP; non indica la distanza della Sprint. DNF, DNS e DSQ restano distinti.')


def mostra(d,gp):
    st.header('Piloti | Performance 2024')
    t = panoramica(d,'pilota',gp)
    profilo, confronto = selezioni(t,'pilota')
    p = d[d.driverId.eq(profilo)]
    r = p.iloc[0]
    st.subheader(r.pilota)
    foto, info = st.columns([1,3])
    with foto: immagine('drivers',profilo,r.pilota)
    with info:
        st.write('Nazionalità: '+str(r.nationalityCountryId).replace('-',' ').title())
        teams = p[['constructorId','scuderia']].drop_duplicates()
        st.write('Scuderie nel periodo: '+', '.join(teams.scuderia))
        for col, (_,team) in zip(st.columns(len(teams)),teams.iterrows()):
            with col:
                a,b = st.columns([1,2])
                with a: immagine('constructors',team.constructorId,team.scuderia)
                with b: immagine('cars',team.constructorId,'Monoposto 2024')
    schede(indicatori(p,gp))
    dettaglio(p)
    confronti(d,confronto,'pilota',gp)
