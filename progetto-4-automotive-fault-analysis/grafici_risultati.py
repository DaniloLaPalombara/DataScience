"""Visualizzazioni dei risultati aggregati già calcolati.

Non accede ai testi, non riaddestra il classificatore e non esegue
l'estrattore. Le due tabelle in risultati/dataset derivano dai conteggi
del preprocessing definitivo; le altre tabelle sono gli output dei task.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Salvataggio anche senza interfaccia grafica.
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FixedLocator, FuncFormatter, MaxNLocator

ROOT = Path(__file__).resolve().parent
RIS = ROOT / 'risultati'
CLASS = RIS / 'classificazione'
IE = RIS / 'estrazione'
DATA = RIS / 'dataset'
OUT = RIS / 'grafici'

# Palette e tipografia uniformi per le figure della relazione.
NAVY = '#24374B'
TEAL = '#087F8C'
TEAL_LIGHT = '#8EC4CC'
ORANGE = '#D97735'
BLUE = '#4F79A6'
GRAY = '#607184'
GRID = '#E5E9ED'
CMAP = LinearSegmentedColormap.from_list('petrolio', ['#F5F9FA', '#A9D6DB', '#087F8C', '#07505D'])
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': NAVY,
    'axes.labelcolor': GRAY, 'axes.edgecolor': '#D1D8DF',
    'xtick.color': GRAY, 'ytick.color': NAVY, 'axes.spines.top': False,
    'axes.spines.right': False, 'axes.spines.left': False,
    'axes.linewidth': 0.8, 'axes.axisbelow': True, 'legend.frameon': False,
    'figure.facecolor': 'white', 'axes.facecolor': 'white',
    'savefig.facecolor': 'white', 'xtick.major.size': 0, 'ytick.major.size': 0,
})

NOMI_CLASSI = {
    'AIR BAGS': 'AIR BAGS', 'ELECTRICAL SYSTEM': 'ELECTRICAL SYSTEM',
    'ENGINE': 'ENGINE', 'FUEL/PROPULSION SYSTEM': 'FUEL/PROPULSION\nSYSTEM',
    'POWER TRAIN': 'POWER TRAIN', 'SERVICE BRAKES': 'SERVICE BRAKES',
    'STEERING': 'STEERING', 'SUSPENSION': 'SUSPENSION'
}
NOMI_CAMPI = ['Velocità', 'Chilometraggio', 'Sintomi', 'Richiamo amministrativo', 'Micro complessivo']
CAMPI = ['velocita', 'chilometraggio', 'sintomi', 'richiamo_amministrativo', 'MICRO']


def leggi(percorso):
    return pd.read_csv(percorso, sep=';', encoding='utf-8-sig')


def intero(v):
    return f'{int(v):,}'.replace(',', '.')


def dec(v, n=1):
    return f'{v:.{n}f}'.replace('.', ',')


def pct(v, n=1):
    return dec(v * 100, n) + '%'


def categoria(v):
    return NOMI_CLASSI.get(v, v)


def sintomo(v):
    return v.replace('_', ' ').capitalize()


def tela(titolo, sottotitolo, nota='', *, larghezza=9.4, altezza=4.8,
         sinistra=.27, destra=.96, alto=.79, basso=.16):
    fig, ax = plt.subplots(figsize=(larghezza, altezza))
    fig.subplots_adjust(left=sinistra, right=destra, top=alto, bottom=basso)
    fig.text(.035, .96, titolo, ha='left', va='top', fontsize=15, color=NAVY, weight='bold')
    fig.text(.035, .905, sottotitolo, ha='left', va='top', fontsize=9.5, color=GRAY)
    if nota:
        fig.text(.035, .034, nota, ha='left', va='bottom', fontsize=8.5, color=GRAY)
    return fig, ax


def salva(fig, nome):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f'{nome}.png', dpi=300)
    plt.close(fig)
    print(f'Salvato: {OUT / (nome + ".png")}')


def griglia(ax, asse='x'):
    ax.grid(axis=asse, color=GRID, linewidth=.75)


def scala_percentuale(ax, asse='x', massimo=1.12):
    valori = np.arange(0, 1.01, .2)
    if asse == 'x':
        ax.set_xlim(0, massimo)
        ax.xaxis.set_major_locator(FixedLocator(valori))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: pct(x, 0)))
    else:
        ax.set_ylim(0, massimo)
        ax.yaxis.set_major_locator(FixedLocator(valori))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: pct(x, 0)))


def gruppi_percentuali(df, etichette, serie, titolo, sotto, nota, nome,
                       *, altezza=5.0, sinistra=.32):
    """Barre affiancate con asse completo e colori coerenti tra grafici."""
    if not ((df[[c for c, _, _ in serie]] >= 0) &
            (df[[c for c, _, _ in serie]] <= 1)).all().all():
        raise ValueError(f'Metriche non valide in {nome}.')
    fig, ax = tela(titolo, sotto, nota, altezza=altezza, sinistra=sinistra)
    y = np.arange(len(df))
    h = .72 / len(serie)
    for i, (col, nome_serie, colore) in enumerate(serie):
        b = ax.barh(y+(i-(len(serie)-1)/2)*h, df[col].astype(float),
                    height=h*.9, color=colore, label=nome_serie)
        ax.bar_label(b, labels=[pct(v) for v in df[col]], padding=3,
                     fontsize=9, color=NAVY)
    ax.set_yticks(y, etichette)
    ax.invert_yaxis()
    scala_percentuale(ax)
    griglia(ax)
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.01), ncol=len(serie),
              fontsize=9, borderaxespad=0, handlelength=1.5)
    salva(fig, nome)


def grafici_dataset():
    dist = leggi(DATA / 'distribuzione_classi.csv').set_index('categoria')
    fasi = leggi(DATA / 'riduzione_dataset.csv')
    classe = leggi(CLASS / 'metriche_test_per_classe.csv').set_index('categoria')
    cop = leggi(IE / 'copertura_ie_sviluppo.csv').set_index('COMPDESC')
    # Controllo dei conteggi storici contro i risultati dei due task.
    if (dist.candidati.sum() != fasi.totale.iloc[0] or
            dist[['sviluppo', 'riservato']].sum().sum() != fasi.totale.iloc[-1] or
            not np.array_equal(dist.riservato, classe.loc[dist.index, 'support']) or
            not np.array_equal(dist.sviluppo, cop.loc[dist.index, 'totale']) or
            not fasi.totale.is_monotonic_decreasing):
        raise ValueError('Riepiloghi del dataset incoerenti con i risultati.')
    dist['finale'] = dist.sviluppo + dist.riservato
    dist = dist.sort_values('finale', ascending=False)
    n1, n2 = dist.candidati.sum(), dist.finale.sum()
    fig, ax = tela('Distribuzione delle categorie prima e dopo il preprocessing',
                   f'Candidati: {intero(n1)}  |  Dataset finale: {intero(n2)}',
                   'Le percentuali sono calcolate sul totale di ciascun insieme.',
                   altezza=5.6, sinistra=.31)
    for i,(col,n,label,color) in enumerate([
        ('candidati',n1,'Prima del preprocessing',TEAL_LIGHT),
        ('finale',n2,'Dopo il preprocessing',TEAL)]):
        b = ax.barh(np.arange(len(dist))+(i-.5)*.34, dist[col]/n, .30,
                    color=color, label=label)
        ax.bar_label(b, labels=[pct(v) for v in dist[col]/n], padding=3, fontsize=9)
    ax.set_yticks(np.arange(len(dist)), [categoria(c) for c in dist.index])
    ax.invert_yaxis()
    ax.set_xlim(0,.39)
    ax.xaxis.set_major_locator(FixedLocator(np.arange(0,.36,.05)))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:pct(x,0)))
    griglia(ax)
    ax.legend(loc='lower left', bbox_to_anchor=(0,1.01), ncol=2, fontsize=9)
    salva(fig,'distribuzione_classi')

    fig, ax = tela('Riduzione delle segnalazioni durante il preprocessing',
                   f'Dalle {intero(n1)} candidate alle {intero(n2)} descrizioni finali',
                   'Percentuali a destra: quota conservata rispetto alle segnalazioni candidate.',
                   altezza=5.0, sinistra=.27)
    valori = fasi.totale.to_numpy()
    colori = [TEAL_LIGHT]*(len(valori)-1)+[TEAL]
    barre = ax.barh(np.arange(len(valori)), valori, color=colori, height=.60)
    ax.bar_label(barre, labels=[f'{intero(v)}  ({pct(v/valori[0])})' for v in valori],
                 padding=4, fontsize=9)
    ax.set_yticks(range(len(valori)), fasi.fase)
    ax.invert_yaxis()
    ax.set_xlim(0,valori[0]*1.36)
    ax.xaxis.set_major_locator(MaxNLocator(6, integer=True))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:intero(x)))
    ax.set_xlabel('Numero di segnalazioni')
    griglia(ax)
    salva(fig,'riduzione_dataset')


def grafici_classificazione():
    grafici_dataset()
    confronto = leggi(CLASS/'confronto_classificatori.csv').sort_values('f1_macro',ascending=False)
    serie = [('accuracy','Accuracy',BLUE),('f1_macro','Macro F1',TEAL)]
    etichette = [m if r=='Nessuna' else f'{m} · {r}' for m,r in zip(confronto.modello,confronto.rappresentazione)]
    gruppi_percentuali(confronto,etichette,serie,'Confronto iniziale dei classificatori',
        'Validazione · 2.795 descrizioni · BoW e TF-IDF',
        'Configurazioni ordinate per Macro F1; la baseline assegna la classe maggioritaria.',
        'confronto_classificatori',altezza=5.4)
    griglia_modelli = leggi(CLASS/'confronto_ottimizzazione.csv')
    top = griglia_modelli.sort_values(['f1_macro','accuracy'],ascending=False).head(6)
    etichette = [f'{m}\n{("Uni+bigrammi" if n==2 else "Unigrammi")} · {("balanced" if p=="balanced" else "senza pesi")} · C={c:g}'
                 for m,n,p,c in zip(top.modello,top.max_ngram,top.class_weight,top.C)]
    gruppi_percentuali(top,etichette,serie,'Ottimizzazione: le sei migliori configurazioni',
        'Validazione · TF-IDF · 24 configurazioni confrontate',
        'Ordinamento per Macro F1, poi Accuracy. La prima configurazione è selezionata.',
        'ottimizzazione',altezza=5.7,sinistra=.37)
    abl = leggi(CLASS/'confronto_ablazione.csv').set_index('scenario').loc[
        ['A_riferimento','B_sensibilita','C_riaddestramento']]
    diff_ab, diff_bc = np.diff(abl.f1_macro.to_numpy()) * 100
    nota_abl = (f'Macro F1: A → B {diff_ab:+.2f}; B → C {diff_bc:+.2f}'
                .replace('.', ',').replace('-', '−') + ' punti percentuali.')
    gruppi_percentuali(abl,['A · Riferimento','B · Mascheramento\nin validazione','C · Riaddestramento'],
        serie,'Ablazione: effetto del mascheramento lessicale',
        'Validazione · 2.795 descrizioni · confronto sulla stessa partizione',
        nota_abl,
        'ablazione',altezza=3.9)

    matrice = leggi(CLASS/'matrice_test_finale.csv').set_index('vera')
    matrice = matrice.loc[matrice.index,matrice.index].astype(int)
    classe = leggi(CLASS/'metriche_test_per_classe.csv').set_index('categoria')
    if not matrice.sum(axis=1).eq(classe.loc[matrice.index,'support']).all():
        raise ValueError('Matrice e supporti non coerenti.')
    quote = matrice.div(matrice.sum(axis=1),axis=0)*100
    fig, ax = tela('Matrice di confusione sul test finale',
        f'{intero(matrice.to_numpy().sum())} descrizioni · {intero(np.trace(matrice))} corrette',
        'Ogni cella indica conteggio e percentuale rispetto alla categoria reale (riga).',
        altezza=6.9,sinistra=.29,destra=.89,alto=.80,basso=.24)
    im=ax.imshow(quote,vmin=0,vmax=100,cmap=CMAP,aspect='equal')
    ax.set_xticks(range(len(matrice)),[categoria(c) for c in matrice.columns],
                  rotation=40,ha='right',rotation_mode='anchor',fontsize=8.3)
    ax.set_yticks(range(len(matrice)),[categoria(c) for c in matrice.index],fontsize=9)
    ax.set_xlabel('Categoria predetta',labelpad=9)
    ax.set_ylabel('Categoria reale',labelpad=8)
    for i in range(len(matrice)):
        for j in range(len(matrice)):
            q=quote.iloc[i,j]
            ax.text(j,i,f'{matrice.iloc[i,j]}\n{dec(q)}%',ha='center',va='center',
                    fontsize=8.6,color='white' if q>=53 else NAVY,weight='bold' if i==j else 'normal')
    ax.set_xticks(np.arange(-.5,len(matrice),1),minor=True)
    ax.set_yticks(np.arange(-.5,len(matrice),1),minor=True)
    ax.grid(which='minor',color='white',linewidth=1.2)
    ax.tick_params(which='minor',bottom=False,left=False)
    cbar=fig.colorbar(im,ax=ax,shrink=.86,pad=.035)
    cbar.set_label('% per categoria reale',fontsize=9)
    cbar.outline.set_visible(False)
    salva(fig,'matrice_confusione_finale')

    classe=classe.loc[matrice.index].sort_values('f1-score',ascending=False)
    gruppi_percentuali(classe,[f'{categoria(c)}  (n={intero(n)})' for c,n in zip(classe.index,classe.support)],
        [('precision','Precision',BLUE),('recall','Recall',ORANGE),('f1-score','F1-score',TEAL)],
        'Prestazioni del classificatore per categoria','Test finale · 3.629 descrizioni · Logistic Regression',
        'n = numero di descrizioni della categoria nel test. Ordinamento per F1-score.',
        'metriche_per_classe',altezza=7.1,sinistra=.37)


def grafici_ie():
    finale=leggi(IE/'metriche_ie_finale.csv').set_index('campo').loc[CAMPI]
    pilota=leggi(IE/'metriche_ie_pilota.csv').set_index('campo')
    sintomi=leggi(IE/'metriche_ie_finale_per_sintomo.csv')
    if (not (finale.TP+finale.FN).eq(finale.supporto).all() or
        not finale.iloc[:-1][['TP','FP','FN']].sum().eq(finale.loc['MICRO',['TP','FP','FN']]).all() or
        len(sintomi)!=13 or sintomi.sintomo.duplicated().any() or
        not sintomi[['TP','FP','FN']].sum().eq(finale.loc['sintomi',['TP','FP','FN']]).all()):
        raise ValueError('Metriche IE incoerenti.')
    gruppi_percentuali(finale,[f'{n} (n={intero(s)})' for n,s in zip(NOMI_CAMPI,finale.supporto)],
        [('precision','Precision',BLUE),('recall','Recall',ORANGE),('f1','F1-score',TEAL)],
        'Qualità dell’estrazione per campo','Test finale · 80 descrizioni annotate · 120 valori di riferimento',
        'n = valori annotati. Il totale micro aggrega i quattro campi.',
        'ie_metriche_finali',altezza=5.4,sinistra=.35)

    s=sintomi.sort_values(['f1','supporto'],ascending=False)
    fig,ax=tela('F1-score per sintomo sul test finale',
        'Test finale · 13 codici sintomatici · F1-score per codice',
        'n = valori annotati; un F1 elevato con pochi casi richiede cautela.',
        altezza=6.8,sinistra=.39)
    if s.f1.isna().any():
        raise ValueError('F1 non definito: rappresentazione da controllare.')
    b=ax.barh(np.arange(len(s)),s.f1,height=.59,
        color=[TEAL if v>0 else GRAY for v in s.f1])
    ax.bar_label(b,labels=[pct(v) for v in s.f1],padding=4,fontsize=9)
    ax.set_yticks(np.arange(len(s)),[f'{sintomo(n)}  (n={t})' for n,t in zip(s.sintomo,s.supporto)],fontsize=9)
    ax.invert_yaxis()
    scala_percentuale(ax)
    griglia(ax)
    salva(fig,'ie_f1_per_sintomo')

    fig,ax=tela('Dal campione pilota al test finale',
        'Confronto delle metriche microaggregate',
        'Il pilota è usato per sviluppare le regole; i due campioni non sono equivalenti.',
        altezza=4.7,sinistra=.12,alto=.76,basso=.17)
    x=np.arange(3)
    for i,(r,label,color) in enumerate([(pilota.loc['MICRO'],'Pilota · 40 testi',TEAL_LIGHT),
                                     (finale.loc['MICRO'],'Test finale · 80 testi',TEAL)]):
        b=ax.bar(x+(i-.5)*.34,r[['precision','recall','f1']].astype(float),.31,
            label=label,color=color)
        ax.bar_label(b,labels=[pct(v) for v in r[['precision','recall','f1']]],padding=4,fontsize=10)
    ax.set_xticks(x,['Precision','Recall','Micro F1'])
    scala_percentuale(ax,'y',1.14)
    griglia(ax,'y')
    ax.legend(loc='lower left',bbox_to_anchor=(0,1.01),ncol=2)
    salva(fig,'ie_confronto_pilota_test')

    f=finale.iloc[:-1]
    fig,ax=tela('Errori nell’estrazione: valori mancanti e falsi positivi',
        f'Test finale · {int(finale.loc["MICRO","FP"])} FP e {int(finale.loc["MICRO","FN"])} FN',
        'I conteggi riguardano i valori, non il numero di descrizioni errate.',
        altezza=4.4,sinistra=.29)
    y=np.arange(len(f))
    for i,(col,label,color) in enumerate([('FP','Falsi positivi',BLUE),('FN','Falsi negativi',ORANGE)]):
        b=ax.barh(y+(i-.5)*.34,f[col],.30,color=color,label=label)
        ax.bar_label(b,padding=4,fontsize=10)
    ax.set_yticks(y,NOMI_CAMPI[:-1])
    ax.invert_yaxis()
    ax.set_xlim(0,max(f.FN)*1.17)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    griglia(ax)
    ax.legend(loc='lower left',bbox_to_anchor=(0,1.01),ncol=2)
    salva(fig,'ie_errori_per_campo')


def grafico_congiunto():
    conteggi=leggi(IE/'sintomi_per_categoria_conteggi.csv').set_index('COMPDESC')
    percentuali=leggi(IE/'sintomi_per_categoria_percentuali.csv').set_index('COMPDESC')
    totali=conteggi.pop('totale_documenti')
    totali_pct=percentuali.pop('totale_documenti')
    cop=leggi(IE/'copertura_ie_sviluppo.csv').set_index('COMPDESC')
    if (not totali.eq(totali_pct).all() or not totali.eq(cop.loc[totali.index,'totale']).all()
        or not conteggi.index.equals(percentuali.index) or not conteggi.columns.equals(percentuali.columns)
        or not np.allclose(conteggi.div(totali,axis=0)*100,percentuali,atol=.00005,rtol=0)):
        raise ValueError('Tabelle aggregate dei sintomi incoerenti.')
    # Sintomi sulle righe e categorie sulle colonne: più leggibile su A4.
    quote=conteggi.div(totali,axis=0).T*100
    massimo=float(np.ceil(quote.to_numpy().max()/10)*10)
    fig,ax=tela('Sintomi riconosciuti nelle categorie automobilistiche',
        f'Sviluppo · {intero(totali.sum())} descrizioni · percentuali all’interno di ogni categoria',
        'Più sintomi possono coesistere. Frequenze riconosciute, non prevalenza dei guasti.',
        larghezza=10.4,altezza=7.3,sinistra=.30,destra=.93,alto=.83,basso=.25)
    im=ax.imshow(quote,vmin=0,vmax=massimo,cmap=CMAP,aspect='auto')
    ax.set_xticks(range(len(quote.columns)),
        [f'{categoria(c)}\n(n={intero(totali[c])})' for c in quote.columns],
        rotation=38,ha='right',rotation_mode='anchor',fontsize=8.2)
    ax.set_yticks(range(len(quote)),[sintomo(c) for c in quote.index],fontsize=9)
    for i in range(len(quote)):
        for j in range(len(quote.columns)):
            q=quote.iloc[i,j]
            ax.text(j,i,'<0,1%' if 0<q<.05 else f'{dec(q)}%',ha='center',va='center',
                    fontsize=8.4,color='white' if q>massimo*.53 else NAVY)
    ax.set_xticks(np.arange(-.5,len(quote.columns),1),minor=True)
    ax.set_yticks(np.arange(-.5,len(quote),1),minor=True)
    ax.grid(which='minor',color='white',linewidth=1)
    ax.tick_params(which='minor',bottom=False,left=False)
    cbar=fig.colorbar(im,ax=ax,pad=.025,shrink=.9)
    cbar.outline.set_visible(False)
    cbar.set_label('% di descrizioni della categoria',fontsize=9)
    salva(fig,'ie_sintomi_per_categoria')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description='Grafici basati sui risultati aggregati')
    gruppo=parser.add_mutually_exclusive_group()
    gruppo.add_argument('--ie',action='store_true',help='Quattro grafici Information Extraction')
    gruppo.add_argument('--congiunta',action='store_true',help='Heatmap sintomi per categoria')
    gruppo.add_argument('--tutti',action='store_true',help='Tutti i 12 grafici')
    args=parser.parse_args()
    if args.tutti:
        grafici_classificazione()
        grafici_ie()
        grafico_congiunto()
    elif args.ie:
        grafici_ie()
    elif args.congiunta:
        grafico_congiunto()
    else:
        grafici_classificazione()
    print('Grafici completati. Dati, campioni annotati, regole e modello invariati.')
