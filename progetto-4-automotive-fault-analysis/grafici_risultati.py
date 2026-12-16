
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Salvataggio PNG anche senza interfaccia grafica.
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATI = ROOT / 'dati' / 'elaborati'
RIS = ROOT / 'risultati' / 'classificazione'
OUT = ROOT / 'risultati' / 'grafici'


def leggi(percorso):
    return pd.read_csv(percorso, sep=';', encoding='utf-8-sig', keep_default_na=False)


def salva(fig, nome):
    fig.tight_layout()
    fig.savefig(OUT / (nome + '.png'), dpi=200, bbox_inches='tight')
    plt.close(fig)
    print('Salvato:', OUT / (nome + '.png'))


def barre_metriche(df, etichette, titolo, nome, colonne=('accuracy', 'f1_macro'), legenda_esterna=False):
    """Confronta metriche su una scala percentuale comune."""
    # Metriche in [0, 1], visualizzate come percentuali sulla stessa scala.
    fig, ax = plt.subplots(figsize=(10, max(3.8, .65 * len(df) + 1.8)))
    y = list(range(len(df)))
    larghezza = .75 / len(colonne)
    for i, col in enumerate(colonne):
        pos = [v + (i-(len(colonne)-1)/2)*larghezza for v in y]
        b = ax.barh(pos, df[col].astype(float), height=larghezza, label={'accuracy':'Accuracy','f1_macro':'Macro F1','precision':'Precision','recall':'Recall','f1-score':'F1-score'}[col])
        ax.bar_label(b, labels=[f'{v:.1%}' for v in df[col].astype(float)], padding=3, fontsize=8)
    ax.set_yticks(y, etichette)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.07)
    ax.set_xticks([0,.2,.4,.6,.8,1], ['0%','20%','40%','60%','80%','100%'])
    ax.set_title(titolo)
    if legenda_esterna:
        ax.legend(loc='upper center', bbox_to_anchor=(.5,-.10), ncol=len(colonne))
    else:
        ax.legend(loc='lower right')
    ax.grid(axis='x', alpha=.2)
    ax.set_axisbelow(True)
    salva(fig, nome)


