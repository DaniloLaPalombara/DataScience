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
    return (f'<div class="f1-team"><div class="f1-team-brand"><strong>{escape(nome)}</strong>'
            f'{immagine("constructors", ident, nome)}</div>'
            f'{immagine("cars", ident, "Monoposto 2024")}</div>')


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
    # Separatore decimale italiano nei formati numerici Plotly.
    fig.update_layout(separators=',.', template='plotly_dark', paper_bgcolor='#101218',
                      plot_bgcolor='#171A22', margin=dict(l=12,r=24,t=48,b=35),
                      legend_title_text='', font=dict(color='#F1F3F5',size=13),
                      legend=dict(orientation='h',y=-.22),
                      height=altezza or fig.layout.height or 340)
    st.plotly_chart(fig, width='stretch', config={'displaylogo':False, 'responsive':True})


# Traduzione dei motivi presenti nel dataset; i nuovi motivi restano leggibili.
MOTIVI_RITIRO = {
    'Accident': 'Incidente', 'Accident damage': 'Danni da incidente',
    'Brakes': 'Freni', 'Car damaged in qualifying': 'Vettura danneggiata in qualifica',
    'Car underweight': 'Vettura sottopeso', 'Clutch': 'Frizione',
    'Collision': 'Collisione', 'Collision damage': 'Danni da collisione',
    'Engine': 'Motore', 'Gearbox': 'Cambio', 'Hydraulics': 'Sistema idraulico',
    'Overheating': 'Surriscaldamento', 'Power unit': 'Unità motrice',
    'Puncture': 'Foratura', 'Received outside assistance': 'Assistenza esterna ricevuta',
    'Spun off': 'Testacoda', 'Turbo': 'Turbocompressore',
    'Water leak': "Perdita d'acqua", 'Withdrew': 'Ritiro dalla competizione',
}
INTERI = {'Round', 'Partenza', 'Arrivo', 'Punti', 'Punti totali', 'Giri pilota',
          'Giri gara', 'Pit stop', 'Posizione', 'Vittorie GP', 'Podi GP',
          'Pole position GP', 'Ritiri GP'}
DECIMALI = {'Posizione media GP', 'Percentuale'}


def mancante(v):
    """Riconosce i valori nulli e le stringhe vuote (anche con soli spazi)."""
    return bool(pd.isna(v)) or (isinstance(v, str) and not v.strip())


def prepara_tabella(t):
    """Copia di sola visualizzazione: conserva i numeri quando non ci sono nulli.

    Streamlit non garantisce un segnaposto personalizzato per le celle numeriche
    nulle. Solo le colonne numeriche con nulli diventano testo, in modo da
    mostrare sempre il trattino. Nessun valore analitico viene modificato.
    """
    vista = t.copy(deep=True)
    formati = {}
    for c in vista.columns:
        valori = vista[c]
        nulli = valori.map(mancante)
        # I punti mancanti dei singoli risultati sono l'unica eccezione.
        if c == 'Punti' and 'Sessione' in vista.columns:
            valori = valori.mask(nulli, 0)
            nulli = valori.map(mancante)
        if c in INTERI or c in DECIMALI:
            numeri = pd.to_numeric(valori.mask(nulli), errors='raise')
            if nulli.any():
                def testo(v):
                    if mancante(v):
                        return '—'
                    if c in INTERI:
                        return f'{v:.0f}'
                    return f'{v:.2f}'.replace('.', ',') + ('%' if c == 'Percentuale' else '')
                vista[c] = numeri.map(testo)
            else:
                # Mantiene l'ordinamento numerico nativo di st.dataframe.
                vista[c] = numeri.astype('int64') if c in INTERI else numeri.astype('float64')
                formati[c] = '%d' if c in INTERI else ('%.2f%%' if c == 'Percentuale' else '%.2f')
        else:
            vista[c] = valori.astype(object).map(lambda v: '—' if mancante(v) else v)
    return vista, formati


