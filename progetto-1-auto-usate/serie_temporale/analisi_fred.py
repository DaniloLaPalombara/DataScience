import csv
from datetime import date
from math import isfinite, isnan
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stile_grafici import salva_grafico as salva_figura_stile


import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


CODICE_SERIE = "CUUR0000SETA02"

MESI = (
    "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
    "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre",
)


def mese_anno(data):
    """Restituisce il mese e l'anno in italiano, ad esempio 'ottobre 2026'."""
    return f"{MESI[data.month - 1]} {data.year}"


def leggi_serie(percorso_csv):
    """Legge in ordine le date e i valori dell'indice, mantenendo i mesi vuoti."""
    date_serie = []
    valori = []

    with percorso_csv.open(encoding="utf-8-sig", newline="") as file:
        lettore = csv.DictReader(file)
        print("Colonne:", lettore.fieldnames)

        for riga in lettore:
            data = date.fromisoformat(riga["observation_date"])
            testo = riga[CODICE_SERIE].strip()

            # Una cella vuota conserva il proprio posto nel calendario.
            # Matplotlib interrompe la linea del grafico in quel punto.
            if testo == "":
                valore = float("nan")
            else:
                valore = float(testo)
                if not isfinite(valore) or valore <= 0:
                    raise ValueError(f"Indice dei prezzi non valido il {data}: {testo!r}")

            date_serie.append(data)
            valori.append(valore)

    if not date_serie:
        raise ValueError("Il CSV FRED non contiene osservazioni.")

    return date_serie, valori


def verifica_calendario(date_serie, valori):
    """Riepiloga i valori mancanti e verifica che le righe siano mesi consecutivi."""
    date_senza_valore = [
        data for data, valore in zip(date_serie, valori) if isnan(valore)
    ]

    print("Numero di righe:", len(date_serie))
    print("Data nella prima riga:", date_serie[0])
    print("Data nell'ultima riga:", date_serie[-1])
    print("Valori presenti:", len(valori) - len(date_senza_valore))
    print("Numero di celle indice vuote:", len(date_senza_valore))
    print("Date con indice vuoto:", ", ".join(map(str, date_senza_valore)))

    passaggi_irregolari = 0

    # Confrontiamo ogni data con la successiva, anche al passaggio tra due anni.
    for precedente, corrente in zip(date_serie, date_serie[1:]):
        distanza_mesi = (
            (corrente.year - precedente.year) * 12
            + corrente.month - precedente.month
        )
        if distanza_mesi != 1:
            passaggi_irregolari += 1
            print(f"Passaggio irregolare: {precedente} -> {corrente}")

    print("Passaggi mensili irregolari:", passaggi_irregolari)

    if passaggi_irregolari:
        raise ValueError(
            "Calendario irregolare: non è possibile usare 12 righe "
            "come distanza di un anno."
        )


def analizza_variazioni_annue(date_serie, valori):
    """Confronta ogni indice disponibile con quello di dodici mesi prima."""
    variazioni_annue = []

    for i in range(12, len(valori)):
        attuale = valori[i]
        precedente = valori[i - 12]

        # Per questo confronto devono essere disponibili entrambi i valori.
        if isnan(attuale) or isnan(precedente):
            continue

        variazione = (attuale / precedente - 1) * 100
        variazioni_annue.append((date_serie[i], variazione))

    print("Confronti annuali disponibili:", len(variazioni_annue))

    if variazioni_annue:
        mese_massimo, aumento = max(variazioni_annue, key=lambda voce: voce[1])
        mese_minimo, calo = min(variazioni_annue, key=lambda voce: voce[1])

        print(f"Aumento annuo massimo: {mese_massimo:%m/%Y} ({aumento:+.2f}%)")
        print(f"Calo annuo massimo: {mese_minimo:%m/%Y} ({calo:+.2f}%)")


def formato_percentuale(valore, posizione=None):
    """Formatta le percentuali con il segno e mostra lo zero come 0%."""
    if valore == 0:
        return "0%"
    return f"{valore:+.0f}%"


