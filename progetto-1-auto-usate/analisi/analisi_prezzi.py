import csv
from math import isfinite
from pathlib import Path
from statistics import mean, median, quantiles

import matplotlib.pyplot as plt

if __package__:
    from .utilita_analisi import salva_figura
else:
    from utilita_analisi import salva_figura

if __package__:
    from .utilita_analisi import intero_it
else:
    from utilita_analisi import intero_it


def mostra_vendite_estreme(percorso_csv, minimo, massimo):
    """Conta le vendite ai due estremi e mostra fino a tre esempi per prezzo."""
    conteggi = {minimo: 0, massimo: 0}

    with percorso_csv.open(encoding="utf-8", newline="") as file:
        for vendita in csv.DictReader(file):
            try:
                prezzo = float(vendita["sellingprice"])
            except (TypeError, ValueError):
                continue

            # Minimo e massimo provengono dai prezzi numerici finiti.
            if prezzo not in conteggi:
                continue

            conteggi[prezzo] += 1
            if conteggi[prezzo] <= 3:
                print(
                    f"Prezzo {prezzo:g} | {vendita['year']} "
                    f"{vendita['make']} {vendita['model']} | "
                    f"odometer={vendita['odometer']} | mmr={vendita['mmr']}"
                )

    print("Vendite al prezzo minimo:", conteggi[minimo])
    print("Vendite al prezzo massimo:", conteggi[massimo])


def salva_istogramma(prezzi, massimo, percorso_grafico):
    """Salva la Figura 1 con fasce da 2.000 USD e dettaglio sotto i 50.000 USD."""
    ampiezza_fascia = 2000
    limite_vista = 50000

    # La vista comprende i prezzi da 0 incluso a 50.000 escluso.
    prezzi_in_vista = [prezzo for prezzo in prezzi if 0 <= prezzo < limite_vista]
    sopra_soglia = sum(prezzo >= limite_vista for prezzo in prezzi)
    limiti_fasce = range(0, limite_vista + ampiezza_fascia, ampiezza_fascia)

    if not prezzi_in_vista:
        raise ValueError("Nessun prezzo nella fascia prevista per la Figura 1.")

    figura, asse = plt.subplots(figsize=(10, 5))
    conteggi, bordi, barre = asse.hist(
        prezzi_in_vista,
        bins=limiti_fasce,
        color="#80afbf",
        edgecolor="white",
    )

    # Usiamo i conteggi delle barre per evidenziare la fascia più frequente.
    indice = conteggi.argmax()
    barre[indice].set_facecolor("#176080")
    inizio = int(bordi[indice])
    fine = int(bordi[indice + 1])
    numero = int(conteggi[indice])

    print(
        f"Fascia più frequente nella vista: da {inizio} a meno di {fine} USD "
        f"({numero} vendite)"
    )

    asse.set_title(
        f"La fascia più frequente va da {intero_it(inizio)} "
        f"a meno di {intero_it(fine)} USD",
        loc="left",
        fontweight="bold",
        pad=14,
    )
    # Media e mediana calcolate sull'intero dataset, non solo sulla vista.
    media, mediana = mean(prezzi), median(prezzi)
    asse.axvline(media, color='#EE7733', linestyle='--', linewidth=2,
                 label=f'Media: {intero_it(media)} USD')
    asse.axvline(mediana, color='#AA4499', linestyle='-', linewidth=2,
                 label=f'Mediana: {intero_it(mediana)} USD')
    asse.set_ylim(0, max(conteggi)*1.16)
    asse.annotate(f'{intero_it(numero)} vendite', ((inizio+fine)/2, numero),
                  xytext=(0,8), textcoords='offset points', ha='center',
                  color='#182B3D', fontweight='bold')
    asse.legend(frameon=False)
    asse.set_xlabel("Prezzo di vendita (USD)")
    asse.set_ylabel("Numero di vendite")
    asse.set_xlim(0, limite_vista)
    asse.set_xticks(range(0, limite_vista + 1, 10000))
    asse.xaxis.set_major_formatter(lambda valore, _: intero_it(valore))
    asse.yaxis.set_major_formatter(lambda valore, _: intero_it(valore))
    asse.set_axisbelow(True)
    asse.grid(axis="y", alpha=0.2)
    asse.spines[["top", "right"]].set_visible(False)

    # La nota quantifica la parte della distribuzione esclusa dalla vista.
    quota_visibile = 100 * len(prezzi_in_vista) / len(prezzi)
    quota_testo = f"{quota_visibile:.1f}".replace(".", ",")
    figura.text(
        0.02, 0.025,
        f"Ogni barra copre {intero_it(ampiezza_fascia)} USD. "
        f"La vista include il {quota_testo}% delle vendite.\n"
        f"Da {intero_it(limite_vista)} USD in su: {intero_it(sopra_soglia)} vendite. "
        f"Prezzo massimo osservato: {intero_it(massimo)} USD.",
        fontsize=9,
        color="#444444",
    )
    figura.tight_layout(rect=(0, 0.12, 1, 1))

    percorso_grafico.parent.mkdir(exist_ok=True)
    salva_figura(figura, percorso_grafico, dpi=180)
    print("Grafico salvato in:", percorso_grafico)


def main():
    cartella_progetto = Path(__file__).resolve().parents[1]
    percorso_csv = cartella_progetto / "dati" / "vendite_filtrate.csv"
    percorso_grafico = cartella_progetto / "risultati" / "distribuzione_prezzi.png"

    # Conserviamo tutti i prezzi numerici finiti per le statistiche descrittive.
    prezzi = []
    valori_non_validi = 0
    prezzi_zero = 0
    prezzi_negativi = 0

    with percorso_csv.open(encoding="utf-8", newline="") as file:
        for vendita in csv.DictReader(file):
            try:
                prezzo = float(vendita["sellingprice"])
            except (TypeError, ValueError):
                valori_non_validi += 1
                continue

            if not isfinite(prezzo):
                valori_non_validi += 1
                continue

            prezzi.append(prezzo)
            if prezzo == 0:
                prezzi_zero += 1
            elif prezzo < 0:
                prezzi_negativi += 1

    print("Prezzi numerici finiti:", len(prezzi))
    print("Valori non validi:", valori_non_validi)
    print("Prezzi uguali a zero:", prezzi_zero)
    print("Prezzi negativi:", prezzi_negativi)

    if not prezzi:
        raise ValueError("Il CSV non contiene prezzi numerici finiti.")

    minimo = min(prezzi)
    massimo = max(prezzi)
    print("Prezzo minimo:", minimo)
    print("Prezzo massimo:", massimo)
    mostra_vendite_estreme(percorso_csv, minimo, massimo)

    # Le statistiche usano l'intera distribuzione, inclusi i prezzi estremi.
    print(f"Prezzo medio: {mean(prezzi):.2f}")
    if len(prezzi) >= 2:
        q1, mediana, q3 = quantiles(prezzi, n=4, method="inclusive")
        print(f"Primo quartile (Q1): {q1:.2f}")
        print(f"Mediana: {mediana:.2f}")
        print(f"Terzo quartile (Q3): {q3:.2f}")
        print(f"Scarto interquartile (IQR): {q3 - q1:.2f}")

    salva_istogramma(prezzi, massimo, percorso_grafico)


if __name__ == "__main__":
    main()