def tabella(t):
    vista, formati = prepara_tabella(t)
    # Styler applica solo lo stile della colonna testuale, senza alterare i dati.
    presentazione = vista
    if 'Pole position' in vista.columns:
        presentazione = vista.style.map(
            lambda v: 'color: #A78BFA; font-weight: bold' if v == 'POLE' else '',
            subset=['Pole position'])
    st.dataframe(presentazione, hide_index=True, width='stretch',
                 column_config={c: st.column_config.NumberColumn(c, format=f)
                                for c, f in formati.items()})
    st.caption('— = dato non disponibile o non applicabile. Nelle tabelle con valori mancanti, '
               'le colonne numeriche interessate sono visualizzate come testo.')


def panoramica(d, entita, gp):
    t = classifica(d, entita, gp)
    st.subheader('Classifica per punti')
    st.caption('Classifica competitiva: 1, 2, 2, 4. Non applica gli spareggi ufficiali FIA.')
    colonne = ['Posizione',entita,'Punti totali','Vittorie GP','Podi GP','Pole position GP','Ritiri GP']
    if entita=='pilota': colonne.insert(-1,'Posizione media GP')
    vista = t[colonne].rename(columns={entita:entita.capitalize()}).copy()
    tabella(vista)
    fig = px.bar(t,x='Punti totali',y=entita,color=entita,orientation='h',
                 color_discrete_map=colori(d,entita),text='Punti totali',
                 hover_data={'Punti totali':':.0f'},title=f'Punti per {entita}', labels={entita:entita.capitalize()})
    fig.update_traces(textposition='outside',cliponaxis=False,texttemplate='%{x:.0f}')
    fig.update_xaxes(range=[0,max(1,t['Punti totali'].max()*1.12)])
    fig.update_yaxes(categoryorder='array',categoryarray=t[entita].tolist(),autorange='reversed',title=None)
    fig.update_layout(showlegend=False,height=max(220, 24*len(t)+85))
    grafico(fig)
    return t


SEZIONI = ['Profilo individuale', 'Classifica generale', 'Confronti multipli']


def salva_scelta(chiave, widget):
    """Copia lo stato del widget in una chiave indipendente dalla sua presenza.

    Streamlit elimina le chiavi dei widget non renderizzati: la copia permanente
    permette di ritrovare le selezioni quando si torna alla sezione o dashboard.
    """
    valore = st.session_state[widget]
    if valore is not None:
        st.session_state[chiave] = valore


def scelta_persistente(chiave, opzioni, etichetta, *, multipla=False,
                       iniziale=None, segmentata=False, **kwargs):
    """Normalizza le selezioni prima di creare il widget, anche dopo un filtro."""
    stato = st.session_state
    widget = f'_widget_{chiave}'
    if multipla:
        valore = stato.get(chiave, iniziale if iniziale is not None else [])
        valore = [x for x in valore if x in opzioni]
    else:
        valore = stato.get(chiave, iniziale)
        if valore not in opzioni:
            valore = opzioni[0]
    stato[chiave] = valore
    stato[widget] = valore
    funzione = (st.multiselect if multipla else
                st.segmented_control if segmentata else st.selectbox)
    funzione(etichetta, opzioni, key=widget, on_change=salva_scelta,
             args=(chiave, widget), **kwargs)
    return stato[chiave]


def sezione_attiva(entita):
    return scelta_persistente(f'{entita}_sezione', SEZIONI, 'Sezione',
                              segmentata=True, label_visibility='collapsed')


def normalizza_selezioni(t, entita):
    """Aggiorna anche le selezioni nascoste, senza renderizzare controlli."""
    ident = 'driverId' if entita == 'pilota' else 'constructorId'
    nomi = dict(zip(t[ident], t[entita]))
    opzioni = list(nomi)
    stato = st.session_state
    pk, ck = f'{entita}_profilo', f'{entita}_confronto'
    if not opzioni:
        return nomi
    if stato.get(pk) not in opzioni:
        stato[pk] = opzioni[0]
    stato[ck] = [x for x in stato.get(ck, [x for x in opzioni[:3] if x != stato[pk]])
                 if x in opzioni]
    return nomi


