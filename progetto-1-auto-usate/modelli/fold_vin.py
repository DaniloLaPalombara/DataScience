"""Protocollo di validazione condiviso dal feature engineering e dai regressori."""
from sklearn.model_selection import GroupKFold

NUMERO_FOLD = 5


def fold_vin(X, y, vin):
    return GroupKFold(n_splits=NUMERO_FOLD).split(X, y, groups=vin)
