"""Stile comune delle 36 figure della tesina. Non modifica dati o modelli."""
from pathlib import Path
import textwrap
import numpy as np
from matplotlib.container import BarContainer
from matplotlib.collections import LineCollection, PolyCollection, PathCollection
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Patch

# 1. Palette semantica: stesso colore per la stessa informazione.
BLU = '#4477AA'
PETROLIO = '#007F86'
ARANCIO = '#EE7733'
VIOLA = '#AA4499'
VERDE = '#228833'
GRIGIO = '#667085'
TESTO = '#182B3D'
CHIARO = '#DCE7EC'
COLORI_MODELLI = {'Linear Regression': BLU, 'Ridge': VIOLA, 'Decision Tree': '#B29A28',
                  'Random Forest': VERDE, 'Gradient Boosting': ARANCIO, 'MMR diretto': GRIGIO}
COLORI_GRUPPI = {'numeriche': PETROLIO, 'identita_veicolo': BLU, 'carrozzeria': ARANCIO,
                 'stato': VIOLA, 'mmr': GRIGIO, 'make': '#9DBBD8', 'marca_modello': BLU,
                 'marca_modello_trim': '#294C72', 'body': ARANCIO, 'state': VIOLA}
NOMI_GRUPPI = {'numeriche': 'Caratteristiche numeriche', 'identita_veicolo': 'Marca, modello, allestimento',
               'carrozzeria': 'Carrozzeria', 'stato': 'Stato geografico', 'mmr': 'Valutazione MMR',
               'make': 'Marca', 'marca_modello': 'Marca e modello', 'marca_modello_trim': 'Marca, modello, allestimento',
               'body': 'Carrozzeria', 'state': 'Stato geografico'}
NOMI_FEATURE = {'eta_veicolo': 'Età del veicolo', 'log_odometer': 'Log della percorrenza',
                 'condition_score': 'Condizione', 'odometer_sospetto': 'Percorrenza sospetta',
                 'condition_mancante': 'Condizione mancante', 'percorrenza_annua': 'Percorrenza annua',
                 'eta_quadrato': 'Età al quadrato', 'eta_condizione': 'Età × condizione', 'mmr': 'Valutazione MMR'}
NOMI_MODELLI = {'Linear Regression': 'Lineare', 'Ridge': 'Ridge', 'Decision Tree': 'Albero',
                 'Random Forest': 'Random Forest', 'Gradient Boosting': 'Gradient Boosting', 'MMR diretto': 'MMR diretto'}
SCENARI = {'AY': 'AY · senza MMR', 'BO': 'BO · con valutazione MMR'}

def numero_it(x, decimali=0):
    return f'{float(x):,.{decimali}f}'.replace(',', '\\').replace('.', ',').replace('\\', '.')

