"""Configurazioni iniziali e finali dei cinque regressori.
Parametri selezionati nella fase di sviluppo, congelati prima del test finale.
"""
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor

NOMI = {'lineare': 'Linear Regression', 'ridge': 'Ridge', 'albero': 'Decision Tree',
        'forest': 'Random Forest', 'gb': 'Gradient Boosting'}


def crea_modello(nome, configurazione, ottimizzato=True):
    """Costruisce un nuovo modello, senza apprendere alcun parametro dai dati."""
    if configurazione not in ('AY', 'BO'):
        raise ValueError('Configurazione sconosciuta')
    ay = configurazione == 'AY'
    if nome == 'lineare':
        return LinearRegression(tol=1e-6)
    if nome == 'ridge':
        alpha = (.01 if ay else 100) if ottimizzato else 1.
        return Ridge(alpha=alpha, solver='lsqr', tol=1e-6, max_iter=10000, fit_intercept=True)
    if nome == 'albero':
        profondita, foglia = (None, 5) if ay else (10, 20)
        if not ottimizzato:
            profondita, foglia = 20, 10
        return DecisionTreeRegressor(criterion='squared_error', splitter='best',
            max_depth=profondita, min_samples_leaf=foglia, min_samples_split=2*foglia,
            max_features=None, ccp_alpha=0., random_state=42)
    if nome == 'forest':
        profondita, foglia, feature, campioni = (None, 5, .5, 1.) if ay else (15, 10, .5, .8)
        if not ottimizzato:
            profondita, foglia, feature, campioni = 20, 10, .3, .8
        return RandomForestRegressor(n_estimators=50, criterion='squared_error',
            max_depth=profondita, min_samples_leaf=foglia, min_samples_split=2*foglia,
            max_features=feature, max_samples=campioni, bootstrap=True, n_jobs=4,
            random_state=42, oob_score=False, warm_start=ottimizzato)
    if nome == 'gb':
        alberi, profondita, foglia, feature, campioni = (250,20,5,.5,1.) if ay else (150,12,10,.5,.5)
        if not ottimizzato:
            alberi, profondita, foglia, feature, campioni = 50,4,10,.3,.5
        return GradientBoostingRegressor(loss='squared_error', learning_rate=.1,
            n_estimators=alberi, max_depth=profondita, min_samples_leaf=foglia,
            min_samples_split=2*foglia, max_features=feature, subsample=campioni,
            random_state=42, n_iter_no_change=None, verbose=1, warm_start=ottimizzato)
    raise ValueError(f'Modello sconosciuto: {nome}')
