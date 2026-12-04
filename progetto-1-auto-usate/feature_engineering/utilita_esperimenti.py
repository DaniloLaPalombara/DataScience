"""Operazioni comuni degli esperimenti storici di feature engineering."""
import numpy as np
import matplotlib.pyplot as plt
from scipy.sparse import hstack


# 1. Inizializzazione delle strutture OOF.
def inizializza_oof(
    strategie, numero_vendite, dtype_validazioni, *,
    nomi_array=("previsioni", "validazioni"), liste_aggiuntive=(),
    tempo_intermedio=None, liste_finali=()
):
    """Conserva schema, ordine dei campi e tipi specifici di ogni esperimento."""
    risultati = {}
    for strategia in strategie:
        # Una previsione per vendita; il contatore verifica la copertura unitaria.
        # Ogni strategia dispone di array e liste indipendenti.
        record = {
            nomi_array[0]: np.full(numero_vendite, np.nan),
            nomi_array[1]: np.zeros(numero_vendite, dtype=dtype_validazioni),
            "metriche_fold": [],
            "feature_fold": [],
        }
        # Dimensionalità, colonne eliminate e densità quando richieste.
        for nome in liste_aggiuntive:
            record[nome] = []
        # Registra separatamente i tempi, compresi selezione o trasformazioni.
        record["tempo_preprocessing"] = 0.0
        if tempo_intermedio is not None:
            record[tempo_intermedio] = 0.0
        record["tempo_addestramento"] = 0.0
        record["tempo_previsione"] = 0.0
        # Campi specifici aggiunti dopo i tempi (es. coefficienti/intercette MMR).
        for nome in liste_finali:
            record[nome] = []
        risultati[strategia] = record
    return risultati


# 2. Composizione dei blocchi senza cambiare formato, dtype o ordine.
def unisci_blocchi_csr(numeriche, categoriche, numero_colonne):
    """Riproduce hstack, eliminazione degli zeri e controlli originali."""
    # Unisce i blocchi nell'ordine numerico-categorico senza densificare.
    matrice = hstack([numeriche, categoriche], format="csr")
    # Rimuove gli zeri espliciti dalla rappresentazione sparsa.
    matrice.eliminate_zeros()
    # Conserva i controlli storici di dimensionalità e finitezza.
    assert matrice.shape[1] == numero_colonne
    assert np.isfinite(matrice.data).all()
    return matrice


# 3. Presentazione delle metriche per fold.
def mostra_mae_fold(risultati, strategie, numero_fold):
    """Mostra il MAE delle strategie nei singoli fold."""

    print("\nMAE DELLE STRATEGIE NEI SINGOLI FOLD")

    print("-" * 95)

    intestazione = f"{'Strategia':<15}"

    for fold in range(1, numero_fold + 1):

        intestazione += (
            f"{'Fold ' + str(fold):>14}"
        )

    print(intestazione)

    for strategia in strategie:

        riga = f"{strategia:<15}"

        for metriche in risultati[
            strategia
        ]["metriche_fold"]:

            riga += (
                f"{metriche['mae']:>14.2f}"
            )

        print(riga)


