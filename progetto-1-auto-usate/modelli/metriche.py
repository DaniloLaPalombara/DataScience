"""Metriche condivise. Il residuo è osservato meno previsto."""
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def metriche_base(y_reale, y_previsto):
    """Calcola MAE, RMSE e coefficiente R²."""

    # Errore assoluto medio, espresso in USD.
    mae = mean_absolute_error(
        y_reale,
        y_previsto
    )

    # Radice dell'errore quadratico medio.
    # Penalizza maggiormente gli errori elevati.
    rmse = np.sqrt(
        mean_squared_error(
            y_reale,
            y_previsto
        )
    )

    # Coefficiente di determinazione.
    # Misura la capacità del modello di spiegare
    # la variabilità del prezzo di vendita.
    r2 = r2_score(
        y_reale,
        y_previsto
    )

    return {
        "mae": mae,
        "rmse": rmse,
        "r2": r2
    }

def calcola_metriche(y_reale, y_previsto):
    """Calcola le principali metriche di regressione."""

    # Verifica la corrispondenza delle dimensioni.
    assert y_reale.shape == y_previsto.shape

    # Controlla la validita' numerica delle previsioni.
    assert np.isfinite(y_reale).all()
    assert np.isfinite(y_previsto).all()

    # Calcola gli scostamenti con segno.
    # Valori positivi indicano sottostime.
    residui = y_reale - y_previsto

    # Calcola gli errori assoluti.
    errori_assoluti = np.abs(residui)

    return {

        **{nome: float(valore) for nome, valore in metriche_base(y_reale, y_previsto).items()},
        # Numero di previsioni economicamente
        # non plausibili.
        "negative": int(
            (y_previsto < 0).sum()
        ),

        # Errore medio con segno.
        "errore_medio": float(
            residui.mean()
        ),

        # Errore mediano con segno.
        "errore_mediano": float(
            np.median(residui)
        ),

        # Percentuali di previsioni comprese
        # entro determinate soglie di errore.
        "entro_500": float(
            (errori_assoluti <= 500).mean()
            * 100
        ),

        "entro_1000": float(
            (errori_assoluti <= 1000).mean()
            * 100
        ),

        "entro_2000": float(
            (errori_assoluti <= 2000).mean()
            * 100
        ),

        "entro_5000": float(
            (errori_assoluti <= 5000).mean()
            * 100
        )
    }