# 2. Titoli e contesto. I numeri di campione sono riferiti allo snapshot
# documentato nella tesina, non a una popolazione di mercato nazionale.
EDA = 'Vehicle Sales Data · vendite 2014–2015'
CL = 'Vehicle Sales Data · età, percorrenza, condizione standardizzate'
FRED = 'FRED/BLS · CPI (indice prezzi al consumo) · auto e camion usati USA · CUUR0000SETA02'
TRAIN = 'Training mensile: dic 1952 – ott 2024'
OOF = '447.030 vendite di training · 5 fold per VIN · OOF = previsioni sul fold escluso'
TEST = '111.769 vendite di test · VIN separati dal training'
META = {
 'distribuzione_prezzi': ('Come si distribuiscono i prezzi delle auto usate?', EDA+' · 558.799 vendite', ''),
 'distribuzione_anni': ('Quali anni dei modelli sono più rappresentati?', EDA+' · 558.799 vendite', ''),
 'prezzo_mediano_per_anno': ('Prezzo mediano per anno del modello', EDA+' · 558.799 vendite', ''),
 'distribuzione_condition': ('Distribuzione dello stato di conservazione', EDA+' · 547.005 punteggi disponibili', ''),
 'prezzo_mediano_per_condition': ('Come varia il prezzo con la condizione?', EDA+' · scala di conservazione da 1 a 5', ''),
 'marche_piu_vendute': ('Le marche più vendute nel campione', EDA+' · frequenze per marca normalizzata', ''),
 'prezzo_mediano_per_marca': ('Quali marche hanno il prezzo mediano più alto?', EDA+' · marche con almeno 100 vendite', ''),
 'modelli_piu_venduti': ('I modelli più venduti nel campione', EDA+' · coppie marca–modello', ''),
 'carrozzerie_piu_vendute': ('Le carrozzerie più rappresentate', EDA+' · carrozzerie note', ''),
 'prezzo_mediano_per_carrozzeria': ('Prezzo mediano per tipologia di carrozzeria', EDA+' · categorie con almeno 100 vendite', ''),
 'boxplot_prezzi_carrozzerie': ('Prezzi e dispersione per carrozzeria', EDA+' · principali categorie', ''),
 'correlazione_pearson': ('Correlazioni lineari tra caratteristiche e prezzo', EDA+' · Pearson · 546.976 vendite complete', 'Blu: associazione negativa · rosso: positiva · valori prossimi a zero: associazione lineare debole.'),
 'correlazione_spearman': ('Correlazioni monotone tra caratteristiche e prezzo', EDA+' · Spearman · 546.976 vendite complete', 'Blu: associazione negativa · rosso: positiva · coefficienti calcolati sui ranghi.'),
 'correlazioni_con_prezzo': ('Quanto sono associate le caratteristiche al prezzo?', EDA+' · 546.976 vendite complete', 'Pearson: relazione lineare · Spearman: relazione monotona · nessuna inferenza causale.'),
 'regressione_oof_mae': ('MAE OOF: confronto tra configurazioni iniziali e finali', OOF, 'MAE = errore assoluto medio in USD; più basso è meglio. Iniziali senza clipping, finali con clipping a 1 USD.'),
 'regressione_test_mae': ('MAE sul test: quale regressore stima meglio il prezzo?', TEST, 'MAE = errore assoluto medio in USD; più basso è meglio. Regressori con clipping a 1 USD; MMR diretto non modificato.'),
 'regressione_fasce_mae': ('MAE per fascia di prezzo: dove aumentano gli errori?', TEST+' · fasce del prezzo effettivo', 'MAE in USD: errore assoluto medio. Le fasce sono definite dal prezzo osservato, non da quello previsto.'),
 'interpretazione_numeriche_AY': ('Coefficienti delle caratteristiche numeriche', SCENARI['AY']+' · modelli lineari stimati sul training', 'Coefficienti in USD per unità della feature standardizzata/trasformata; non effetti causali né USD per unità originale.'),
 'interpretazione_numeriche_BO': ('Coefficienti delle caratteristiche numeriche', SCENARI['BO']+' · modelli lineari stimati sul training', 'Coefficienti in USD per unità della feature standardizzata/trasformata; non effetti causali né USD per unità originale.'),
 'interpretazione_blocchi_mdi_AY': ('Importanza MDI: quali variabili guidano gli alberi?', SCENARI['AY']+' · modelli stimati sul training · MDI', 'MDI = riduzione normalizzata dell’impurità, aggregata per blocco. Le quote sommano a 100% per modello.'),
 'interpretazione_blocchi_mdi_BO': ('Importanza MDI: quali variabili guidano gli alberi?', SCENARI['BO']+' · modelli stimati sul training · MDI', 'MDI = riduzione normalizzata dell’impurità, aggregata per blocco. Le quote sommano a 100% per modello.'),
 'permutazione_importanza_AY': ('Permutation Importance: quali variabili contano di più?', 'Gradient Boosting AY · senza MMR · 10.000 vendite del test · 5 permutazioni', 'MAE = errore assoluto medio. ΔMAE = MAE dopo il rimescolamento − MAE originale. Più alto = maggiore dipendenza predittiva. Barre nere: ±1 deviazione standard (non intervalli di confidenza).'),
 'permutazione_importanza_BO': ('Permutation Importance: quali variabili contano di più?', 'Gradient Boosting BO · con MMR · 10.000 vendite del test · 5 permutazioni', 'MAE = errore assoluto medio. ΔMAE = MAE dopo il rimescolamento − MAE originale. Più alto = maggiore dipendenza predittiva. Barre nere: ±1 deviazione standard (non intervalli di confidenza).'),
 'clustering_pca_varianza': ('PCA: quanta varianza spiegano le componenti?', CL+' · 558.799 vendite', 'Le percentuali misurano la varianza spiegata; il clustering usa comunque tutte e tre le caratteristiche.'),
 'clustering_kmeans_elbow': ('K-Means: scelta del numero di cluster con il gomito', CL+' · fit su 558.799 vendite', 'WCSS = somma delle distanze quadratiche dai centroidi. La scelta di k considera anche la silhouette.'),
 'clustering_kmeans_silhouette': ('K-Means: quale numero di cluster separa meglio i gruppi?', CL+' · silhouette su 3.000 vendite', 'Silhouette da −1 a +1; maggiore = migliore separazione relativa. Non è definita per k = 1.'),
 'clustering_kmeans_pca': ('K-Means: due macrosegmenti del mercato', CL+' · fit su 558.799; proiezione di 10.000 vendite', 'PCA solo per visualizzare i gruppi: PC1 + PC2 spiegano il 92,96% della varianza.'),
 'clustering_dbscan_kdistance': ('DBSCAN: distanze ai vicini per scegliere ε', CL+' · 10.000 vendite campionate', 'Le curve usano il 5° e il 10° vicino (incluso il punto stesso). Il 90° percentile per min_samples=10 è la scelta finale.'),
 'clustering_dbscan_pca': ('DBSCAN: gruppi individuati e punti di rumore', CL+' · 10.000 vendite · ε ≈ 0,291 · min_samples = 10', 'Il rumore indica punti non assegnati, non necessariamente errori nei dati. PCA solo per visualizzare.'),
 'serie_prezzi_fred': ('Come sono cambiati i prezzi dei veicoli usati negli USA?', FRED+' · dic 1952 – ott 2026', ''),
 'fred_stl': ('STL: trend, stagionalità e residuo dell’indice', FRED+' · '+TRAIN, 'Decomposizione additiva robusta con periodo 12 mesi; sei valori mancanti interpolati solo per la diagnostica.'),
 'fred_differenziazione': ('Indice dei prezzi prima e dopo la differenziazione', FRED+' · '+TRAIN, 'La prima differenza sottrae al valore corrente quello del mese precedente; è espressa in punti indice.'),
 'fred_acf_pacf': ('Autocorrelazioni delle variazioni mensili dell’indice', FRED+' · '+TRAIN, 'ACF: correlazione con i ritardi · PACF: correlazione parziale. Fasce colorate: intervalli di confidenza al 95%.'),
 'fred_residui_modelli': ('ARIMA e SARIMA: diagnostica degli errori del modello', FRED+' · tratto continuo dic 1969 – ott 2024', 'Innovazioni standardizzate e autocorrelazioni residue; fasce ACF al 95%. I test di Ljung-Box restano significativi.'),
 'fred_forecast_test': ('Quale modello prevede meglio l’indice dei prezzi?', FRED+' · test nov 2024 – ott 2026 (24 mesi)', 'Previsioni a origine fissa (ott 2024), senza aggiornamenti nel test. MAE = errore assoluto medio in punti indice.'),
 'fred_forecast_futuro': ('Proiezione dell’indice dei prezzi a 12 mesi', FRED+' · snapshot fino a ott 2026 · previsione nov 2026 – ott 2027', 'La fascia rappresenta gli intervalli nominali di previsione al 95%; copertura non verificata. Non sono prezzi in dollari.')
}

