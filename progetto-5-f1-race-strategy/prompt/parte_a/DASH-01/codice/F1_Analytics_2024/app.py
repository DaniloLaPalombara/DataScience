"""Formula 1 Performance Analytics: dashboard Streamlit stagione 2024.

Avvio dalla cartella del progetto: streamlit run app.py
"""
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from analisi import (
    carica_dati, filtra_round, classifica_piloti,
    classifica_scuderie, andamento_punti, confronta_compagni,
)

st.set_page_config(page_title="F1 | Analytics 2024", page_icon="🏎️", layout="wide")

# Colori ispirati al motorsport. Sono identificativi grafici, non dati statistici.
COLORI = {
    "McLaren": "#FF8700", "Ferrari": "#E8002D", "Red Bull": "#3671C6",
    "Mercedes": "#27F4D2", "Aston Martin": "#229971", "Alpine": "#FF87BC",
    "Haas": "#B6BABD", "RB": "#6692FF", "Williams": "#64C4FF",
    "Kick Sauber": "#52E252",
}
ROSSO = "#E10600"

st.markdown("""
<style>
.stApp {background: linear-gradient(145deg, #0A0D14 0%, #111722 55%, #0B1018 100%); color: #F7F9FC;}
.block-container {padding-top: 1.8rem; max-width: 1440px;}
.f1-eyebrow {color: #FF5555; font-weight: 800; letter-spacing: .18em; font-size: .79rem;}
.f1-title {font-size: clamp(2.1rem, 5vw, 3.9rem); font-weight: 900; line-height: 1.03; margin: .25rem 0 .7rem;}
.f1-title span {color: #F24B46;}
.f1-sub {color: #B5C0D0; max-width: 850px; font-size: 1.05rem;}
div[data-testid="stMetric"] {background: #1A2331; border: 1px solid #2B3747; border-top: 3px solid #E10600; padding: 14px 18px; border-radius: 12px;}
div[data-testid="stMetricLabel"] {color: #AFBDCA;}
div[data-testid="stMetricValue"] {color: #FFF;}
div[data-testid="stTabs"] button {font-weight: 700; font-size: 1.08rem;}
[data-testid="stSidebar"] {background: #151B26;}
.section-intro {color: #AEBCCA; margin: -.35rem 0 1.5rem;}
</style>
""", unsafe_allow_html=True)


def grafico_stile(fig, altezza=410):
    """Aspetto uniforme per i grafici Plotly."""
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#D7E1EC"),
        height=altezza, margin=dict(l=12, r=12, t=55, b=20),
        legend_title_text="", hovermode="closest",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,.09)", zeroline=False)
    return fig


@st.cache_data(show_spinner=False)
def carica():
    """Il caricamento viene eseguito una sola volta finche' i dati non cambiano."""
    return carica_dati()


try:
    dati_completi = carica()
except (OSError, ValueError, KeyError) as errore:
    st.error(f"Impossibile caricare i dati: {errore}")
    st.stop()

st.markdown('<div class="f1-eyebrow">SEASON REVIEW  /  2024</div>', unsafe_allow_html=True)
st.markdown('<div class="f1-title">FORMULA 1 <span>ANALYTICS</span></div>', unsafe_allow_html=True)
st.markdown(
    '<div class="f1-sub">Prestazioni, classifiche e andamento dei risultati di piloti e scuderie. '
    'Esplora la stagione gara dopo gara, inclusi i punti delle Sprint.</div>',
    unsafe_allow_html=True,
)
st.write("")

# Intervallo globale: tutti i valori delle dashboard dipendono da questo filtro.
st.sidebar.markdown("### 🏁 Filtri stagione")
intervallo = st.sidebar.slider("Weekend di gara", min_value=1, max_value=24, value=(1, 24))
dati = filtra_round(dati_completi, intervallo)
solo_gp = dati[dati["sessionType"] == "GP"]
st.sidebar.caption("I punti includono GP e Sprint. Vittorie e podi si riferiscono esclusivamente ai GP.")
st.sidebar.divider()
st.sidebar.caption("Fonte: quattro file CSV forniti con il progetto · Stagione 2024")

piloti = classifica_piloti(dati)
scuderie = classifica_scuderie(dati)

