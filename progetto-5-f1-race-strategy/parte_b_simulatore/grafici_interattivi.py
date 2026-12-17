"""Visualizzazioni Plotly dei risultati, senza modificare il modello o i grafici Matplotlib."""

import plotly.graph_objects as go
from analisi import MIN_BOX, MAX_BOX, Sensibilita, distacco_cumulativo
from grafici import COLORI_MESCOLE, separa_stint
from simulazione import Risultato

COLORI_STRATEGIE = {"Strategia A": "#5ED1F5", "Strategia B": "#F8A66A", "Ottimale": "#FFFFFF"}
STILI = {"Strategia A": "solid", "Strategia B": "dash"}
SFONDO = "#171B25"
TESTO = "#F0F2F6"
GRIGLIA = "#343B4B"


def imposta_layout(fig: go.Figure, altezza: int, x: str | None = None, y: str | None = None):
    """Stile comune, griglia discreta, legende leggibili su fondo scuro."""
    fig.update_layout(paper_bgcolor=SFONDO, plot_bgcolor=SFONDO, font=dict(color=TESTO, size=13),
                      height=altezza, margin=dict(l=50, r=24, t=48, b=48),
                      legend=dict(orientation="h", yanchor="bottom", y=1.03, xanchor="left", x=0,
                                  itemclick=False, itemdoubleclick=False),
                      hoverlabel=dict(bgcolor="#10131A", font_color=TESTO),
                      xaxis_title=x, yaxis_title=y,
                      xaxis=dict(gridcolor=GRIGLIA, zerolinecolor=GRIGLIA),
                      yaxis=dict(gridcolor=GRIGLIA, zerolinecolor=GRIGLIA))
    return fig


def grafico_passo(risultati: dict[str, Risultato]) -> go.Figure:
    """Una traccia per stint, con colore mescola, stile strategia e hover esplicito."""
    fig = go.Figure()
    # Legende indipendenti dalla sequenza reale delle mescole, come in SIM-04.
    for mescola, colore in COLORI_MESCOLE.items():
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", name=mescola,
                                 line=dict(color=colore, width=4), hoverinfo="skip"))
    for nome, stile in STILI.items():
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines+markers", name=f"{nome} ({'continua' if nome.endswith('A') else 'tratteggiata'})",
                                 line=dict(color="#F0F2F6", dash=stile, width=2),
                                 marker=dict(size=6, symbol="circle" if nome.endswith('A') else "square"), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name="Pit stop",
                             marker=dict(color="#F0F2F6", symbol="x", size=9), hoverinfo="skip"))
    for nome, risultato in risultati.items():
        for stint in separa_stint(risultato.giri):
            mescola = stint[0].mescola
            fig.add_trace(go.Scatter(x=[g.numero for g in stint], y=[g.passo for g in stint],
                                     mode="lines+markers" if len(stint) == 1 else "lines", name=nome,
                                     line=dict(color=COLORI_MESCOLE[mescola], dash=STILI[nome], width=3),
                                     marker=dict(size=11, symbol="circle" if nome.endswith('A') else "square",
                                                 line=dict(color="#10131A", width=1)),
                                     customdata=[g.eta_gomma for g in stint], showlegend=False,
                                     hovertemplate=f"{nome} · {mescola}<br>Giro %{{x}}<br>Passo %{{y:.3f}} s<br>Età gomma %{{customdata}} giri<extra></extra>"))
        pit = [g for g in risultato.giri if g.pit_stop]
        if pit:
            fig.add_trace(go.Scatter(x=[g.numero for g in pit], y=[g.passo for g in pit], mode="markers",
                                     name=nome, showlegend=False,
                                     marker=dict(symbol="x", size=10, color=[COLORI_MESCOLE[g.mescola] for g in pit],
                                                 line=dict(color="#FFFFFF", width=1)),
                                     hovertemplate=f"{nome} · pit stop dopo giro %{{x}}<br>Passo %{{y:.3f}} s<extra></extra>"))
    n = len(next(iter(risultati.values())).giri)
    imposta_layout(fig, 400, "Giro", "Passo in pista (s/giro)")
    fig.update_xaxes(range=[0.5, n + 0.5], dtick=1 if n <= 12 else None)
    return fig


def grafico_distacco(a: Risultato, b: Risultato) -> go.Figure:
    giri, valori = distacco_cumulativo(a, b)
    fig = go.Figure(go.Scatter(x=giri, y=valori, name="T_B − T_A", mode="lines+markers",
                               line=dict(color="#5ED1F5", width=2.5), marker=dict(size=4),
                               customdata=["A in vantaggio" if v > 1e-9 else "B in vantaggio" if v < -1e-9 else "Parità" for v in valori],
                               hovertemplate="Giro %{x}<br>Distacco %{y:+.3f} s<br>%{customdata}<extra></extra>"))
    fig.add_hline(y=0, line_dash="dash", line_color="#A7AFBD", annotation_text="Parità")
    return imposta_layout(fig, 340, "Giro", "T_B − T_A (s)")