# 3. Stile degli assi. Nessuna modifica alle coordinate dei dati.
def stile_asse(ax):
    ax.set_facecolor('white')
    ax.set_axisbelow(True)
    ax.spines[['top','right']].set_visible(False)
    for lato in ('left','bottom'):
        ax.spines[lato].set_color('#A8BAC7')
    ax.tick_params(colors=TESTO, labelsize=12, length=3)
    ax.xaxis.label.set_color(TESTO); ax.yaxis.label.set_color(TESTO)
    ax.xaxis.label.set_fontsize(12); ax.yaxis.label.set_fontsize(12)
    ax.title.set_color(TESTO); ax.title.set_fontweight('bold'); ax.title.set_fontsize(12)
    ax.grid(False)


def legenda(ax, **opzioni):
    if ax.get_legend() is not None:
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            ax.legend(handles, labels, frameon=False, fontsize=9, **opzioni)


def colora_linee(ax, colori):
    for linea, colore in zip(ax.lines, colori):
        linea.set_color(colore); linea.set_linewidth(max(linea.get_linewidth(), 1.25))


def correlogramma(ax, colore):
    for col in ax.collections:
        if isinstance(col, LineCollection): col.set_color(colore)
        elif isinstance(col, PolyCollection): col.set_facecolor(colore); col.set_alpha(.15)
    for linea in ax.lines:
        if linea.get_marker() not in (None, 'None', '', ' '): linea.set_color(colore)
        else: linea.set_color(GRIGIO)
    ax.set_ylabel('Coefficiente'); ax.set_xlabel('Ritardo (mesi)')
    ax.grid(axis='y', color=CHIARO, linewidth=.7)