# Riepilogo: il campo punti include GP e Sprint; 'round' individua il weekend.
col1, col2, col3, col4 = st.columns(4)
col1.metric("GRAN PREMI", solo_gp["raceId"].nunique())
col2.metric("PILOTI", dati["driverId"].nunique())
col3.metric("SCUDERIE", dati["constructorId"].nunique())
col4.metric("PUNTI ASSEGNATI", f'{dati["punti_calcolo"].sum():.0f}')
st.write("")

tab_piloti, tab_scuderie = st.tabs(["🏎️  PILOTI", "🏁  SCUDERIE"])

with tab_piloti:
    st.subheader("Analisi delle prestazioni dei piloti")
    st.markdown('<div class="section-intro">Classifica, rendimento in gara e confronto tra piloti.</div>', unsafe_allow_html=True)
    nomi = piloti["pilota"].tolist()
    preselezione = nomi[:5]
    selezionati = st.multiselect(
        "Piloti da confrontare", options=nomi, default=preselezione,
        key="filtri_piloti", help="La classifica completa rimane sempre visibile."
    )
    if not selezionati:
        st.info("Seleziona almeno un pilota per visualizzare i confronti.")

    c1, c2 = st.columns([1.13, 1])
    with c1:
        st.markdown("#### Classifica punti")
        class_p = piloti[["pilota", "scuderie", "punti_calcolo", "vittorie", "podi", "ritiri"]].copy()
        class_p.index = range(1, len(class_p) + 1)
        st.dataframe(class_p.rename(columns={"pilota":"Pilota", "scuderie":"Scuderia/e", "punti_calcolo":"Punti", "vittorie":"Vittorie GP", "podi":"Podi GP", "ritiri":"DNF GP"}), use_container_width=True, height=440)
    with c2:
        st.markdown("#### Punti per pilota")
        tab = piloti.head(12).sort_values("punti_calcolo")
        fig = px.bar(tab, x="punti_calcolo", y="pilota", orientation="h", text="punti_calcolo",
                     labels={"punti_calcolo": "Punti", "pilota": ""}, color_discrete_sequence=[ROSSO])
        fig.update_traces(textposition="outside", cliponaxis=False)
        st.plotly_chart(grafico_stile(fig, 440), use_container_width=True)

    if selezionati:
        st.markdown("#### Evoluzione dei punti nel campionato")
        serie = andamento_punti(dati, "pilota")
        serie = serie[serie["pilota"].isin(selezionati)]
        fig = px.line(serie, x="round", y="cumulata", color="pilota", markers=True,
                      labels={"round":"Round", "cumulata":"Punti cumulati nel periodo", "pilota":"Pilota"},
                      hover_data=["grandPrixName", "punti_calcolo"])
        fig.update_xaxes(dtick=1)
        st.plotly_chart(grafico_stile(fig, 440), use_container_width=True)

        c3, c4 = st.columns(2)
        with c3:
            st.markdown("#### Vittorie e podi nei GP")
            confronto = piloti[piloti["pilota"].isin(selezionati)]
            fig = go.Figure()
            fig.add_bar(name="Vittorie", x=confronto["pilota"], y=confronto["vittorie"], marker_color=ROSSO)
            fig.add_bar(name="Podi totali", x=confronto["pilota"], y=confronto["podi"], marker_color="#7293BA")
            fig.update_layout(barmode="group", xaxis_tickangle=-25)
            st.plotly_chart(grafico_stile(fig), use_container_width=True)
        with c4:
            st.markdown("#### Posizioni finali nei GP")
            pos = solo_gp[solo_gp["pilota"].isin(selezionati) & solo_gp["posizione"].notna()]
            fig = px.box(pos, x="pilota", y="posizione", color="pilota", points="all",
                         labels={"pilota":"Pilota", "posizione":"Posizione finale"})
            fig.update_yaxes(autorange="reversed", dtick=2)
            fig.update_layout(showlegend=False, xaxis_tickangle=-25)
            st.plotly_chart(grafico_stile(fig), use_container_width=True)
            st.caption("Il grafico esclude i risultati senza posizione numerica (es. DNF/DNS/DSQ).")

    st.markdown("#### Dettaglio di un pilota")
    pilota_scelto = st.selectbox("Pilota", options=nomi, key="dettaglio_pilota")
    riga = piloti.loc[piloti["pilota"] == pilota_scelto].iloc[0]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Punti", f'{riga["punti_calcolo"]:g}')
    m2.metric("Vittorie GP", int(riga["vittorie"]))
    m3.metric("Podi GP", int(riga["podi"]))
    m4.metric("Ritiri DNF", int(riga["ritiri"]))
    dettaglio = solo_gp[solo_gp["pilota"] == pilota_scelto][["round", "grandPrixName", "scuderia", "gridPositionText", "positionText", "points"]].copy()
    st.dataframe(dettaglio.rename(columns={"round":"Round", "grandPrixName":"Gran Premio", "scuderia":"Scuderia", "gridPositionText":"Partenza", "positionText":"Arrivo", "points":"Punti GP"}), hide_index=True, use_container_width=True)