def grafico_sensibilita(analisi: Sensibilita, perdita_attuale: float) -> go.Figure:
    # Campioni esatti delle rette ogni secondo; aggiungiamo valore corrente e punto di equilibrio.
    x = set(float(i) for i in range(int(MIN_BOX), int(MAX_BOX) + 1))
    x.add(perdita_attuale)
    if analisi.equilibrio is not None:
        x.add(analisi.equilibrio)
    x = sorted(x)
    fig = go.Figure()
    for i, nome in enumerate(STILI):
        fig.add_trace(go.Scatter(x=x, y=[analisi.tempi(t)[i] for t in x], mode="lines", name=nome,
                                 line=dict(color=COLORI_STRATEGIE[nome], dash=STILI[nome], width=3),
                                 hovertemplate=f"{nome}<br>Perdita %{{x:.3f}} s<br>Totale %{{y:.3f}} s<extra></extra>"))
    fig.add_vline(x=perdita_attuale, line_dash="dot", line_color="#A7AFBD", annotation_text="Impostata")
    if analisi.equilibrio is not None:
        eq = analisi.equilibrio
        fig.add_trace(go.Scatter(x=[eq], y=[analisi.tempi(eq)[0]], name="Equilibrio", mode="markers",
                                 marker=dict(symbol="diamond", color="#FFFFFF", size=12, line=dict(color="#10131A", width=1)),
                                 hovertemplate="Equilibrio %{x:.3f} s/sosta<br>Totale %{y:.3f} s<extra></extra>"))
    return imposta_layout(fig, 365, "Perdita per pit stop (s)", "Tempo totale (s)")


def grafico_strategie(risultati: dict[str, Risultato]) -> go.Figure:
    """Barre proporzionali; ogni stint ha base e lunghezza esatte, anche se dura un giro."""
    fig = go.Figure()
    for nome, r in risultati.items():
        for stint in separa_stint(r.giri):
            m = stint[0].mescola
            durata = len(stint)
            inizio, fine = stint[0].numero, stint[-1].numero
            fig.add_trace(go.Bar(orientation="h", x=[durata], base=[inizio - 1], y=[nome],
                                 name=m, showlegend=False,
                                 marker=dict(color=COLORI_MESCOLE[m], line=dict(color=SFONDO, width=1.5)),
                                 text=[f"{m} · {durata} {'giro' if durata == 1 else 'giri'}"],
                                 textposition="inside", insidetextanchor="middle",
                                 textfont=dict(color="white" if m == "Soft" else "#111827", size=13),
                                 hovertemplate=f"{nome} · {m}<br>Giri {inizio}–{fine}<br>Durata {durata} giri<extra></extra>"))
        soste = [g.numero for g in r.giri if g.pit_stop]
        if soste:
            fig.add_trace(go.Scatter(x=soste, y=[nome]*len(soste), mode="markers", name="Pit stop", showlegend=False,
                                     marker=dict(symbol="diamond", size=11, color="#FFFFFF", line=dict(color="#10131A", width=2)),
                                     hovertemplate="Pit stop dopo giro %{x}<extra></extra>"))
    n = len(next(iter(risultati.values())).giri)
    imposta_layout(fig, 190 if len(risultati) == 1 else 235, "Giri completati")
    fig.update_layout(barmode="overlay", bargap=0.38, margin=dict(l=95, r=24, t=12, b=38),
                      uniformtext_minsize=9, uniformtext_mode="hide")
    fig.update_xaxes(range=[0, n], dtick=1 if n <= 12 else None)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return fig


def grafico_composizione(risultati: dict[str, Risultato]) -> go.Figure:
    """Barre impilate con il tempo effettivo in pista e la somma delle perdite ai box."""
    nomi = list(risultati)
    pista = [r.tempo_pista for r in risultati.values()]
    box = [r.tempo_box for r in risultati.values()]
    fig = go.Figure([
        go.Bar(x=pista, y=nomi, orientation="h", name="In pista", marker_color="#347D9C",
               hovertemplate="%{y}<br>In pista: %{x:.3f} s<extra></extra>"),
        go.Bar(x=box, y=nomi, orientation="h", name="Ai box", marker_color="#EF4444",
               hovertemplate="%{y}<br>Ai box: %{x:.3f} s<extra></extra>")
    ])
    imposta_layout(fig, 205, "Tempo (s)")
    fig.update_layout(barmode="stack", bargap=0.40, margin=dict(l=95, r=24, t=40, b=38))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return fig
