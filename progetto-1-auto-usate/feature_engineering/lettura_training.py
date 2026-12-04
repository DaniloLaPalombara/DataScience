"""Lettura unica delle colonne grezze. Le trasformazioni apprese restano nei fold."""
import csv
import hashlib

import numpy as np

from codifica_categoriche import prepara_matrice
from gestione_percorrenze import numero_o_nan, converti_condition, seleziona_training
from verifica_categoriche import COLONNE_CATEGORICHE, costruisci_categorie_composte, normalizza_categoria
from verifica_nuove_feature import estrai_anno_vendita


def leggi_training(percorso, includi_mmr):
    numeriche, prezzi, vin, mmr = [], [], [], []
    categorie = {nome: [] for nome in COLONNE_CATEGORICHE}
    impronta = hashlib.sha256()

    def righe_testo(file):
        # Il filtrato prodotto dal progetto è UTF-8, con righe terminate da LF o CRLF.
        for numero, raw in enumerate(file):
            impronta.update(raw)
            yield raw.decode("utf-8-sig" if numero == 0 else "utf-8")

    with percorso.open("rb") as file:
        for riga in csv.DictReader(righe_testo(file)):
            numeriche.append((numero_o_nan(riga["year"]), numero_o_nan(riga["odometer"]),
                              converti_condition(riga["condition"]), estrai_anno_vendita(riga["saledate"])))
            prezzi.append(numero_o_nan(riga["sellingprice"]))
            vin.append(riga["vin"].strip().upper())
            for nome in categorie:
                categorie[nome].append(normalizza_categoria(riga[nome]))
            if includi_mmr:
                mmr.append(riga["mmr"])

    indici, y, gruppi = seleziona_training(
        np.arange(len(vin)), np.asarray(prezzi, dtype=float), np.asarray(vin, dtype=str)
    )
    numeriche_train = np.asarray(numeriche, dtype=float)[indici]
    del numeriche, vin, prezzi
    categoriche_train = {k: np.asarray(v, dtype=object)[indici] for k, v in categorie.items()}
    del categorie
    X = prepara_matrice(numeriche_train, costruisci_categorie_composte(categoriche_train))
    mmr_train = None
    if includi_mmr:
        mmr_train = np.asarray([numero_o_nan(mmr[i]) for i in indici], dtype=float)
        if not (np.isfinite(mmr_train) & (mmr_train > 0)).all():
            raise ValueError("MMR non valido nel training")
    if X.shape != (447030, 12) or not (np.isfinite(y) & (y > 0)).all():
        raise ValueError("Training diverso dal riferimento")
    return dict(X=X, y=y, vin=gruppi, mmr=mmr_train, indici_originali=indici,
                sha_csv=impronta.hexdigest())