with tab_scuderie:
    st.subheader("Analisi delle prestazioni delle scuderie")
    st.markdown('<div class="section-intro">Confronta i team, la composizione dei punti e la loro crescita nel campionato.</div>', unsafe_allow_html=True)
    team_nomi = scuderie["scuderia"].tolist()
    teams_scelti = st.multiselect("Scuderie da confrontare", team_nomi, default=team_nomi[:5], key="filtri_scuderie")
    c1, c2 = st.columns([1, 1.15])
    with c1:
        st.markdown("#### Classifica costruttori")
        tab = scuderie[["scuderia", "punti_calcolo", "vittorie", "podi", "ritiri"]].copy()
        tab.index = range(1, len(tab) + 1)
        st.dataframe(tab.rename(columns={"scuderia":"Scuderia", "punti_calcolo":"Punti", "vittorie":"Vittorie GP", "podi":"Podi GP", "ritiri":"DNF GP"}), use_container_width=True, height=440)
    with c2:
        st.markdown("#### Punti per scuderia")
        fig = px.bar(scuderie.sort_values("punti_calcolo"), x="punti_calcolo", y="scuderia",
                     orientation="h", text="punti_calcolo", color="scuderia",
                     color_discrete_map=COLORI, labels={"punti_calcolo":"Punti", "scuderia":""})
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False)
        st.plotly_chart(grafico_stile(fig, 440), use_container_width=True)

    if teams_scelti:
        st.markdown("#### Andamento dei punti delle scuderie")
        serie = andamento_punti(dati, "scuderia")
        serie = serie[serie["scuderia"].isin(teams_scelti)]
        fig = px.line(serie, x="round", y="cumulata", color="scuderia", markers=True,
                      color_discrete_map=COLORI, labels={"round":"Round", "cumulata":"Punti cumulati nel periodo", "scuderia":"Scuderia"},
                      hover_data=["grandPrixName", "punti_calcolo"])
        fig.update_xaxes(dtick=1)
        st.plotly_chart(grafico_stile(fig, 440), use_container_width=True)
    else:
        st.info("Seleziona almeno una scuderia per visualizzarne l'andamento.")

    st.markdown("#### Confronto tra compagni di squadra")
    team = st.selectbox("Seleziona la scuderia", team_nomi, key="dettaglio_scuderia")
    compagni = confronta_compagni(dati, team)
    c3, c4 = st.columns([1.15, 1])
    with c3:
        fig = px.bar(compagni, x="pilota", y="punti_calcolo", color_discrete_sequence=[COLORI.get(team, ROSSO)],
                     text="punti_calcolo", labels={"pilota":"Pilota", "punti_calcolo":"Punti GP + Sprint"})
        fig.update_traces(textposition="outside", cliponaxis=False)
        st.plotly_chart(grafico_stile(fig, 370), use_container_width=True)
    with c4:
        team_row = scuderie[scuderie["scuderia"] == team].iloc[0]
        st.metric("Punti del team", f'{team_row["punti_calcolo"]:g}')
        st.metric("Vittorie GP", int(team_row["vittorie"]))
        st.metric("Podi GP", int(team_row["podi"]))
        st.caption("Sono inclusi tutti i piloti che hanno corso per il team nel periodo selezionato, anche eventuali sostituti.")

st.divider()
st.caption("F1 Performance Analytics 2024 • Progetto universitario di Data Science • Elaborazione Pandas, interfaccia Streamlit, grafici Plotly")
st.caption("Nota: i dati derivano esclusivamente dai CSV allegati; le statistiche si riferiscono all'intervallo di round selezionato. Nessuna previsione o modello ML è incluso.")
