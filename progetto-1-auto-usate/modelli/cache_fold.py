"""Cache NPZ senza pickle delle quattro matrici sparse e dello scaler MMR."""
import hashlib
import json
import numpy as np
from scipy.sparse import csr_matrix
from sklearn.preprocessing import StandardScaler

from archivio import salva_npz


def impronta(indici):
    return hashlib.sha256(np.asarray(indici, dtype="<i8").tobytes()).hexdigest()


def chiave(dati, train, val):
    informazioni = [1, dati["sha_csv"], dati["sha_training"], dati["ricetta"],
                    impronta(train), impronta(val), dati["mmr"] is not None]
    return hashlib.sha256(json.dumps(informazioni, sort_keys=True).encode()).hexdigest()


def scrivi(path, key, matrici):
    array = {"chiave": key}
    for nome, valori in matrici.items():
        for parte in ("train", "val"):
            matrice = valori[parte]
            for campo in ("data", "indices", "indptr", "shape"):
                array[f"{nome}_{parte}_{campo}"] = getattr(matrice, campo)
        array[nome+"_tempo"] = valori["tempo_preprocessing"]
        if nome == "BO":
            array["tempo_mmr"] = valori["tempo_aggiunta_mmr"]
            for campo in ("mean_", "scale_", "var_", "n_samples_seen_", "n_features_in_"):
                array[campo] = getattr(valori["scaler_mmr"], campo)
    salva_npz(path, **array)


def leggi(path, key, ntrain, nval, con_mmr):
    risultato = {}
    with np.load(path, allow_pickle=False) as file:
        if file["chiave"].item() != key:
            raise ValueError(f"Chiave cache errata in {path}")
        for nome in (("AY", "BO") if con_mmr else ("AY",)):
            valori = {}
            for parte, righe in (("train", ntrain), ("val", nval)):
                p = f"{nome}_{parte}_"
                shape = tuple(file[p+"shape"])
                if shape[0] != righe:
                    raise ValueError("Dimensione della cache incompatibile")
                m = csr_matrix((file[p+"data"], file[p+"indices"], file[p+"indptr"]), shape=shape)
                m.check_format(full_check=True)
                valori[parte] = m
            valori["numero_feature"] = valori["train"].shape[1]
            if valori["val"].shape[1] != valori["numero_feature"]:
                raise ValueError("Colonne diverse in training e validazione")
            valori["tempo_preprocessing"] = float(file[nome+"_tempo"])
            if nome == "BO":
                scaler = StandardScaler()
                for campo in ("mean_", "scale_", "var_"):
                    setattr(scaler, campo, file[campo])
                scaler.n_samples_seen_ = file["n_samples_seen_"][()]
                scaler.n_features_in_ = int(file["n_features_in_"])
                valori.update(scaler_mmr=scaler, tempo_aggiunta_mmr=float(file["tempo_mmr"]))
            risultato[nome] = valori
    return risultato
