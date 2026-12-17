"""Interfaccia Streamlit per confrontare due strategie di Formula 1."""

import pandas as pd
import streamlit as st

from simulazione import MESCOLE, ParametriMescola, formatta_tempo, simula_strategia
from gare import carica_gare_con_fonte
from esportazione import crea_dettaglio, esporta_csv
from circuiti import trova_circuito
from analisi import MIN_BOX, MAX_BOX, analizza_sensibilita
from grafici import separa_stint
from grafici_interattivi import (grafico_passo, grafico_distacco, grafico_sensibilita,
                                 grafico_strategie, grafico_composizione)
from ottimizzazione import StrategiaOttima, ottimizza_strategia

# Configurazione della pagina: l'app si aggiorna automaticamente a ogni modifica.
st.set_page_config(page_title="F1 Race Strategy Simulator", page_icon="🏁", layout="wide")
# Lo stile è locale e non carica font, immagini o risorse esterne.
st.markdown("""<style>
.block-container {max-width: 1440px; padding-top: 2rem; padding-bottom: 2.5rem;}
[data-testid="stMetric"] {background: #191E29; border: 1px solid #343B4B; border-left: 3px solid #F0444B; border-radius: 12px; padding: 1rem;}
[data-testid="stMetricValue"] {font-variant-numeric: tabular-nums;}
[data-testid="stMetricLabel"] {color: #C4CBD8;}
[data-testid="stTabs"] [data-baseweb="tab-list"] {gap: 0.65rem; border-bottom: 1px solid #333A49;}
[data-testid="stTabs"] [data-baseweb="tab"] {font-size: 1rem; font-weight: 650; padding: 0.65rem 1rem;}
[data-testid="stTabs"] [aria-selected="true"] {color: #FF656B;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color: #343B4B;}
[data-testid="stHeading"] h1 {font-weight: 800; letter-spacing: -0.035em;}
</style>""", unsafe_allow_html=True)
st.title("F1 Race Strategy Simulator")
st.caption("Confronta strategie, stint e perdite ai box. SIM-05 · Modello didattico, non dati di telemetria.")


def salva_impostazione(chiave, chiave_salvata):
    """Copia una modifica del widget nella memoria persistente della sessione."""
    st.session_state[chiave_salvata] = st.session_state[chiave]


def controllo_persistente(widget, chiave, valore_iniziale, **argomenti):
    """Mantiene il valore anche quando un widget non viene temporaneamente mostrato.

    La chiave del widget non dipende dal numero di giri o dal numero di soste.
    I limiti dei widget delle strategie sono fissi: il controllo della compatibilità
    con la gara avviene separatamente, senza modificare le scelte dell'utente.
    """
    chiave_salvata = f"salvato_{chiave}"
    if chiave_salvata not in st.session_state:
        st.session_state[chiave_salvata] = valore_iniziale
    if chiave not in st.session_state:
        st.session_state[chiave] = st.session_state[chiave_salvata]
    return widget(key=chiave, on_change=salva_impostazione,
                  args=(chiave, chiave_salvata), **argomenti)


# Il CSV della Parte A ha precedenza; la copia locale permette l'uso autonomo.
try:
    dataset = carica_gare_con_fonte()
    gare = {gara.nome: gara for gara in dataset.gare}
    errore_csv = None
except (OSError, ValueError, UnicodeError) as errore:
    dataset = None
    gare = {}
    errore_csv = str(errore)