def main():
    """Genera le sette figure relative a dataset e classificazione."""
    from analisi_dataset import carica_dataset, seleziona_candidati, conteggi, CLASSI
    # Lettura dei risultati esistenti: non importiamo il classificatore.
    finale = leggi(DATI / 'dataset_preprocessing.csv')
    filtri = leggi(DATI / 'riepilogo_filtri.csv')
    ultimi = leggi(DATI / 'riepilogo_preprocessing_finale.csv')
    confronto = leggi(RIS / 'confronto_classificatori.csv')
    griglia = leggi(RIS / 'confronto_ottimizzazione.csv')
    ablazione = leggi(RIS / 'confronto_ablazione.csv')
    classe = leggi(RIS / 'metriche_test_per_classe.csv')
    matrice = leggi(RIS / 'matrice_test_finale.csv').set_index('vera')
    # Rileggiamo lo ZIP una sola volta per ricavare i conteggi iniziali effettivi.
    raw = carica_dataset()
    _, _, candidati = seleziona_candidati(raw)
    prima = conteggi(candidati)
    dopo = conteggi(finale)
    if int(dopo.sum()) != len(finale) or int(ultimi.iloc[-1]['Totale']) != len(finale):
        raise ValueError('Dataset e riepiloghi non coerenti.')
    if int(matrice.to_numpy().sum()) != int(finale['partizione'].eq('riservato').sum()):
        raise ValueError('Matrice di confusione e test non coerenti.')
    OUT.mkdir(parents=True, exist_ok=True)

    # Distribuzione delle classi: ogni quota usa il totale del proprio corpus.
    fig, ax = plt.subplots(figsize=(10,5.7))
    y = list(range(len(CLASSI)))
    for valori, offset, etichetta in [(prima,-.19,'Candidati (n='+str(len(candidati))+')'), (dopo,.19,'Finale (n='+str(len(finale))+')')]:
        quota = valori / valori.sum() * 100
        b = ax.barh([v+offset for v in y], quota, .36, label=etichetta)
        ax.bar_label(b, fmt='%.1f%%', padding=3, fontsize=8)
    ax.set_yticks(y, CLASSI)
    ax.invert_yaxis()
    ax.set_xlim(0, 42)
    ax.set_xlabel('Percentuale di documenti')
    ax.set_title('Distribuzione delle classi prima e dopo il preprocessing')
    ax.legend()
    ax.grid(axis='x',alpha=.2)
    ax.set_axisbelow(True)
    salva(fig,'distribuzione_classi')

    # Riduzione del corpus: si parte da segnalazioni univoche, non dai record.
    fasi = ['Candidati','Deduplicazione','Almeno 20 segmenti','Filtro B','Filtro B esteso','Varianti finali','Preprocessing finale']
    valori = [len(candidati), *filtri['Totale'].astype(int).tolist(), len(finale)]
    fig,ax = plt.subplots(figsize=(10,5))
    b = ax.barh(fasi,valori)
    ax.invert_yaxis()
    ax.set_xlim(0,max(valori)*1.23)
    ax.bar_label(b, labels=[f'{v:,}'.replace(',','.') for v in valori],padding=4)
    ax.set_xlabel('Segnalazioni')
    ax.set_title('Riduzione del dataset durante il preprocessing')
    salva(fig,'riduzione_dataset')

    # Confronto tra classificatori e griglia: esclusivamente sulla validazione.
    confronto = confronto.sort_values('f1_macro',ascending=False)
    etichette = [m if r=='Nessuna' else f'{m} · {r}' for m,r in zip(confronto.modello,confronto.rappresentazione)]
    barre_metriche(confronto,etichette,'Confronto iniziale dei classificatori – validazione','confronto_classificatori')
    top = griglia.sort_values(['f1_macro','accuracy'],ascending=False).head(6)
    etichette = [f'{m} | 1–{n} grammi | {p} | C={c:g}' for m,n,p,c in zip(top.modello,top.max_ngram,top.class_weight,top.C)]
    barre_metriche(top,etichette,'Sei migliori configurazioni per Macro F1 – validazione','ottimizzazione')

    # Ablazione lessicale: confronto tra i tre scenari sulla validazione.
    ablazione = ablazione.set_index('scenario').loc[['A_riferimento','B_sensibilita','C_riaddestramento']]
    barre_metriche(ablazione,['A – Riferimento','B – Mascheramento in validazione','C – Riaddestramento'],'Studio di ablazione – validazione','ablazione')

    # Matrice di confusione sul test: percentuali per classe reale e conteggi.
    matrice = matrice.loc[matrice.index,matrice.index].astype(int)
    quote = matrice.div(matrice.sum(axis=1),axis=0)*100
    fig,ax = plt.subplots(figsize=(11,8))
    im = ax.imshow(quote, vmin=0,vmax=100,cmap='Blues')
    ax.set_xticks(range(len(matrice)),matrice.columns,rotation=35,ha='right',fontsize=8)
    ax.set_yticks(range(len(matrice)),matrice.index,fontsize=8)
    for i in range(len(matrice)):
        for j in range(len(matrice)):
            ax.text(j,i,f'{matrice.iloc[i,j]}\n{quote.iloc[i,j]:.1f}%',ha='center',va='center',fontsize=8,color='white' if quote.iloc[i,j]>55 else 'black')
    ax.set_xlabel('Categoria predetta')
    ax.set_ylabel('Categoria reale')
    ax.set_title('Matrice di confusione – test finale')
    fig.colorbar(im,ax=ax,label='Percentuale per classe reale')
    salva(fig,'matrice_confusione_finale')

    # Prestazioni per categoria sul test: precision, recall e F1.
    classe = classe[classe['categoria'].isin(CLASSI)].sort_values('f1-score',ascending=False)
    barre_metriche(classe,classe.categoria.tolist(),'Prestazioni per categoria – test finale','metriche_per_classe',('precision','recall','f1-score'))
    print('Grafici completati. Nessun dataset o modello modificato.')


