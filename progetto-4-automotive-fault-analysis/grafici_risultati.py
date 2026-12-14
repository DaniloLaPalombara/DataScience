"""Grafici riproducibili di analisi e classificazione; nessun addestramento."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Salvataggio PNG anche senza interfaccia grafica.
import matplotlib.pyplot as plt
from analisi_dataset import carica_dataset, seleziona_candidati, conteggi, CLASSI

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


def barre_metriche(df, etichette, titolo, nome, colonne=('accuracy', 'f1_macro')):
    # Tutte le metriche sono proporzioni; asse comune da 0 a 1.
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
    ax.legend(loc='lower right')
    ax.grid(axis='x', alpha=.2)
    ax.set_axisbelow(True)
    salva(fig, nome)


def main():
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

    # 1. Distribuzione delle otto classi, percentuali su denominatori distinti.
    fig, ax = plt.subplots(figsize=(10,5.7))
    y = list(range(len(CLASSI)))
    for valori, offset, etichetta in [(prima,-.19,'Candidati (n='+str(len(candidati))+')'), (dopo,.19,'Finale (n='+str(len(finale))+')')]:
        quota = valori / valori.sum() * 100
        b = ax.barh([v+offset for v in y], quota, .36, label=etichetta)
        ax.bar_label(b, fmt='%.1f%%', padding=3, fontsize=8)
    ax.set_yticks(y, CLASSI); ax.invert_yaxis(); ax.set_xlim(0, 42)
    ax.set_xlabel('Percentuale di documenti'); ax.set_title('Distribuzione delle classi prima e dopo il preprocessing')
    ax.legend(); ax.grid(axis='x',alpha=.2); ax.set_axisbelow(True)
    salva(fig,'distribuzione_classi')

    # 2. Riduzione del corpus, partendo da segnalazioni univoche (non record grezzi).
    fasi = ['Candidati','Deduplicazione','Almeno 20 segmenti','Filtro B','Filtro B esteso','Varianti finali','Preprocessing finale']
    valori = [len(candidati), *filtri['Totale'].astype(int).tolist(), len(finale)]
    fig,ax = plt.subplots(figsize=(10,5))
    b = ax.barh(fasi,valori); ax.invert_yaxis(); ax.set_xlim(0,max(valori)*1.23)
    ax.bar_label(b, labels=[f'{v:,}'.replace(',','.') for v in valori],padding=4)
    ax.set_xlabel('Segnalazioni'); ax.set_title('Riduzione del dataset durante il preprocessing')
    salva(fig,'riduzione_dataset')

    # 3–4. Confronti esclusivamente sulla validazione, senza risultati del test.
    confronto = confronto.sort_values('f1_macro',ascending=False)
    etichette = [m if r=='Nessuna' else f'{m} · {r}' for m,r in zip(confronto.modello,confronto.rappresentazione)]
    barre_metriche(confronto,etichette,'Confronto iniziale dei classificatori – validazione','confronto_classificatori')
    top = griglia.sort_values(['f1_macro','accuracy'],ascending=False).head(6)
    etichette = [f'{m} | 1–{n} grammi | {p} | C={c:g}' for m,n,p,c in zip(top.modello,top.max_ngram,top.class_weight,top.C)]
    barre_metriche(top,etichette,'Sei migliori configurazioni per Macro F1 – validazione','ottimizzazione')

    # 5. Ablazione lessicale: nessun risultato del test mescolato alla validazione.
    ablazione = ablazione.set_index('scenario').loc[['A_riferimento','B_sensibilita','C_riaddestramento']]
    barre_metriche(ablazione,['A – Riferimento','B – Mascheramento in validazione','C – Riaddestramento'],'Studio di ablazione – validazione','ablazione')

    # 6. Matrice normalizzata per classe reale, con conteggi in ogni cella.
    matrice = matrice.loc[matrice.index,matrice.index].astype(int)
    quote = matrice.div(matrice.sum(axis=1),axis=0)*100
    fig,ax = plt.subplots(figsize=(11,8))
    im = ax.imshow(quote, vmin=0,vmax=100,cmap='Blues')
    ax.set_xticks(range(len(matrice)),matrice.columns,rotation=35,ha='right',fontsize=8)
    ax.set_yticks(range(len(matrice)),matrice.index,fontsize=8)
    for i in range(len(matrice)):
        for j in range(len(matrice)):
            ax.text(j,i,f'{matrice.iloc[i,j]}\n{quote.iloc[i,j]:.1f}%',ha='center',va='center',fontsize=8,color='white' if quote.iloc[i,j]>55 else 'black')
    ax.set_xlabel('Categoria predetta'); ax.set_ylabel('Categoria reale'); ax.set_title('Matrice di confusione – test finale')
    fig.colorbar(im,ax=ax,label='Percentuale per classe reale')
    salva(fig,'matrice_confusione_finale')

    # 7. Precision, recall e F1 delle singole categorie sul test.
    classe = classe[classe['categoria'].isin(CLASSI)].sort_values('f1-score',ascending=False)
    barre_metriche(classe,classe.categoria.tolist(),'Prestazioni per categoria – test finale','metriche_per_classe',('precision','recall','f1-score'))
    print('Grafici completati. Nessun dataset o modello modificato.')


if __name__ == '__main__':
    main()
