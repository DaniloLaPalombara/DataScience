# Documentazione tecnica

## 1. Obiettivi del progetto

Il progetto analizza l'applicazione del Prompt Engineering
alla generazione di dashboard e di software Python
nel dominio della Formula 1.

## 2. Organizzazione del lavoro

- Persona A: schema E-R e dashboard.
- Persona B: simulatore Python con interfaccia grafica.

## 3. Configurazione dell'ambiente

- Data di inizializzazione: 06/12/2026.
- Sistema operativo: Windows.
- Ambiente di sviluppo: Visual Studio Code.
- Python: 3.12.10.
- Git: 2.55.0.windows.3.
- Branch: progetto5-sviluppo.
- Ambiente virtuale: .venv.

### Problemi riscontrati

PowerShell impediva l'esecuzione dello script Activate.ps1
a causa della politica di esecuzione degli script.

### Soluzione adottata

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

La modifica riguarda esclusivamente il processo PowerShell
corrente.

### Verifiche effettuate

- Attivazione dell'ambiente virtuale riuscita.
- Percorso dell'interprete Python verificato.
- Esclusione della cartella .venv dal versionamento verificata.

## 4. Dataset

Da definire.

## 5. Schema E-R

Da sviluppare.

## 6. Dashboard

Da sviluppare.

## 7. Simulatore Python

Da sviluppare a cura della Persona B.