def grafici_ie():
    """Produce soltanto figure aggregate IE, senza richiamare l'estrattore."""
    ris = ROOT / 'risultati' / 'estrazione'
    finale = pd.read_csv(ris / 'metriche_ie_finale.csv', sep=';', encoding='utf-8-sig').set_index('campo')
    pilota = pd.read_csv(ris / 'metriche_ie_pilota.csv', sep=';', encoding='utf-8-sig').set_index('campo')
    sintomi = pd.read_csv(ris / 'metriche_ie_finale_per_sintomo.csv', sep=';', encoding='utf-8-sig')
    campi = ['velocita', 'chilometraggio', 'sintomi', 'richiamo_amministrativo', 'MICRO']
    nomi = ['Velocità', 'Chilometraggio', 'Sintomi', 'Richiamo amministrativo', 'Micro complessivo']
    finale = finale.loc[campi]
    # Controlli di coerenza dei conteggi, prima di produrre i grafici.
    if not (finale['TP'] + finale['FN']).eq(finale['supporto']).all():
        raise ValueError('Supporti IE incoerenti.')
    if not finale.iloc[:-1][['TP','FP','FN']].sum().eq(finale.loc['MICRO',['TP','FP','FN']]).all():
        raise ValueError('Totale micro incoerente.')
    if len(sintomi) != 13 or sintomi['sintomo'].duplicated().any() or not sintomi[['TP','FP','FN']].sum().eq(finale.loc['sintomi',['TP','FP','FN']]).all():
        raise ValueError('Metriche sintomi incoerenti.')
    OUT.mkdir(parents=True, exist_ok=True)
    # Metriche di IE per campo: il supporto indica i valori annotati nel gold.
    barre_metriche(finale.rename(columns={'f1':'f1-score'}), [f'{n} (n={s})' for n,s in zip(nomi,finale.supporto)], 'Information Extraction – test finale (80 testi)', 'ie_metriche_finali', ('precision','recall','f1-score'), legenda_esterna=True)
    # F1 per sintomo: mostriamo il supporto per rendere visibili i casi rari.
    s = sintomi.sort_values(['f1','supporto'], ascending=False)
    fig,ax = plt.subplots(figsize=(11,8))
    b = ax.barh(range(len(s)),s.f1)
    ax.set_yticks(range(len(s)),[f'{n.replace("_"," ").title()} (n={t})' for n,t in zip(s.sintomo,s.supporto)], fontsize=9)
    ax.bar_label(b,labels=[f'{v:.1%}' for v in s.f1],padding=4,fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0,1.12)
    ax.set_xticks([0,.2,.4,.6,.8,1],['0%','20%','40%','60%','80%','100%'])
    ax.grid(axis='x',alpha=.2)
    ax.set_axisbelow(True)
    ax.set_title('Information Extraction – F1 per sintomo (test finale)')
    salva(fig,'ie_f1_per_sintomo')
    fig,ax = plt.subplots(figsize=(9,4.8))
    x = range(3)
    cols=['precision','recall','f1']
    for i,(r,label) in enumerate([(pilota.loc['MICRO'],'Pilota (40 testi; sviluppo regole)'),(finale.loc['MICRO'],'Test finale (80 testi)')]):
        b=ax.bar([j+(i-.5)*.34 for j in x],r[cols].astype(float),width=.34,label=label)
        ax.bar_label(b,labels=[f'{v:.1%}' for v in r[cols]],padding=3,fontsize=9)
    ax.set_xticks(list(x),['Precision','Recall','Micro F1'])
    ax.set_ylim(0,1.22)
    ax.set_yticks([0,.2,.4,.6,.8,1],['0%','20%','40%','60%','80%','100%'])
    ax.legend(loc='upper right',fontsize=8)
    ax.grid(axis='y',alpha=.2)
    ax.set_axisbelow(True)
    ax.set_title('Confronto descrittivo: pilota e test finale')
    salva(fig,'ie_confronto_pilota_test')
    # FP e FN contano valori estratti.
    fig,ax=plt.subplots(figsize=(9,4.7))
    for i,col in enumerate(['FP','FN']):
        b=ax.barh([j+(i-.5)*.34 for j in range(4)],finale.iloc[:-1][col],height=.34,label=col)
        ax.bar_label(b,padding=3)
    ax.set_yticks(range(4),nomi[:-1])
    ax.invert_yaxis()
    ax.set_xlim(0,max(finale.iloc[:-1].FN)*1.20)
    ax.set_xlabel('Valori estratti erroneamente o mancanti')
    ax.set_title('Information Extraction – errori per campo')
    ax.legend()
    ax.grid(axis='x',alpha=.2)
    ax.set_axisbelow(True)
    salva(fig,'ie_errori_per_campo')
    print('Grafici IE completati. Nessun dato, gold, modello o regola modificati.')