# 4. Ritocchi specifici per tipo di figura, senza ricampionare né ricalcolare metriche.
def adatta(fig, nome):
    assi = [a for a in fig.axes if a.get_label() != '<colorbar>']
    for ax in assi: stile_asse(ax)
    ax = assi[0]
    if nome.startswith(('distribuzione_', 'marche_', 'modelli_', 'carrozzerie_', 'prezzo_mediano_')):
        prezzo = nome.startswith('prezzo_mediano_')
        chiaro, scuro = ('#F5BB91', '#BD571B') if prezzo else ('#8EC9CA', PETROLIO)
        for a in assi:
            for b in a.containers:
                if isinstance(b, BarContainer):
                    vals=np.asarray([abs(p.get_width() if b.orientation=='horizontal' else p.get_height()) for p in b.patches])
                    if len(vals):
                        for i,p in enumerate(b.patches): p.set_facecolor(scuro if i==int(vals.argmax()) else chiaro)
                    a.grid(axis='x' if b.orientation=='horizontal' else 'y',color=CHIARO,linewidth=.7)
            if prezzo and not a.containers:
                for col in a.collections:
                    if isinstance(col, PathCollection): col.set_facecolor(scuro)
                a.grid(color=CHIARO, linewidth=.7)
        if nome=='distribuzione_prezzi':
            ax.grid(axis='y',color=CHIARO,linewidth=.7); legenda(ax,loc='upper right')
    elif nome=='boxplot_prezzi_carrozzerie':
        for p in ax.patches: p.set_facecolor('#AED7D8'); p.set_edgecolor(PETROLIO)
        ax.grid(axis='x',color=CHIARO,linewidth=.7)
    elif nome=='correlazioni_con_prezzo':
        for b,c in zip(ax.containers,(BLU,ARANCIO)):
            if isinstance(b,BarContainer):
                for p in b.patches:p.set_facecolor(c)
        legenda(ax,loc='upper right'); ax.grid(axis='y',color=CHIARO,linewidth=.7)
    elif nome.startswith('correlazione_'):
        # La scala divergente e le annotazioni originali sono già corrette.
        pass
    elif nome.startswith(('regressione_', 'interpretazione_', 'permutazione_')):
        for a in assi:
            a.grid(axis='x' if nome.startswith(('interpretazione_', 'permutazione_')) else 'y',color=CHIARO,linewidth=.7)
        # Colori ed etichette specifici sono impostati nelle funzioni di origine.
    elif nome=='clustering_pca_varianza':
        for p in ax.containers[0].patches:p.set_facecolor(PETROLIO)
        ax.bar_label(ax.containers[0],labels=[numero_it(p.get_height(),2)+'%' for p in ax.containers[0].patches],padding=4,fontsize=10)
        colora_linee(ax,[ARANCIO]); ax.set_ylim(0,115)
        l=ax.lines[0]
        for x,y in list(zip(l.get_xdata(),l.get_ydata()))[1:]:ax.annotate(numero_it(y,2)+'%',(x,y),xytext=(0,8),textcoords='offset points',ha='center',color='#A84915',fontweight='bold')
        ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1.015),ncol=2,fontsize=10);ax.grid(axis='y',color=CHIARO,linewidth=.7)
    elif nome in ('clustering_kmeans_elbow','clustering_kmeans_silhouette'):
        colora_linee(ax,[BLU]);l=ax.lines[0];xx=np.asarray(l.get_xdata(),float);yy=np.asarray(l.get_ydata(),float)
        if np.any(xx==2):
            y=float(yy[xx==2][0]);ax.scatter([2],[y],s=90,color=ARANCIO,edgecolor='white',zorder=5)
            v=numero_it(y,2 if 'elbow' in nome else 3)
            ax.annotate('k = 2 · '+v,(2,y),xytext=(9,11),textcoords='offset points',fontweight='bold',color='#A84915')
        ax.set_xticks(xx);ax.grid(axis='y',color=CHIARO,linewidth=.7)
        if 'elbow' in nome:ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:numero_it(x)))
        else:ax.set_ylabel('Silhouette Score');ax.set_ylim(min(0,float(yy.min())-.05),max(.62,float(yy.max())+.08))
    elif nome=='clustering_dbscan_kdistance':
        colora_linee(ax,[BLU,PETROLIO]); l=ax.lines[1]; d=np.asarray(l.get_ydata(),float);eps=float(np.quantile(d,.9))
        ax.axhline(eps,color=ARANCIO,linestyle='--',linewidth=1.6,label='ε selezionato ≈ '+numero_it(eps,3))
        ax.legend(frameon=False,fontsize=9,loc='upper left');ax.grid(axis='y',color=CHIARO,linewidth=.7)
        ax.set_ylabel('Distanza euclidea')
    elif nome in ('clustering_kmeans_pca','clustering_dbscan_pca'):
        colori={'Cluster 0':ARANCIO,'Cluster 1':PETROLIO,'Rumore':GRIGIO,'Centroidi':TESTO}
        cols=[c for c in ax.collections if isinstance(c,PathCollection)]
        n=sum(len(c.get_offsets()) for c in cols if c.get_label()!='Centroidi')
        for c in cols:
            label=c.get_label()
            if label in colori:
                c.set_color(colori[label]);c.set_alpha(.45 if label!='Centroidi' else 1.)
                if label!='Centroidi':
                    descrizione={'Cluster 0':'veicoli più datati','Cluster 1':'veicoli più recenti'}.get(label,'') if nome=='clustering_kmeans_pca' else ''
                    c.set_label(f'{label}'+(f' · {descrizione}' if descrizione else '')+f' · {numero_it(100*len(c.get_offsets())/n,1)}% del campione')
        ax.set_xlabel('PC1 · 74,88% della varianza');ax.set_ylabel('PC2 · 18,08% della varianza')
        ax.legend(frameon=True,fontsize=9,loc='best',facecolor='white',framealpha=.95,edgecolor=CHIARO)
        ax.grid(color=CHIARO,linewidth=.6)
    elif nome=='serie_prezzi_fred':
        colora_linee(ax,[PETROLIO,GRIGIO]);ax.grid(axis='y',color=CHIARO,linewidth=.7)
        ax.set_xlabel('Anno');ax.set_ylabel('Variazione rispetto a dic 1952 (%)')
    elif nome=='fred_stl':
        for a,c in zip(assi,(BLU,PETROLIO,ARANCIO,VIOLA)):
            colora_linee(a,[c]);a.grid(axis='y',color=CHIARO,linewidth=.7)
            a.set_ylabel(a.get_ylabel()+'\n(punti indice)')
        assi[-1].set_xlabel('Anno')
    elif nome=='fred_differenziazione':
        for a,c in zip(assi,(BLU,ARANCIO)):
            colora_linee(a,[c]);a.grid(axis='y',color=CHIARO,linewidth=.7)
        assi[1].set_ylabel('Differenza (punti indice)');assi[1].set_xlabel('Anno')
    elif nome=='fred_acf_pacf':
        for a,c in zip(assi,(BLU,PETROLIO)):correlogramma(a,c)
        assi[0].set_title('ACF · Autocorrelazione delle differenze')
        assi[1].set_title('PACF · Autocorrelazione parziale delle differenze')
    elif nome=='fred_residui_modelli':
        for i,c in enumerate((BLU,PETROLIO)):
            a=assi[2*i];colora_linee(a,[c,GRIGIO]);a.set_ylabel('Innovazione standardizzata');a.set_xlabel('Anno');a.grid(axis='y',color=CHIARO,linewidth=.7)
            correlogramma(assi[2*i+1],c)
    elif nome.startswith('fred_forecast_'):
        colori={'Osservato':TESTO,'Naive':GRIGIO,'ARIMA':BLU,'SARIMA':PETROLIO}
        for l in ax.lines:
            lab=l.get_label();c=colori.get(lab,PETROLIO if lab.startswith('Proiezione') else GRIGIO)
            l.set_color(c);l.set_linewidth(2.2 if lab in ('Osservato','SARIMA') or lab.startswith('Proiezione') else 1.5)
            if lab=='ARIMA':l.set_linestyle('-.')
            elif lab=='Naive':l.set_linestyle(':')
        for col in ax.collections:
            if isinstance(col,PolyCollection):col.set_facecolor(PETROLIO);col.set_alpha(.18)
        ax.grid(axis='y',color=CHIARO,linewidth=.7);ax.set_xlabel('Mese');ax.set_ylabel('Indice CPI (punti indice)')
        legenda(ax,loc='best')
    return assi