# La scheda scenario resta visibile sopra le quattro sezioni, senza sidebar dispersiva.
with st.container(border=True):
    info_gp, layout_gp = st.columns([2.6, 1], vertical_alignment="center")
    with info_gp:
        personalizzato = "Scenario personalizzato"
        opzioni = [personalizzato, *gare]
        if errore_csv:
            st.warning(f"Dati storici non disponibili: {errore_csv}. Puoi usare lo scenario personalizzato.")
        elif dataset.avviso:
            st.warning(dataset.avviso)
        if st.session_state.get("scenario_gara", personalizzato) not in opzioni:
            st.session_state["scenario_gara"] = personalizzato
        scenario = st.selectbox("Gran Premio / scenario", opzioni, key="scenario_gara")
        gara = gare.get(scenario)
        if gara is None:
            origine_numero_giri = "Personalizzato"
            fonte_numero_giri = "Impostato dall'utente"
            numero_giri = int(controllo_persistente(
                st.number_input, "numero_giri", 57, label="Numero di giri",
                min_value=1, max_value=100, step=1))
            st.caption("Scenario personalizzato · numero di giri scelto dall'utente.")
        else:
            numero_giri = gara.giri
            origine_numero_giri = f"Storico F1DB {gara.anno}"
            fonte_numero_giri = dataset.fonte
            st.markdown(f"### {gara.nome} · {gara.anno}")
            st.markdown(f"**{numero_giri} giri** · Round {gara.round} · {gara.data}")
            st.caption(f"Dato storico F1DB {gara.anno} · {gara.circuito} · {fonte_numero_giri}")
        st.caption("Passo, degrado, offset e perdita ai box sono ipotetici; i risultati sono stime del modello.")
    with layout_gp:
        if gara is None:
            st.markdown(f"### {numero_giri} giri")
            st.caption("Nessun circuito associato allo scenario personalizzato.")
        else:
            immagine = trova_circuito(gara)
            if immagine is None:
                st.caption("Layout verificato non disponibile per questo scenario; simulazione invariata.")
            else:
                try:
                    st.image(immagine.svg_per_visualizzazione(), width=190,
                             caption=f"Layout 2024 · {immagine.layout_id}")
                    st.caption("SVG: F1DB / Jules Roy · CC BY 4.0")
                except Exception:
                    st.caption("Immagine del circuito non visualizzabile; simulazione invariata.")


def configura_parametri():
    """Parametri comuni della vettura teorica; non derivano dal dataset storico."""
    st.header("Parametri ipotetici")
    c1, c2 = st.columns(2)
    passo_base = float(c1.number_input("Passo base (s/giro)", min_value=30.0, max_value=300.0,
                                      value=90.0, step=0.1, format="%.2f", key="passo_base",
                                      help="Tempo con un set Medium nuovo, senza degrado né pit stop."))
    perdita_box = float(c2.number_input("Tempo perso per pit stop (s)", min_value=MIN_BOX,
                                        max_value=MAX_BOX, value=22.0, step=0.5, key="perdita_box"))
    st.subheader("Modello pneumatici (ipotetico)")
    st.caption("Offset rispetto alla Medium nuova; degrado = incremento del passo per giro già percorso.")
    valori_iniziali = {"Soft": (-0.5, 0.10), "Medium": (0.0, 0.06), "Hard": (0.5, 0.035)}
    colori = {"Soft": "#DC2626", "Medium": "#D6A500", "Hard": "#B8BDC5"}
    parametri = {}
    for mescola, colonna in zip(MESCOLE, st.columns(3)):
        offset_default, degrado_default = valori_iniziali[mescola]
        with colonna, st.container(border=True):
            st.markdown(f'<span style="color:{colori[mescola]};font-weight:800">● {mescola}</span>', unsafe_allow_html=True)
            offset = st.number_input("Offset (s)", min_value=-10.0, max_value=10.0,
                                     value=offset_default, step=0.1, format="%.2f",
                                     key=f"offset_{mescola}", disabled=mescola == "Medium")
            degrado = st.number_input("Degrado (s/giro)", min_value=0.0, max_value=5.0,
                                      value=degrado_default, step=0.005, format="%.3f",
                                      key=f"degrado_{mescola}")
            parametri[mescola] = ParametriMescola(float(offset), float(degrado))
    return passo_base, perdita_box, parametri