def grafico_congiunto():
    """Associa i sintomi già estratti alle categorie NHTSA di riferimento.

    Nessun classificatore o estrattore eseguito; nessun testo riservato letto.
    I denominatori includono anche i documenti senza sintomi riconosciuti.
    """
    from information_extraction import SINTOMI  # Solo lo schema congelato.
    codici = list(SINTOMI)
    ris = ROOT / 'risultati' / 'estrazione'
    # Leggiamo solo ID, categoria e partizione: mai testi o evidenze.
    corpus = pd.read_csv(DATI / 'dataset_preprocessing.csv', sep=';',
                         encoding='utf-8-sig', dtype=str, keep_default_na=False,
                         usecols=['ODINO', 'COMPDESC', 'partizione'])
    sviluppo = corpus.loc[corpus.partizione.eq('sviluppo'), ['ODINO', 'COMPDESC']]
    estr = pd.read_csv(DATI / 'ie_estrazioni_sviluppo.csv', sep=';',
                       encoding='utf-8-sig', dtype=str, keep_default_na=False,
                       usecols=['ODINO', 'COMPDESC', 'sintomi'])
    if (len(corpus) != 17603 or not corpus.ODINO.is_unique
            or len(sviluppo) != 13974 or sviluppo.COMPDESC.nunique() != 8
            or len(estr) != len(sviluppo) or not estr.ODINO.is_unique
            or not estr.set_index('ODINO').COMPDESC.sort_index().equals(
                sviluppo.set_index('ODINO').COMPDESC.sort_index())):
        raise ValueError('Estrazioni non corrispondenti al corpus di sviluppo.')
    # Insiemi: un sintomo ripetuto nello stesso documento vale una sola volta.
    insiemi = estr.sintomi.map(lambda x: {v.strip() for v in x.split('|') if v.strip()})
    if not insiemi.map(lambda x: x <= set(codici)).all():
        raise ValueError('Codice sintomo non previsto dal template congelato.')
    totali = estr.groupby('COMPDESC').size().sort_index()
    binaria = pd.DataFrame({c: insiemi.map(lambda x: c in x) for c in codici})
    conteggi = binaria.groupby(estr.COMPDESC).sum().reindex(totali.index).astype(int)
    # Controllo indipendente rispetto al riepilogo di copertura salvato.
    cop = leggi(ris / 'copertura_ie_sviluppo.csv').set_index('COMPDESC')
    presenti = binaria.any(axis=1).groupby(estr.COMPDESC).sum().reindex(totali.index)
    if (not cop.loc[totali.index, 'totale'].astype(int).equals(totali)
            or not cop.loc[totali.index, 'sintomi'].astype(int).equals(presenti.astype(int))):
        raise ValueError('Copertura per categoria non coerente con le estrazioni.')
    quote = conteggi.div(totali, axis=0) * 100
    # CSV aggregati, privi di ID, testi e frammenti, per riproducibilità.
    ris.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    conteggi.assign(totale_documenti=totali).to_csv(
        ris / 'sintomi_per_categoria_conteggi.csv', sep=';', encoding='utf-8-sig')
    quote.assign(totale_documenti=totali).to_csv(
        ris / 'sintomi_per_categoria_percentuali.csv', sep=';', encoding='utf-8-sig', float_format='%.4f')
    # Percentuali entro classe, non conteggi assoluti: le categorie hanno
    # numerosità diverse. Le quote non sono stime della prevalenza dei guasti.
    fig, ax = plt.subplots(figsize=(13, 6.6))
    massimo = max(1, float(quote.to_numpy().max()))
    im = ax.imshow(quote, cmap='Blues', vmin=0, vmax=massimo, aspect='auto')
    ax.set_xticks(range(len(codici)), [c.replace('_', ' ').title() for c in codici],
                  rotation=42, ha='right', fontsize=9)
    ax.set_yticks(range(len(totali)), [f'{c} (n={n})' for c,n in totali.items()], fontsize=9)
    for i in range(len(totali)):
        for j in range(len(codici)):
            q = quote.iloc[i,j]
            ax.text(j, i, f'{q:.1f}%' if q == 0 or q >= .05 else '<0.1%',
                    ha='center', va='center', fontsize=8,
                    color='white' if q > massimo*.57 else 'black')
    ax.set_title('Sintomi estratti per categoria NHTSA – sviluppo (13.974 descrizioni)')
    ax.set_xlabel('Concetti riconosciuti automaticamente (multi-label)')
    ax.set_ylabel('Categoria di riferimento COMPDESC')
    fig.colorbar(im, ax=ax, label='% dei documenti della categoria', shrink=.85)
    fig.text(.5, .012, 'Frequenze riconosciute, non prevalenza dei guasti. Ogni testo può contenere più sintomi.',
             ha='center', fontsize=9)
    fig.tight_layout(rect=(0,.045,1,1))
    fig.savefig(OUT / 'ie_sintomi_per_categoria.png', dpi=200, bbox_inches='tight')
    plt.close(fig)
    print('Salvato:', OUT / 'ie_sintomi_per_categoria.png')
    print('\n=== CONTEGGI PER CATEGORIA (sviluppo) ===')
    print(conteggi.assign(totale_documenti=totali).to_string())
    print('\n=== PERCENTUALI PER CATEGORIA (sviluppo) ===')
    print(quote.to_string(float_format=lambda x: f'{x:.2f}'))
    print('\nTotali per sintomo:', conteggi.sum().to_dict())
    print('Nessuna estrazione o classificazione ripetuta; dati e metriche invariati.')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Grafici dei risultati già calcolati')
    gruppo = parser.add_mutually_exclusive_group()
    gruppo.add_argument('--ie', action='store_true', help='Genera soltanto i quattro grafici IE')
    gruppo.add_argument('--congiunta', action='store_true', help='Heatmap e CSV aggregati dei sintomi per categoria')
    args = parser.parse_args()
    if args.ie:
        grafici_ie()
    elif args.congiunta:
        grafico_congiunto()
    else:
        main()