def selezioni(t, entita, confronto_attivo=False):
    nomi = normalizza_selezioni(t, entita)
    opzioni = list(nomi)
    pk, ck = f'{entita}_profilo', f'{entita}_confronto'
    profilo = scelta_persistente(pk, opzioni,
                                 'Soggetto di riferimento' if confronto_attivo else 'Profilo individuale',
                                 format_func=nomi.get)
    if not confronto_attivo:
        return profilo, [profilo]
    etichetta = ('Piloti aggiuntivi da confrontare' if entita == 'pilota'
                 else 'Scuderie aggiuntive da confrontare')
    aggiuntivi = scelta_persistente(ck, opzioni, etichetta, multipla=True,
                                   format_func=nomi.get,
                                   help='Il soggetto di riferimento è incluso automaticamente.')
    return profilo, list(dict.fromkeys([profilo, *aggiuntivi]))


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
    metrica = scelta_persistente(chiave, disponibili, 'Indicatore da confrontare')
    palette = colori(d,entita)
    fig = px.bar(t,x=entita,y=metrica,color=entita,color_discrete_map=palette,
                 hover_data={metrica: ':.2f' if metrica == 'Posizione media GP' else ':.0f'},
                 title=f'Confronto — {metrica}', labels={entita:entita.capitalize()})
    # Etichette statiche: interi per i conteggi, due decimali per la media.
    formato_barre = '%{y:.2f}' if metrica == 'Posizione media GP' else '%{y:.0f}'
    fig.update_traces(texttemplate=formato_barre, textposition='outside',
                      textfont=dict(color='#F1F3F5', size=13), cliponaxis=False)
    fig.update_layout(showlegend=False, uniformtext=dict(minsize=10, mode='show'))
    grafico(fig)
    serie = cumulata(selezione,entita,calendario=d)
    ordine = serie.Sessione.drop_duplicates().tolist()
    fig = px.line(serie,x='Sessione',y='Cumulata',color=entita,markers=True,
                  color_discrete_map=palette,category_orders={'Sessione':ordine},
                  hover_data={'grandPrixName':True,'points':':.0f','Cumulata':':.0f'},title='Andamento cumulativo dei punti',
                  labels={'Cumulata':'Punti cumulativi','grandPrixName':'Gran Premio','points':'Punti sessione',entita:entita.capitalize()})
    fig.update_xaxes(tickangle=-45, tickmode='array', tickvals=ordine[::max(1,len(ordine)//12)])
    # Tratteggi diversi distinguono anche compagni con lo stesso colore.
    for i, traccia in enumerate(fig.data):
        traccia.line.dash = ['solid','dash','dot','dashdot'][i % 4]
    grafico(fig, 380)
    st.caption('La cumulata parte da zero nel periodo selezionato. Nei weekend Sprint: Sprint prima del GP.')
    sessioni = distribuzione(selezione,entita)
    fig = px.bar(sessioni,x=entita,y='points',color='sessionType',barmode='group',
                   color_discrete_map={'GP':'#A78BFA','SPRINT':'#FBBF24'},
                   hover_data={'points':':.0f'},
                   labels={'points':'Punti','sessionType':'Sessione',entita:entita.capitalize()},title='Distribuzione punti GP e Sprint')
    # Valori visibili anche senza interazione con il tooltip.
    fig.update_traces(texttemplate='%{y:.0f}', textposition='outside',
                      textfont=dict(color='#F1F3F5', size=12), cliponaxis=False)
    fig.update_layout(uniformtext=dict(minsize=10, mode='show'))
    grafico(fig)
    if entita=='pilota':
        arrivi = selezione[selezione.sessionType.eq('GP')].dropna(subset=['gridPositionNumber','positionNumber'])
        if arrivi.empty:
            st.info('Confronto partenza/arrivo non disponibile per i filtri selezionati.')
        else:
            fig = px.scatter(arrivi,x='gridPositionNumber',y='positionNumber',color='pilota',
                             color_discrete_map=palette,hover_data={'grandPrixName':True,'scuderia':True,
                                         'gridPositionNumber':':.0f','positionNumber':':.0f'},
                             labels={'gridPositionNumber':'Partenza','positionNumber':'Arrivo','grandPrixName':'Gran Premio','scuderia':'Scuderia','pilota':'Pilota'},title='Partenza e arrivo nei GP')
            # Cambia solo il simbolo dei punti, preservando colori e ordine delle tracce.
            simboli = ['circle', 'square', 'diamond', 'triangle-up', 'triangle-down',
                       'cross', 'x', 'pentagon', 'hexagon', 'star', 'triangle-left',
                       'triangle-right', 'hourglass', 'bowtie', 'diamond-cross',
                       'diamond-x', 'circle-open', 'square-open', 'diamond-open',
                       'triangle-up-open', 'triangle-down-open', 'star-open',
                       'pentagon-open', 'hexagon-open']
            for i, traccia in enumerate(fig.data):
                traccia.update(marker=dict(symbol=simboli[i % len(simboli)], size=10))
            massimo = max(arrivi.gridPositionNumber.max(),arrivi.positionNumber.max())
            fig.add_shape(type='line',x0=1,y0=1,x1=massimo,y1=massimo,line=dict(color='#999999',dash='dash'))
            fig.update_yaxes(autorange='reversed',dtick=2); grafico(fig)
            st.caption('Solo risultati con entrambe le posizioni numeriche; la diagonale indica posizione invariata.')


def vista_dettaglio(d):
    """Localizzazione e pole position sulla sola copia destinata alla tabella."""
    colonne = ['round','grandPrixName','sessionType','pilota','scuderia','gridPositionNumber',
               'positionNumber','positionText','points','polePosition','laps','giri_gara','pitStops','reasonRetired']
    vista = d[colonne].copy()
    pole = vista.sessionType.eq('GP') & vista.polePosition.eq(True).fillna(False)
    vista['polePosition'] = pole.map({True: 'POLE', False: '—'})
    vista['reasonRetired'] = vista.reasonRetired.map(
        lambda v: MOTIVI_RITIRO.get(v, v) if not mancante(v) else '—')
    return vista.rename(columns={'round':'Round','grandPrixName':'Gran Premio','sessionType':'Sessione',
                                 'pilota':'Pilota','scuderia':'Scuderia','gridPositionNumber':'Partenza',
                                 'positionNumber':'Arrivo','positionText':'Stato','points':'Punti',
                                 'polePosition':'Pole position','laps':'Giri pilota','giri_gara':'Giri gara',
                                 'pitStops':'Pit stop','reasonRetired':'Motivo ritiro'})


def dettaglio(d):
    with st.expander('Risultati dettagliati e stati di gara'):
        tabella(vista_dettaglio(d))
        st.caption('Punti mancanti: 0. POLE = pole position del GP; nelle Sprint non si applica. '
                   'Giri gara = giri effettivi del GP, non distanza della Sprint. '
                   'DNF = ritiro, DNS = mancata partenza, DSQ = squalifica.')


def mostra(d,gp):
    st.header('Piloti · Prestazioni 2024')
    # La classifica è sempre costruita sull'intero insieme filtrato.
    t = classifica(d, 'pilota', gp)
    if t.empty:
        st.info('Nessun pilota disponibile.')
        return
    normalizza_selezioni(t, 'pilota')
    sezione = sezione_attiva('pilota')
    if sezione == 'Classifica generale':
        panoramica(d, 'pilota', gp)
    elif sezione == 'Confronti multipli':
        _, confronto = selezioni(t, 'pilota', confronto_attivo=True)
        confronti(d, confronto, 'pilota', gp)
    else:
        profilo, _ = selezioni(t, 'pilota')
        p = d[d.driverId.eq(profilo)]
        r = p.iloc[0]
        accento = colori(d, 'pilota')[r.pilota]
        teams = p[['constructorId','scuderia']].drop_duplicates()
        cards = ''.join(squadra(team.constructorId, team.scuderia) for team in teams.itertuples())
        st.markdown(f'<div class="f1-profile" style="--accent:{accento}">'
                    f'{immagine("drivers",profilo,r.pilota)}<div><div class="f1-label">PROFILO PILOTA</div>'
                    f'<h2>{escape(r.pilota)}</h2>{paese(r.nationalityCountryId)}'
                    f'<div class="f1-teams">{cards}</div></div></div>', unsafe_allow_html=True)
        schede(indicatori(p,gp), accento)
        dettaglio(p)
