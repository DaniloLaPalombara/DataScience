"""Dashboard scuderie: profilo, piloti e contributi relativi al periodo."""
from html import escape
import pandas as pd
import streamlit as st
import plotly.express as px
from gestione_dati import indicatori, contributi, COLORI, classifica
from dashboard_piloti import (immagine, paese, schede, panoramica, selezioni,
                               confronti, grafico, tabella, dettaglio, formato,
                               sezione_attiva, normalizza_selezioni)


def formato_percentuale(v):
    """Formatta solo il testo visualizzato, senza modificare il valore numerico."""
    return 'N/D' if pd.isna(v) else f'{v:.2f}'.replace('.', ',') + '%'


def scheda_pilota(p, nazionalita):
    """Percentuale già calcolata in gestione_dati; N/D senza barra se totale zero."""
    percentuale = p.Percentuale
    quota = formato_percentuale(percentuale)
    barra = '' if pd.isna(percentuale) else (
        f'<div class="f1-track"><div class="f1-fill" style="width:{max(0,min(100,percentuale))}%"></div></div>')
    return (f'<div class="f1-person">{immagine("drivers",p.driverId,p.pilota,True)}'
            f'<div><strong>{escape(p.pilota)}</strong>{paese(nazionalita)}'
            f'<div class="f1-value">{formato(p.points)} <span class="f1-label">pt</span></div>'
            f'<div class="f1-label">{quota} dei punti del team</div>{barra}</div></div>')


def mostra(d,gp):
    st.header('Scuderie · Prestazioni 2024')
    t = classifica(d,'scuderia',gp)
    if t.empty:
        st.info('Nessuna scuderia disponibile.')
        return
    normalizza_selezioni(t, 'scuderia')
    sezione = sezione_attiva('scuderia')
    if sezione == 'Classifica generale':
        panoramica(d, 'scuderia', gp)
    elif sezione == 'Confronti multipli':
        _, confronto = selezioni(t, 'scuderia', confronto_attivo=True)
        confronti(d, confronto, 'scuderia', gp)
    else:
        profilo, _ = selezioni(t, 'scuderia')
        s = d[d.constructorId.eq(profilo)]
        r = s.iloc[0]
        nome = r.scuderia
        accento = COLORI.get(profilo,'#B6BABD')
        st.markdown(f'<div class="f1-profile" style="--accent:{accento}">'
                    f'{immagine("constructors",profilo,nome)}<div><div class="f1-label">PROFILO SCUDERIA</div>'
                    f'<h2>{escape(nome)}</h2>{paese(r.countryId)}'
                    f'<div class="f1-label">Monoposto 2024</div>{immagine("cars",profilo,"Monoposto 2024")}</div></div>', unsafe_allow_html=True)
        # Le formule e la posizione generale sono identiche alla versione 2.
        k = indicatori(s,gp)
        k.pop('Posizione media GP')
        rank = t.loc[t.constructorId.eq(profilo),'Posizione'].iloc[0]
        punti = k.pop('Punti totali')
        schede({'Punti totali':punti,'Posizione per punti':rank,**k}, accento)
        st.subheader('Piloti e contributi individuali')
        c = contributi(s)
        naz = s.drop_duplicates('driverId').set_index('driverId').nationalityCountryId.to_dict()
        cards = ''.join(scheda_pilota(p,naz[p.driverId]) for p in c.itertuples())
        st.markdown(f'<div class="f1-roster" style="--accent:{accento}">{cards}</div>',unsafe_allow_html=True)
        vista = c[['pilota','points','Percentuale']].rename(columns={'pilota':'Pilota','points':'Punti'})
        a,b = st.columns(2)
        with a:
            tabella(vista)
        with b:
            # Copia esclusivamente grafica: percentuali italiane e N/D nei tooltip.
            vista_grafico = c.assign(quota_hover=c['Percentuale'].map(formato_percentuale))
            fig = px.bar(vista_grafico,x='points',y='pilota',orientation='h',text='points',
                         custom_data=['quota_hover'],
                         labels={'points':'Punti','pilota':'Pilota'},title='Punti apportati alla scuderia',
                         color_discrete_sequence=[accento])
            fig.update_yaxes(categoryorder='array',categoryarray=c.pilota.tolist(),autorange='reversed',title=None)
            fig.update_traces(textposition='outside',cliponaxis=False,texttemplate='%{x:.0f}',
                              hovertemplate='<b>%{y}</b><br>Punti: %{x:.0f}<br>'
                                            'Percentuale: %{customdata[0]}<extra></extra>')
            fig.update_xaxes(range=[0,max(1,c.points.max()*1.18)])
            grafico(fig,max(190,35*len(c)+95))
        st.caption('Percentuale = punti del pilota per questa scuderia / punti della scuderia. Se il totale è zero: N/D.')
        dettaglio(s)
