"""Profilo e confronto delle scuderie, con contributi per singolo risultato."""
import streamlit as st
import plotly.express as px
from gestione_dati import indicatori, contributi, COLORI
from dashboard_piloti import immagine, schede, panoramica, selezioni, confronti, grafico, tabella, dettaglio, formato


def mostra(d,gp):
    st.header('Scuderie | Performance 2024')
    t = panoramica(d,'scuderia',gp)
    profilo, confronto = selezioni(t,'scuderia')
    s = d[d.constructorId.eq(profilo)]
    nome = s.scuderia.iloc[0]
    st.subheader(nome)
    a,b = st.columns([1,3])
    with a: immagine('constructors',profilo,nome)
    with b: immagine('cars',profilo,'Monoposto 2024')
    st.markdown('**Piloti presenti nei risultati filtrati**')
    piloti = s[['driverId','pilota']].drop_duplicates()
    for inizio in range(0,len(piloti),4):
        blocco = piloti.iloc[inizio:inizio+4]
        for col, (_,p) in zip(st.columns(len(blocco)),blocco.iterrows()):
            with col: immagine('drivers',p.driverId,p.pilota)
    k = indicatori(s,gp)
    k.pop('Posizione media GP')
    rank = t.loc[t.constructorId.eq(profilo),'Posizione'].iloc[0]
    punti = k.pop('Punti totali')
    schede({'Punti totali':punti,'Posizione per punti':rank,**k})
    st.subheader('Contributi individuali')
    c = contributi(s)
    vista = c[['pilota','points','Percentuale']].rename(columns={'pilota':'Pilota','points':'Punti'})
    vista['Percentuale'] = vista.Percentuale.map(lambda v: formato(v)+'%' if formato(v)!='N/D' else 'N/D')
    tabella(vista)
    fig = px.bar(c,x='points',y='pilota',orientation='h',text='points',hover_data=['Percentuale'],
                 labels={'points':'Punti','pilota':'Pilota'},title='Punti apportati alla scuderia',
                 color_discrete_sequence=[COLORI.get(profilo,'#B6BABD')])
    fig.update_yaxes(categoryorder='total ascending'); grafico(fig)
    st.caption('Percentuale = punti del pilota per questa scuderia / punti della scuderia. Se il totale è zero: N/D.')
    dettaglio(s)
    confronti(d,confronto,'scuderia',gp)
