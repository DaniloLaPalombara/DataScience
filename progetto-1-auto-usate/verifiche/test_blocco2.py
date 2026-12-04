"""Verifiche sintetiche senza dati di progetto e senza addestramento."""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modelli"))
import archivio
import cache_fold
from metriche import calcola_metriche


class TestBlocco2(unittest.TestCase):
    def test_interruzione_e_checkpoint(self):
        with tempfile.TemporaryDirectory() as nome:
            path = Path(nome) / "fold.npz"
            indici = np.array([3, 1])
            archivio.salva_npz(path, indici_val=indici, previsioni=np.array([1., 2.]))
            prima = path.read_bytes()
            with self.assertRaises(RuntimeError):
                with archivio.temporaneo(path) as tmp:
                    tmp.write_bytes(b"incompleto")
                    raise RuntimeError("interruzione simulata")
            self.assertEqual(prima, path.read_bytes())
            with self.assertRaises(ValueError):
                archivio.leggi_previsioni(path, indici[::-1])
            np.testing.assert_array_equal(archivio.leggi_previsioni(path, indici)["previsioni"], [1., 2.])

    def test_cache_ordine_e_valori(self):
        dati = dict(sha_csv="a", sha_training="b", ricetta="c", mmr=None)
        chiave = cache_fold.chiave(dati, [2, 1], [4, 3])
        self.assertNotEqual(chiave, cache_fold.chiave(dati, [2, 1], [3, 4]))
        m = csr_matrix(([0., 4., -1.], [2, 0, 1], [0, 2, 3]), shape=(2, 3))
        with tempfile.TemporaryDirectory() as nome:
            path = Path(nome) / "cache.npz"
            cache_fold.scrivi(path, chiave, {"AY": dict(train=m, val=m, tempo_preprocessing=1.)})
            with self.assertRaises(ValueError):
                cache_fold.leggi(path, "diversa", 2, 2, False)
            for parte in ("train", "val"):
                nuovo = cache_fold.leggi(path, chiave, 2, 2, False)["AY"][parte]
                for campo in ("data", "indptr", "indices"):
                    a, b = getattr(m, campo), getattr(nuovo, campo)
                    self.assertEqual(a.dtype, b.dtype)
                    self.assertEqual(a.tobytes(), b.tobytes())

    def test_metriche(self):
        m = calcola_metriche(np.array([2., 4.]), np.array([-1., 5.]))
        self.assertEqual(m["mae"], 2.)
        self.assertEqual(m["negative"], 1)
        self.assertEqual(m["errore_medio"], 1.)
        self.assertEqual(m["rmse"], np.sqrt(5.))


if __name__ == "__main__":
    unittest.main()