# 4. Salvataggio delle figure con nota metodologica.
def salva_grafico(fig, percorso, nota):
    """Salva una figura con risoluzione uniforme."""

    # Inserisce la nota metodologica.
    fig.text(
        0.5,
        0.025,
        nota,
        ha="center",
        fontsize=10
    )

    # Riserva spazio alla nota e alle etichette.
    fig.tight_layout(
        rect=[0, 0.10, 1, 1]
    )

    # Mantiene la risoluzione grafica del progetto.
    fig.savefig(
        percorso,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# 5. Aggregazione delle previsioni OOF, indipendente dal modello.
def base_riepilogo_oof(risultato, y, calcola_metriche):
    """Verifica la copertura e calcola le metriche sull'intero training OOF."""
    # Ogni osservazione deve essere validata esattamente una volta.
    assert (risultato["validazioni"] == 1).all()
    previsioni = risultato["previsioni"]
    assert np.isfinite(previsioni).all()
    metriche = calcola_metriche(y, previsioni)
    # Deviazione standard della MAE dei fold (non errore standard).
    deviazione_mae = np.std([dati["mae"] for dati in risultato["metriche_fold"]])
    return previsioni, metriche, deviazione_mae


def tempo_equivalente_oof(risultato, tempo_intermedio=None):
    """Attribuisce il preprocessing condiviso a ogni strategia autonoma."""
    tempo = risultato["tempo_preprocessing"]
    if tempo_intermedio is not None:
        tempo = tempo + risultato[tempo_intermedio]
    return tempo + risultato["tempo_addestramento"] + risultato["tempo_previsione"]


# 6. Grafici comparativi: le etichette e la nota restano nell'esperimento.
def barre_prestazioni(riepilogo, strategie, etichette, *, dimensioni,
                      larghezza, titolo, dimensione_titolo=15,
                      formato="%.2f", padding=4, dimensione_etichetta=None,
                      colori=("#174A7E", "#83B5DB")):
    """Crea il confronto MAE/RMSE con lo stile storico del chiamante."""
    mae = [riepilogo[s]["mae"] for s in strategie]
    rmse = [riepilogo[s]["rmse"] for s in strategie]
    posizioni = np.arange(len(strategie))
    fig, ax = plt.subplots(figsize=dimensioni)
    # Barre affiancate, ordine delle serie e annotazioni invariati.
    barre_mae = ax.bar(posizioni - larghezza / 2, mae, larghezza,
                       label="MAE", color=colori[0])
    barre_rmse = ax.bar(posizioni + larghezza / 2, rmse, larghezza,
                        label="RMSE", color=colori[1])
    opzioni = {"fmt": formato, "padding": padding}
    if dimensione_etichetta is not None:
        opzioni["fontsize"] = dimensione_etichetta
    for barre in (barre_mae, barre_rmse):
        ax.bar_label(barre, **opzioni)
    ax.set_xticks(posizioni, labels=etichette)
    ax.set_title(titolo, fontsize=dimensione_titolo, fontweight="bold")
    ax.set_ylabel("Errore di previsione (USD)")
    ax.set_ylim(0, max(mae + rmse) * 1.18)
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    return fig


def barre_tempi(riepilogo, strategie, etichette, *, chiave_tempo,
                colori, dimensioni, titolo, dimensione_titolo=15,
                formato="%.2f s", dimensione_etichetta=None,
                xlabel=None, ylabel="Tempo equivalente per cinque fold (secondi)",
                margine=1.20, limite_minimo=None):
    """Crea il confronto dei tempi conservando scala e stile originali."""
    valori = [riepilogo[s][chiave_tempo] for s in strategie]
    fig, ax = plt.subplots(figsize=dimensioni)
    barre = ax.bar(etichette, valori, color=colori)
    opzioni = {"fmt": formato, "padding": 4}
    if dimensione_etichetta is not None:
        opzioni["fontsize"] = dimensione_etichetta
    ax.bar_label(barre, **opzioni)
    ax.set_title(titolo, fontsize=dimensione_titolo, fontweight="bold")
    if xlabel is not None:
        ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    limite = max(valori) * margine
    if limite_minimo is not None:
        limite = max(limite, limite_minimo)
    ax.set_ylim(0, limite)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    return fig


# 7. Nucleo condiviso della valutazione sperimentale.
def intestazione_fold(numero_fold, numero_fold_totali, larghezza, vin,
                      indici_train, indici_val, *, mostra_dimensioni=True):
    """Mostra il fold e verifica la separazione dei veicoli."""
    print("\n" + "=" * larghezza)
    print(f"FOLD {numero_fold} DI {numero_fold_totali}")
    print("=" * larghezza)
    # Nessun VIN deve comparire contemporaneamente nei due insiemi.
    verifica_vin_disgiunti(vin, indici_train, indici_val)
    if mostra_dimensioni:
        print(f"Vendite addestramento: {len(indici_train)}")
        print(f"Vendite validazione: {len(indici_val)}")


def fit_predict_cronometrati(modello, matrice_train, matrice_val,
                             recupera_target, cronometro):
    """Esegue fit e predict separatamente, conservando i confini dei tempi."""
    # Il target viene recuperato dentro il tratto cronometrato, come in origine.
    inizio = cronometro()
    modello.fit(matrice_train, recupera_target())
    tempo_addestramento = cronometro() - inizio
    # La previsione utilizza soltanto la matrice di validazione.
    inizio = cronometro()
    previsioni = modello.predict(matrice_val)
    tempo_previsione = cronometro() - inizio
    return modello, previsioni, tempo_addestramento, tempo_previsione


def registra_oof_fold(risultato, indici_val, previsioni, metriche, numero_feature):
    """Conserva previsioni, copertura e metriche senza modificarne i tipi."""
    # Le previsioni ritornano nelle posizioni originali delle vendite.
    registra_validazione_oof(risultato["previsioni"], risultato["validazioni"],
                            indici_val, previsioni)
    risultato["metriche_fold"].append(metriche)
    risultato["feature_fold"].append(numero_feature)


def accumula_tempi_fold(risultato, tempo_preprocessing, tempo_addestramento,
                         tempo_previsione, *, intermedio=None):
    """Attribuisce il preprocessing condiviso al costo equivalente autonomo."""
    risultato["tempo_preprocessing"] += tempo_preprocessing
    if intermedio is not None:
        nome, valore = intermedio
        risultato[nome] += valore
    risultato["tempo_addestramento"] += tempo_addestramento
    risultato["tempo_previsione"] += tempo_previsione


def mostra_errori_fold(metriche, previsioni, *, cifre_r2=4):
    """Stampa le metriche e conta i prezzi negativi, senza correggerli."""
    print(f"MAE: {metriche['mae']:.2f} USD")
    print(f"RMSE: {metriche['rmse']:.2f} USD")
    print(f"R2: {metriche['r2']:.{cifre_r2}f}")
    print("Previsioni negative:", int((previsioni < 0).sum()))


# 8. Motore condiviso degli esperimenti di selezione delle feature.
def valuta_selezioni(X, y, vin, *, configurazioni, genera_fold,
                     numero_fold_totali, inizializza, prepara, seleziona,
                     crea_modello, calcola_metriche, cronometro,
                     dimensione_attesa=None):
    """Esegue le ablation numeriche, categoriche e combinate sullo stesso schema.

    Ogni chiamante conserva la preparazione e la selezione specifiche. Il
    selettore restituisce le due matrici, il tempo di selezione e, quando
    previsto, il numero di colonne eliminate da registrare separatamente.
    """
    risultati = inizializza(len(y))
    dimensioni_riferimento = []
    configurazioni = tuple(configurazioni)
    # Il preprocessing viene appreso una sola volta sul training di ogni fold.
    for numero_fold, (indici_train, indici_val) in enumerate(genera_fold(X, y, vin), 1):
        intestazione_fold(numero_fold, numero_fold_totali, 95, vin,
                          indici_train, indici_val)
        *blocchi, feature_riferimento, tempo_preprocessing = prepara(
            X[indici_train], X[indici_val]
        )
        dimensioni_riferimento.append(feature_riferimento)
        y_train, y_val = y[indici_train], y[indici_val]
        # Le strategie di uno stesso fold riutilizzano esattamente i blocchi.
        for posizione, (strategia, parametro) in enumerate(configurazioni, 1):
            matrice_train, matrice_val, tempo_selezione, eliminate = seleziona(
                blocchi, feature_riferimento, strategia, parametro, posizione
            )
            modello, previsioni, tempo_addestramento, tempo_previsione = (
                fit_predict_cronometrati(crea_modello(), matrice_train,
                                        matrice_val, lambda: y_train, cronometro)
            )
            # Nessun clipping: le previsioni negative restano nell'OOF.
            assert np.isfinite(previsioni).all()
            metriche = calcola_metriche(y_val, previsioni)
            risultato = risultati[strategia]
            registra_oof_fold(risultato, indici_val, previsioni, metriche,
                              matrice_train.shape[1])
            if eliminate is not None:
                risultato["colonne_eliminate_fold"].append(eliminate)
            accumula_tempi_fold(risultato, tempo_preprocessing,
                                tempo_addestramento, tempo_previsione,
                                intermedio=("tempo_selezione", tempo_selezione))
            if eliminate is not None:
                print(f"Colonne eliminate: {eliminate}")
            print(f"Feature mantenute: {matrice_train.shape[1]}")
            mostra_errori_fold(metriche, previsioni)
            print(f"Tempo addestramento: {tempo_addestramento:.2f} s")
            # Non conservare le matrici o il modello della strategia precedente.
            del matrice_train, matrice_val, modello
        del blocchi
    if dimensione_attesa is not None:
        assert np.isclose(np.mean(dimensioni_riferimento), dimensione_attesa,
                          atol=0.01, rtol=0), "Dimensionalita' di riferimento non riprodotta."
    return risultati


# 9. Copertura OOF per gli esperimenti con una strategia alla volta.
def inizializza_predizioni_oof(numero_vendite):
    """Una posizione per vendita; inizialmente nessuna validazione."""
    return np.full(numero_vendite, np.nan), np.zeros(numero_vendite, dtype=int)


def verifica_vin_disgiunti(vin, indici_train, indici_val):
    """Impedisce la contaminazione tra training e validazione per VIN."""
    assert not set(vin[indici_train]).intersection(vin[indici_val])


def registra_validazione_oof(previsioni_oof, conteggio, indici_val, previsioni):
    """Scrive nelle posizioni originali e incrementa il contatore di copertura."""
    previsioni_oof[indici_val] = previsioni
    conteggio[indici_val] += 1


def metriche_oof_complete(y, previsioni_oof, conteggio, calcola_metriche):
    """Calcola le metriche complessive solo dopo aver verificato la copertura."""
    assert (conteggio == 1).all()
    assert np.isfinite(previsioni_oof).all()
    return calcola_metriche(y, previsioni_oof)
