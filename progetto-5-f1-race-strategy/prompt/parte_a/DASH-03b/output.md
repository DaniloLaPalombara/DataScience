# **Formula 1 Analytics — Aggiornamento 3.1**

Ho implementato entrambe le modifiche richieste, mantenendo invariato il resto dell'applicazione.

## **1. Download del file modificato**

**dashboard_piloti.py**

File Python completo, commentato in italiano.

Scarica il file aggiornato⁠

È sufficiente sostituire questo unico file nella cartella `parte_a_dashboard/`.

Non è necessario modificare `dashboard_scuderie.py`, poiché utilizza già le funzioni condivise `selezioni()` e `confronti()` contenute in `dashboard_piloti.py`. Entrambe le dashboard beneficiano quindi automaticamente dell'aggiornamento.

## **2. Inclusione automatica nei confronti**

Ho modificato la funzione `selezioni()` affinché il soggetto del profilo individuale venga sempre incluso nei grafici comparativi, senza duplicazioni.

Puoi provare il nuovo comportamento nella seguente simulazione.

PilotiScuderie

Profilo individualeOliver Bearman

Piloti aggiuntivi da confrontare

Oliver Bearman

Max Verstappen

Lando Norris

Charles Leclerc

Lewis Hamilton

Oscar Piastri

Soggetti inclusi nei grafici (4)

Oliver Bearman

Incluso automaticamente

Max Verstappen

Lando Norris

Charles Leclerc

La modifica si applica a tutti i grafici comparativi, compresi l'andamento cumulativo, la distribuzione dei punti e il confronto partenza-arrivo.

L'istruzione utilizzata per garantire l'assenza di duplicazioni è:

```
# Include sempre il profilo ed elimina eventuali duplicati.confronto = list(dict.fromkeys([profilo, *aggiuntivi]))
```

La classifica generale rimane indipendente dalle selezioni.

## **3. Nuova palette GP e Sprint**

**Gran Premio**\
`#A78BFA`

Viola

**Sprint**\
`#FBBF24`

Giallo ambra

La nuova palette viene applicata esclusivamente al grafico di distribuzione dei punti GP e Sprint di entrambe le dashboard.

```
color_discrete_map={    'GP': '#A78BFA',    'SPRINT': '#FBBF24'}
```

Tutti i colori identificativi delle scuderie rimangono invariati.

## **4. Verifiche effettuate**

Casi testati

# **24**

Grafici serializzati

# **80**

Funzioni modificate

# **2**

Compilazione del file Python

Inclusione automatica del profilo

Eliminazione delle duplicazioni

Cambio del profilo individuale

Selezione multipla vuota

Rimozione delle selezioni non più valide dopo un filtro

Funzionamento con entrambe le dashboard

Funzionamento con filtri GP e Sprint

Applicazione della nuova palette

Classifiche generali invariate nei test

Costruzione e serializzazione dei grafici Plotly

Controllo che soltanto due funzioni siano state modificate

**Limitazioni:** i test dei selettori sono stati effettuati simulando le funzioni Streamlit e utilizzando i CSV reali. Non ho eseguito l'interfaccia nel browser; il comportamento effettivo dei widget e la resa visiva dei nuovi colori richiedono quindi una verifica sul tuo computer.

Non sono stati modificati `gestione_dati.py`, i CSV, le formule dei KPI, il tema, la navigazione, le dipendenze o il sistema di gestione delle immagini.

Dopo aver sostituito il file, avvia normalmente l'applicazione:

```
python -m streamlit run parte_a_dashboard/app.py
```

Non è necessario reinstallare alcuna libreria.