# 5. Intestazione, note e salvataggio comune. Le figure restano separate
# e conservano i nomi originali per non rompere i riferimenti in TESINA.md.
def salva_grafico(fig, percorso, **opzioni):
    nome=Path(percorso).stem
    if nome not in META:raise ValueError(f'Figura senza descrizione: {nome}')
    titolo,contesto,nota=META[nome]
    assi=adatta(fig,nome)
    fig.set_facecolor('white')
    larghezza,altezza=fig.get_size_inches()
    fig.set_size_inches(max(10.5,larghezza), max(5.5,altezza))
    if nome=='distribuzione_prezzi':
        nota=assi[0].get_title(loc='left')+'.'
    if len(assi)==1: assi[0].set_title('');assi[0].set_title('',loc='left');assi[0].set_title('',loc='right')
    # Mantiene le note originali, comprese le esclusioni soltanto grafiche.
    testi=[t for t in fig.texts if t is not getattr(fig,'_suptitle',None)]
    note=[t.get_text().strip() for t in testi if t.get_text().strip()]
    for t in testi:t.remove()
    if nota:note.append(nota)
    if nome in ('permutazione_importanza_BO','interpretazione_blocchi_mdi_BO','interpretazione_numeriche_BO'):
        note.append('MMR = Manheim Market Report (valutazione di mercato).')
    righe=[]
    for n in note:
        for r in n.splitlines():righe.extend(textwrap.wrap(r,width=max(80,int(fig.get_size_inches()[0]*10.8)),break_long_words=False))
    if righe:fig.text(.035,.025,'\n'.join(righe),ha='left',va='bottom',fontsize=10,color='#425466',linespacing=1.3)
    fig.suptitle(titolo,x=.035,y=.975,ha='left',fontsize=18,fontweight='bold',color=TESTO)
    contesto='\n'.join(textwrap.wrap(contesto,width=max(80,int(fig.get_size_inches()[0]*10)),break_long_words=False))
    fig.text(.035,.925,contesto,ha='left',va='top',fontsize=11,color='#425466')
    alto=.89-.035*contesto.count('\n')
    fondo=.04+(len(righe)*.17/fig.get_size_inches()[1] if righe else 0)
    fig.tight_layout(rect=(.015,min(fondo,.25),.985,alto),pad=1.1)
    opzioni.update(dpi=max(opzioni.get('dpi',160),200),facecolor='white',bbox_inches='tight',pad_inches=.14)
    fig.savefig(percorso,**opzioni)