def salva_grafico(date_serie, valori, percorso_grafico):
    """Salva la Figura 4 usando il primo mese della serie come riferimento."""
    indice_iniziale = valori[0]
    if isnan(indice_iniziale):
        raise ValueError("Manca l'indice del mese scelto come riferimento.")

    # Tutti i mesi hanno la stessa base. I valori mancanti rimangono NaN.
    variazioni = [(valore / indice_iniziale - 1) * 100 for valore in valori]
    mese_base = mese_anno(date_serie[0])

    # L'etichetta finale si riferisce all'ultimo valore effettivamente osservato.
    ultimo = max(i for i, valore in enumerate(valori) if not isnan(valore))
    data_finale = date_serie[ultimo]
    variazione_finale = variazioni[ultimo]

    figura, asse = plt.subplots(figsize=(12, 5.5))
    asse.plot(date_serie, variazioni, color="#17689a", linewidth=1.6)
    asse.axhline(0, color="#555555", linestyle="--", linewidth=1)

    asse.set_title(
        "Quanto sono cambiati i prezzi dei veicoli usati negli Stati Uniti?",
        loc="left", fontsize=15, fontweight="bold", pad=15,
    )
    asse.set_ylabel(f"Variazione rispetto a {mese_base}")
    asse.yaxis.set_major_formatter(FuncFormatter(formato_percentuale))
    asse.grid(axis="y", alpha=0.2)
    asse.spines[["top", "right"]].set_visible(False)

    asse.scatter(date_serie[0], 0, color="#17689a", zorder=3)
    asse.annotate(
        f"{mese_base.capitalize()} · 0%",
        xy=(date_serie[0], 0),
        xytext=(5, 14), textcoords="offset points", fontsize=10,
    )

    # Scriviamo il dato finale a destra dell'ultimo punto, lontano dalla curva.
    asse.scatter(data_finale, variazione_finale, color="#17689a", zorder=3)
    asse.annotate(
        f"{mese_anno(data_finale).capitalize()}\n"
        f"{formato_percentuale(variazione_finale)}",
        xy=(data_finale, variazione_finale),
        xytext=(10, 0), textcoords="offset points",
        ha="left", va="center", fontsize=10,
        fontweight="bold", color="#17689a",
    )

    # Per la serie 1952–2026 le tacche vanno dal 1960 al 2020.
    primo_decennio = ((date_serie[0].year + 9) // 10) * 10
    anni_asse = list(range(primo_decennio, date_serie[-1].year + 1, 10))
    asse.set_xticks(
        [date(anno, 1, 1) for anno in anni_asse],
        labels=[str(anno) for anno in anni_asse],
    )
    durata = date_serie[-1] - date_serie[0]
    asse.set_xlim(right=date_serie[-1] + durata * 0.12)
    asse.margins(y=0.15)

    # La nota resta sotto il grafico per lasciare libera la linea.
    figura.text(
        0.02, 0.02,
        f"+100% significa che i prezzi sono raddoppiati rispetto a {mese_base}.\n"
        f"Le interruzioni della linea indicano i mesi con indice mancante. "
        f"Fonte: FRED, serie {CODICE_SERIE}.",
        fontsize=9, color="#444444",
    )
    figura.tight_layout(rect=(0, 0.10, 1, 1))

    percorso_grafico.parent.mkdir(exist_ok=True)
    salva_figura_stile(figura, percorso_grafico, dpi=180)
    print("Grafico salvato in:", percorso_grafico)
    plt.close(figura)
    plt.close(figura)


def main():
    cartella_progetto = Path(__file__).resolve().parents[1]
    percorso_csv = cartella_progetto / "dati" / f"{CODICE_SERIE}.csv"
    percorso_grafico = cartella_progetto / "risultati" / "serie_prezzi_fred.png"

    date_serie, valori = leggi_serie(percorso_csv)
    verifica_calendario(date_serie, valori)
    analizza_variazioni_annue(date_serie, valori)
    salva_grafico(date_serie, valori, percorso_grafico)


if __name__ == "__main__":
    main()