def configura_strategia(nome, chiave, n_soste_default, mescole_default):
    """Crea i controlli di una strategia e segnala eventuali incompatibilità."""
    st.subheader(nome)
    # Il massimo configurabile è sempre 5; non varia passando da una gara all'altra.
    n_soste = int(controllo_persistente(
        st.number_input, f"{chiave}_numero", n_soste_default,
        label="Numero di pit stop", min_value=0, max_value=5, step=1))
    soste = []
    mescole = []

    # Controlli compatti, con la sosta a fianco della mescola dello stint.
    for i in range(n_soste + 1):
        scelta_default = mescole_default[min(i, len(mescole_default) - 1)]
        c_m, c_s = st.columns([1.25, 1])
        mescole.append(controllo_persistente(
            c_m.selectbox, f"{chiave}_mescola_{i}", scelta_default,
            label=f"Mescola stint {i + 1}", options=MESCOLE))
        if i < n_soste:
            precedente = soste[-1] if soste else 0
            giro_default = min(99, precedente + max(1, (numero_giri - precedente) // (n_soste - i + 1)))
            soste.append(int(controllo_persistente(
                c_s.number_input, f"{chiave}_sosta_{i}", giro_default,
                label=f"Pit stop {i + 1}: dopo il giro", min_value=1, max_value=99, step=1)))

    # Validazione esplicita, senza modificare o scartare impostazioni salvate.
    errori = []
    massimo_soste = min(5, numero_giri - 1)
    if n_soste > massimo_soste:
        errori.append(f"Per {numero_giri} giri sono possibili al massimo {massimo_soste} pit stop; ne hai selezionati {n_soste}.")
    fuori_intervallo = [f"pit stop {i + 1} (giro {giro})" for i, giro in enumerate(soste)
                        if not 1 <= giro < numero_giri]
    if fuori_intervallo:
        limite = (f"giri da 1 a {numero_giri - 1}" if numero_giri > 1
                  else "nessun giro disponibile per una sosta")
        errori.append(f"Soste incompatibili: {', '.join(fuori_intervallo)}. Limite: {limite}.")
    if soste != sorted(set(soste)):
        errori.append("I giri delle soste devono essere distinti e in ordine crescente.")

    if not errori:
        inizio = 1
        for i, fine in enumerate(soste + [numero_giri]):
            st.caption(f"Stint {i + 1}: {mescole[i]} · giri {inizio}–{fine} ({fine - inizio + 1} giri)")
            inizio = fine + 1
    else:
        st.error(" ".join(errori) + " Impostazioni conservate: correggile per simulare.")
    return soste, mescole, errori


def mostra_stint(risultati):
    """Timeline leggibile anche per segmenti troppo piccoli per contenere testo."""
    st.plotly_chart(grafico_strategie(risultati), width="stretch", theme=None, config={"displaylogo": False})
    for nome, r in risultati.items():
        dettagli = [f"{s[0].mescola} · {len(s)} giri ({s[0].numero}–{s[-1].numero})" for s in separa_stint(r.giri)]
        pit = [str(g.numero) for g in r.giri if g.pit_stop]
        st.caption(f"{nome}: {' | '.join(dettagli)} · Pit stop dopo: {', '.join(pit) if pit else 'nessuna sosta'}")
    st.caption("I rombi segnano le soste. Passa il mouse sui segmenti per i dettagli, anche per gli stint di un giro.")


def applica_ottimo(chiave: str, ottimo: StrategiaOttima):
    """Callback esplicita: aggiorna unicamente la strategia scelta dall'utente.

    Conserva anche le chiavi persistenti, prima che Streamlit ricrei i widget.
    """
    valori = {f"{chiave}_numero": len(ottimo.soste)}
    valori.update({f"{chiave}_sosta_{i}": giro for i, giro in enumerate(ottimo.soste)})
    valori.update({f"{chiave}_mescola_{i}": mescola for i, mescola in enumerate(ottimo.mescole)})
    for k, v in valori.items():
        st.session_state[f"salvato_{k}"] = v
        st.session_state[k] = v
    st.session_state["messaggio_ottimo"] = f"Strategia ottimale applicata alla Strategia {chiave}."


tab_config, tab_risultati, tab_analisi, tab_ottimo = st.tabs(
    ["Configurazione", "Risultati", "Analisi", "Ottimizzazione"])

with tab_config:
    passo_base, perdita_box, parametri = configura_parametri()
    st.header("Configurazione delle strategie")
    col_a, col_b = st.columns(2)
    with col_a, st.container(border=True):
        soste_a, mescole_a, errori_a = configura_strategia("Strategia A", "A", 1, ["Medium", "Hard"])
    with col_b, st.container(border=True):
        soste_b, mescole_b, errori_b = configura_strategia("Strategia B", "B", 2, ["Soft", "Medium", "Hard"])
    with st.expander("Ipotesi e formula del modello", expanded=False):
        st.latex(r"t_i=t_{base}+\Delta_{m_i}+d_{m_i}\cdot a_i")
        st.latex(r"T=\sum_{i=1}^{N}t_i+n_{pit}\cdot t_{box}")
        st.markdown("""
    - Il passo base è il tempo teorico di una Medium nuova; l'offset rappresenta la differenza iniziale della mescola.
    - Il degrado è lineare: a ogni giro aumenta il tempo di un valore costante, specifico della mescola. L'età è zero al primo giro di ogni set.
    - Ogni pit stop avviene alla fine del giro indicato, monta un set nuovo e aggiunge una perdita di tempo costante.
    - Entrambe le strategie condividono numero di giri, passo base, parametri pneumatici e perdita ai box.
    - Non sono simulati carburante, traffico, meteo, safety car, incidenti, riscaldamento delle gomme o regolamenti sportivi sulle mescole: sono consentite anche strategie senza soste.
    - Il numero di giri di un Gran Premio selezionato proviene dal CSV F1DB 2024; nello scenario personalizzato è scelto dall’utente. Il CSV non fornisce parametri prestazionali al modello.
    - Il risultato è una stima deterministica, non una previsione reale. Passo gara, offset, degrado e perdita ai box sono ipotesi, non dati osservati.
    """)

# Le strategie non valide non vengono simulate; l'ottimizzazione resta indipendente.
strategie = {"Strategia A": (soste_a, mescole_a), "Strategia B": (soste_b, mescole_b)}
risultati = {}
for nome, errori in [("Strategia A", errori_a), ("Strategia B", errori_b)]:
    if not errori:
        try:
            soste, mescole = strategie[nome]
            risultati[nome] = simula_strategia(numero_giri, passo_base, parametri, soste, mescole, perdita_box)
        except ValueError as errore:
            st.error(f"{nome}: {errore}")

with tab_risultati:
    if len(risultati) == 2:
        a, b = risultati["Strategia A"], risultati["Strategia B"]
        differenza = abs(a.tempo_totale - b.tempo_totale)
        vincitore = "Parità" if differenza < 0.0005 else ("Strategia A" if a.tempo_totale < b.tempo_totale else "Strategia B")
        st.header("Risultati della simulazione")
        st.caption(f"Scenario: {scenario} · {numero_giri} giri · tempi stimati, non storici.")
        m1, m2, m3 = st.columns(3)
        m1.metric("Tempo totale A", formatta_tempo(a.tempo_totale), border=True)
        m2.metric("Tempo totale B", formatta_tempo(b.tempo_totale), border=True)
        m3.metric("Strategia più veloce", vincitore, delta=f"{differenza:.3f} s di vantaggio" if vincitore != "Parità" else None,
                  delta_color="off", border=True)
        m1.caption(f"{len(soste_a)} soste · {a.tempo_box:.3f} s persi ai box")
        m2.caption(f"{len(soste_b)} soste · {b.tempo_box:.3f} s persi ai box")
        st.subheader("Strategie e stint")
        mostra_stint(risultati)
        st.subheader("Tempo in pista e tempo perso ai box")
        st.plotly_chart(grafico_composizione(risultati), width="stretch", theme=None, config={"displaylogo": False})
        # Il riepilogo conserva l'ordine e le colonne originali.
        riepilogo = pd.DataFrame([
            {"Strategia": nome, "Pit stop": sum(g.pit_stop for g in r.giri),
             "Tempo medio in pista (s)": round(r.tempo_pista / numero_giri, 3),
             "Tempo in pista (s)": round(r.tempo_pista, 3), "Tempo ai box (s)": round(r.tempo_box, 3),
             "Tempo totale (s)": round(r.tempo_totale, 3)}
            for nome, r in risultati.items()
        ])
        st.dataframe(riepilogo, hide_index=True, width="stretch")
        dettaglio = crea_dettaglio(risultati)
        with st.expander("Dettaglio giro per giro"):
            st.dataframe(dettaglio, hide_index=True, width="stretch")
            dati_csv = esporta_csv(
                dettaglio, scenario=scenario, origine_numero_giri=origine_numero_giri,
                fonte_numero_giri=fonte_numero_giri, numero_giri=numero_giri,
                passo_base=passo_base, parametri=parametri, perdita_box=perdita_box,
                strategie=strategie,
            )
            st.download_button("Esporta risultati CSV", data=dati_csv,
                               file_name="risultati_strategie_f1.csv", mime="text/csv")
    else:
        st.warning("Correggi le strategie nella scheda Configurazione per visualizzare il confronto.")

with tab_analisi:
    if len(risultati) == 2:
        st.subheader("Andamento del passo gara")
        st.plotly_chart(grafico_passo(risultati), width="stretch", theme=None, config={"displaylogo": False})
        st.caption("X = sosta al termine del giro. Colore = mescola; A continua, B tratteggiata. Cerchio (A) o quadrato (B) per uno stint di un giro. Le soste sono escluse dal passo in pista.")
        c_distacco, c_sensibilita = st.columns(2)
        with c_distacco:
            st.subheader("Distacco cumulativo")
            st.plotly_chart(grafico_distacco(a, b), width="stretch", theme=None, config={"displaylogo": False})
            st.caption("T_B − T_A: positivo = A in vantaggio; negativo = B in vantaggio; 0 = parità. Include le perdite ai box.")
        with c_sensibilita:
            st.subheader("Analisi di sensibilità — perdita ai box")
            analisi = analizza_sensibilita(a, b)
            st.caption(f"Intervallo: {MIN_BOX:g}–{MAX_BOX:g} s per pit stop. Passo in pista, mescole, degrado e giri delle soste invariati.")
            st.plotly_chart(grafico_sensibilita(analisi, perdita_box), width="stretch", theme=None, config={"displaylogo": False})
            if analisi.stato == "equilibrio":
                st.markdown(f"**Punto di equilibrio: {analisi.equilibrio:.3f} s per pit stop.** A quel valore i tempi totali coincidono.")
            elif analisi.stato == "coincidenti":
                st.info("Le strategie hanno lo stesso numero di soste e lo stesso tempo in pista: sono in parità per tutto l'intervallo.")
            elif analisi.stato == "parallele":
                migliore = "A" if analisi.pista_a < analisi.pista_b else "B"
                st.info(f"Stesso numero di soste: le rette sono parallele. Nessun punto di equilibrio; strategia {migliore} sempre più veloce.")
            else:
                st.info("Non esiste un punto di equilibrio nell'intervallo considerato (0–120 s per pit stop).")
    else:
        st.warning("Correggi le strategie nella scheda Configurazione per accedere alle analisi comparative.")

with tab_ottimo:
    st.header("Trova la strategia migliore")
    st.caption("Ricerca esaustiva nel modello semplificato: non impone i regolamenti sportivi reali. Consente anche soste sulla stessa mescola.")
    massimo = st.radio("Numero massimo di pit stop da valutare", [0, 1, 2], index=2, horizontal=True, key="ottimo_max_soste")
    # L'impronta dipende solo da scenario e parametri della ricerca, non dalle strategie manuali.
    firma = (scenario, numero_giri, passo_base, perdita_box, massimo,
             tuple((m, parametri[m].offset, parametri[m].degrado) for m in MESCOLE))
    if st.button("Trova la strategia migliore", type="primary", key="cerca_ottimo"):
        try:
            with st.spinner("Valutazione delle strategie ammissibili…"):
                ottimo = ottimizza_strategia(numero_giri, passo_base, parametri, perdita_box, massimo)
            st.session_state["ottimo_salvato"] = (firma, ottimo)
        except (ValueError, ArithmeticError) as errore:
            st.error(str(errore))
            st.session_state.pop("ottimo_salvato", None)
    salvato = st.session_state.get("ottimo_salvato")
    if salvato and salvato[0] == firma:
        ottimo = salvato[1]
        r = ottimo.risultato
        with st.container(border=True):
            c1, c2, c3 = st.columns(3)
            c1.caption("Tempo totale previsto")
            c1.markdown(f"### {formatta_tempo(r.tempo_totale)}")
            c2.caption("Strategie valutate")
            c2.markdown(f"### {ottimo.strategie_valutate:,}".replace(",", "."))
            c3.caption("Pit stop")
            c3.markdown(f"### {len(ottimo.soste)}")
            st.markdown(f"**Mescole:** {' → '.join(ottimo.mescole)}")
            st.markdown(f"**Soste dopo i giri:** {', '.join(map(str, ottimo.soste)) if ottimo.soste else 'Nessuna'}")
            mostra_stint({"Ottimale": r})
            for nome in strategie:
                if nome in risultati:
                    delta = risultati[nome].tempo_totale - r.tempo_totale
                    testo = (f"{delta:.3f} s più veloce" if delta > 0.0005 else f"{-delta:.3f} s più lenta" if delta < -0.0005 else "Parità")
                    st.markdown(f"**Rispetto a {nome}:** {testo}")
                else:
                    st.caption(f"{nome}: confronto non disponibile (configurazione non valida).")
            st.caption("Ottimale esclusivamente per il modello semplificato, i parametri inseriti e lo spazio di strategie esplorato. Nessuna garanzia di conformità al regolamento reale.")
            c_a, c_b = st.columns(2)
            c_a.button("Applica alla Strategia A", key="applica_ottimo_A", on_click=applica_ottimo, args=("A", ottimo), width="stretch")
            c_b.button("Applica alla Strategia B", key="applica_ottimo_B", on_click=applica_ottimo, args=("B", ottimo), width="stretch")
            if st.session_state.get("messaggio_ottimo"):
                st.success(st.session_state.pop("messaggio_ottimo"))
        with st.expander("Dettaglio verificato della strategia ottimale"):
            st.dataframe(crea_dettaglio({"Ottimale": r}), hide_index=True, width="stretch")
    elif salvato:
        st.info("I parametri della ricerca sono cambiati. Esegui nuovamente l'ottimizzazione per ottenere un risultato aggiornato.")
    with st.expander("Metodo di ottimizzazione"):
        st.latex(r"T_{stint}(L)=L(t_{base}+\Delta_m)+d_m\frac{L(L-1)}{2}")
        st.markdown("Si valutano tutte le combinazioni di 0–2 soste, posizioni crescenti e sequenze di mescole (anche uguali). "
                    "Al miglior candidato si applica il simulatore originale per verificarne il tempo e produrne il dettaglio. "
                    "In parità numerica (entro 10⁻⁹ s), si preferiscono meno soste, poi le posizioni di sosta in ordine lessicografico e infine le mescole nell'ordine Soft, Medium, Hard.")
