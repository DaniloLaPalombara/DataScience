
import csv
import sqlite3
import os
from contextlib import closing
from pathlib import Path
from datetime import date as current_date
from math import isfinite
import re


# Individua la cartella principale del progetto.
# In questo modo i percorsi funzionano anche sul PC del collega.
BASE_DIR = Path(__file__).resolve().parent

# Percorso del dataset originale.
CSV_PATH = BASE_DIR / "dati" / "privati" / "elevate_workout_history.csv"

# Percorso predefinito del database SQLite.
DEFAULT_DB_PATH = BASE_DIR / "dati" / "privati" / "allenamenti.db"

# Permette di utilizzare un database alternativo durante i test.
# Se la variabile d'ambiente non è definita, utilizza
# automaticamente il database originale.
DB_PATH = Path(
    os.environ.get("WORKOUT_DB_PATH", str(DEFAULT_DB_PATH))
)


# closing chiude la connessione anche in caso di errore;
# il context manager conn gestisce commit e rollback prima della chiusura.
def create_database():
    """Crea il database e le tabelle, se non esistono."""

    # Apre una connessione al database SQLite.
    # Se il file non esiste, SQLite lo crea automaticamente.
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        # Crea la tabella delle singole serie di allenamento.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                date TEXT NOT NULL,
                exercise TEXT NOT NULL,
                muscle_group_report TEXT,
                set_number INTEGER NOT NULL,
                weight_kg REAL,
                reps INTEGER NOT NULL,
                source TEXT NOT NULL,
                source_page INTEGER,
                review_flag TEXT,
                UNIQUE (user_id, date, exercise, set_number)
            )
        """)

        # Crea la tabella degli obiettivi personali.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                exercise TEXT NOT NULL,
                target_weight_kg REAL,
                target_reps INTEGER,
                created_at TEXT NOT NULL
            )
        """)

    print("Database e tabelle creati correttamente.")


def import_workouts():
    """Importa lo storico Elevate nel database."""

    # Controlla che il dataset originale sia presente.
    if not CSV_PATH.is_file():
        raise FileNotFoundError(f"Dataset non trovato: {CSV_PATH}")

    # Contatori delle righe importate e già presenti.
    imported = 0
    skipped = 0

    # Apre il CSV e il database.
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        with closing(sqlite3.connect(DB_PATH)) as conn, conn:

            # Legge una serie di allenamento alla volta.
            for row in reader:

                # Converte il peso in un numero decimale.
                # Se manca, conserva il valore NULL nel database.
                weight = (
                    float(row["weight_kg"])
                    if row["weight_kg"].strip()
                    else None
                )

                # Converte la pagina della fonte in un intero.
                source_page = (
                    int(row["source_page"])
                    if row["source_page"].strip()
                    else None
                )

                # Inserisce la serie nel database.
                # Se la stessa serie esiste già, non la duplica.
                cursor = conn.execute("""
                    INSERT INTO workouts (
                        user_id, date, exercise,
                        muscle_group_report, set_number,
                        weight_kg, reps, source,
                        source_page, review_flag
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (
                        user_id, date, exercise, set_number
                    ) DO NOTHING
                """, (
                    row["user_id"],
                    row["date"],
                    row["exercise"],
                    row["muscle_group_report"],
                    int(row["set_number"]),
                    weight,
                    int(row["reps"]),
                    row["source"],
                    source_page,
                    row["review_flag"] or None
                ))

                # Aggiorna i contatori.
                if cursor.rowcount == 1:
                    imported += 1
                else:
                    skipped += 1

    print(f"Serie importate: {imported}")
    print(f"Serie gia presenti: {skipped}")


def verify_database():
    """Mostra alcune statistiche del database."""

    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        # Conta tutte le serie memorizzate.
        total = conn.execute(
            "SELECT COUNT(*) FROM workouts"
        ).fetchone()[0]

        # Conta le giornate di allenamento.
        dates = conn.execute(
            "SELECT COUNT(DISTINCT date) FROM workouts"
        ).fetchone()[0]

        # Conta gli esercizi differenti.
        exercises = conn.execute(
            "SELECT COUNT(DISTINCT exercise) FROM workouts"
        ).fetchone()[0]

        # Conta le serie senza un carico registrato.
        missing_weights = conn.execute(
            "SELECT COUNT(*) FROM workouts WHERE weight_kg IS NULL"
        ).fetchone()[0]

        # Conta le serie con zero ripetizioni.
        zero_reps = conn.execute(
            "SELECT COUNT(*) FROM workouts WHERE reps = 0"
        ).fetchone()[0]

    # Stampa il riepilogo delle verifiche.
    print("\n--- VERIFICA DATABASE ---")
    print(f"Serie totali: {total}")
    print(f"Giornate di allenamento: {dates}")
    print(f"Esercizi differenti: {exercises}")
    print(f"Carichi mancanti: {missing_weights}")
    print(f"Serie con zero ripetizioni: {zero_reps}")


def get_exercises():
    """Restituisce l'elenco degli esercizi presenti nel database."""

    # Apre la connessione al database SQLite.
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        # Recupera i nomi degli esercizi senza duplicati
        # e li ordina alfabeticamente.
        rows = conn.execute("""
            SELECT DISTINCT exercise
            FROM workouts
            ORDER BY exercise
        """).fetchall()

    # Trasforma il risultato della query in una lista di stringhe.
    exercises = [row[0] for row in rows]

    # Restituisce la lista degli esercizi.
    return exercises


def get_history(exercise, limit=5):
    """
    Restituisce le serie di un esercizio relative
    alle ultime giornate di allenamento.

    exercise: nome dell'esercizio.
    limit: numero massimo di giornate da recuperare.
    """

    # Apre la connessione al database.
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        # Permette di accedere ai risultati tramite
        # il nome delle colonne, anziche tramite indici.
        conn.row_factory = sqlite3.Row

        # Recupera tutte le serie dell'esercizio
        # relative alle ultime giornate di allenamento.
        rows = conn.execute("""
            SELECT date, exercise, set_number,
                   weight_kg, reps, review_flag
            FROM workouts
            WHERE exercise = ?
              AND date IN (
                  SELECT DISTINCT date
                  FROM workouts
                  WHERE exercise = ?
                  ORDER BY date DESC
                  LIMIT ?
              )
            ORDER BY date DESC, set_number ASC
        """, (exercise, exercise, limit)).fetchall()

    # Converte ogni riga in un dizionario Python.
    history = [dict(row) for row in rows]

    # Restituisce lo storico dell'esercizio.
    return history


def get_last_workout(exercise):
    """
    Restituisce tutte le serie dell'ultima giornata
    di allenamento relativa a un determinato esercizio.
    """

    # Riutilizza la funzione get_history limitando
    # la ricerca alla giornata di allenamento piu recente.
    last_workout = get_history(exercise, limit=1)

    # Restituisce le serie recuperate.
    return last_workout


def get_personal_record(exercise):
    """
    Restituisce separatamente il record basato sul carico
    e quello basato sulle ripetizioni senza carico riportato.
    """

    # Apre la connessione al database.
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        # Permette di accedere ai risultati tramite
        # il nome delle colonne.
        conn.row_factory = sqlite3.Row

        # Cerca la migliore prestazione con carico registrato.
        # Esclude le serie anomale e quelle con zero ripetizioni.
        weight_record = conn.execute("""
            SELECT date, exercise, weight_kg,
                   reps, set_number
            FROM workouts
            WHERE exercise = ?
              AND weight_kg > 0
              AND reps > 0
              AND review_flag IS NULL
            ORDER BY weight_kg DESC,
                     reps DESC,
                     date DESC
            LIMIT 1
        """, (exercise,)).fetchone()

        # Cerca il massimo numero di ripetizioni
        # tra le serie senza carico riportato.
        reps_record = conn.execute("""
            SELECT date, exercise, weight_kg,
                   reps, set_number
            FROM workouts
            WHERE exercise = ?
              AND weight_kg IS NULL
              AND reps > 0
              AND review_flag = 'no_load_reported'
            ORDER BY reps DESC,
                     date DESC
            LIMIT 1
        """, (exercise,)).fetchone()

    # Restituisce entrambi i risultati in un dizionario.
    # Se un tipo di record non esiste, restituisce None
    # per il relativo campo.
    return {
        "weight_record": (
            dict(weight_record)
            if weight_record is not None
            else None
        ),
        "reps_record": (
            dict(reps_record)
            if reps_record is not None
            else None
        )
    }


def get_progress(exercise, limit=5):
    """
    Calcola gli indicatori di allenamento di un esercizio
    nelle ultime giornate disponibili.

    exercise: nome dell'esercizio.
    limit: numero massimo di giornate da analizzare.
    """

    # Recupera lo storico utilizzando la funzione gia esistente.
    history = get_history(exercise, limit)

    # Dizionario utilizzato per raggruppare le serie per data.
    daily_progress = {}

    # Analizza ogni singola serie.
    for row in history:

        # Recupera le informazioni della serie.
        date = row["date"]
        weight = row["weight_kg"]
        reps = row["reps"]
        flag = row["review_flag"]

        # Esclude le serie con zero ripetizioni.
        if reps <= 0:
            continue

        # Esclude le anomalie, mantenendo le serie
        # per le quali il carico non e stato riportato.
        if flag not in (None, "no_load_reported"):
            continue

        # Inizializza gli indicatori della giornata.
        if date not in daily_progress:
            daily_progress[date] = {
                "date": date,
                "max_weight": None,
                "volume": None,
                "total_reps": 0,
                "total_sets": 0,
                "sets_without_weight": 0
            }

        # Recupera gli indicatori della giornata corrente.
        day = daily_progress[date]

        # Aggiorna il numero di serie e ripetizioni.
        day["total_sets"] += 1
        day["total_reps"] += reps

        # Calcola gli indicatori basati sul carico
        # soltanto quando il peso e disponibile.
        if weight is not None:

            # Aggiorna il carico massimo giornaliero.
            if day["max_weight"] is None:
                day["max_weight"] = weight
            else:
                day["max_weight"] = max(
                    day["max_weight"], weight
                )

            # Inizializza il volume alla prima serie
            # per la quale conosciamo il carico.
            if day["volume"] is None:
                day["volume"] = 0

            # Aggiunge il contributo della singola serie.
            day["volume"] += weight * reps

        else:

            # Tiene traccia delle serie senza peso riportato.
            day["sets_without_weight"] += 1

    # Ordina cronologicamente le giornate,
    # dalla meno recente alla piu recente.
    progress = [
        daily_progress[date]
        for date in sorted(daily_progress)
    ]

    return progress


def calculate_variation(initial, final):
    """
    Calcola la variazione assoluta e percentuale
    tra un valore iniziale e uno finale.
    """

    # Se uno dei valori manca, il confronto non e possibile.
    if initial is None or final is None:
        return None

    # Calcola la variazione assoluta.
    absolute = final - initial

    # Evita la divisione per zero.
    if initial == 0:
        percentage = None
    else:
        percentage = (absolute / initial) * 100

    # Restituisce i valori arrotondati a due decimali.
    return {
        "initial": initial,
        "final": final,
        "absolute_change": round(absolute, 2),
        "percentage_change": (
            round(percentage, 2)
            if percentage is not None
            else None
        )
    }


def compare_progress(exercise, limit=5, *, progress=None):
    """
    Confronta la prima e l'ultima giornata
    tra quelle selezionate per un esercizio.

    Se progress è fornito, riutilizza gli indicatori già calcolati
    per lo stesso esercizio e periodo, ordinati per data crescente.
    Altrimenti li recupera dal database come in precedenza.
    """

    # Evita una seconda lettura quando gli indicatori sono già disponibili.
    if progress is None:
        progress = get_progress(exercise, limit)

    # Sono necessarie almeno due giornate per un confronto.
    if len(progress) < 2:
        return None

    # Seleziona la prima e l'ultima giornata.
    first = progress[0]
    last = progress[-1]

    # Il volume viene confrontato soltanto quando
    # tutti i carichi delle due giornate sono disponibili.
    volume_change = None

    if (
        first["sets_without_weight"] == 0
        and last["sets_without_weight"] == 0
    ):
        volume_change = calculate_variation(
            first["volume"],
            last["volume"]
        )

    # Costruisce il riepilogo delle variazioni.
    return {
        "exercise": exercise,
        "days_analyzed": len(progress),
        "first_date": first["date"],
        "last_date": last["date"],

        "weight_change": calculate_variation(
            first["max_weight"],
            last["max_weight"]
        ),

        "volume_change": volume_change,

        "reps_change": calculate_variation(
            first["total_reps"],
            last["total_reps"]
        ),

        "sets_change": calculate_variation(
            first["total_sets"],
            last["total_sets"]
        )
    }


def normalize_exercise_name(value):
    """Normalizza il nome senza cambiare la denominazione originale."""
    return " ".join(value.casefold().split())


def valid_new_exercise_name(value):
    """Ammette nomi leggibili, non comandi o messaggi multilinea."""
    return (
        isinstance(value, str)
        and 2 <= len(value) <= 80
        and any(char.isalpha() for char in value)
        and re.fullmatch(r"[\w °()'’/\-]+", value) is not None
        and not value.startswith("/")
    )


def get_muscle_groups():
    """Restituisce i gruppi muscolari già presenti nello storico."""
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        rows = conn.execute("""
            SELECT DISTINCT muscle_group_report
            FROM workouts
            WHERE muscle_group_report IS NOT NULL
              AND TRIM(muscle_group_report) <> ''
            ORDER BY muscle_group_report
        """).fetchall()
    return [row[0] for row in rows]


def save_workout(exercise, weight_kg, reps, sets=1, date=None, *, new_muscle_group=None):
    """
    Registra una o piu serie identiche di un esercizio
    nel database degli allenamenti.
    """

    # Verifica che il nome dell'esercizio sia valido.
    if not isinstance(exercise, str) or not exercise.strip():
        raise ValueError("Il nome dell'esercizio non e valido.")

    exercise = " ".join(exercise.split())

    # Per un esercizio nuovo il gruppo deve essere esplicitamente selezionato.
    if new_muscle_group is not None and not valid_new_exercise_name(exercise):
        raise ValueError("Nome del nuovo esercizio non valido.")

    # Verifica che il numero di ripetizioni sia positivo.
    if type(reps) is not int or reps <= 0:
        raise ValueError("Le ripetizioni devono essere un intero positivo.")

    # Verifica che il numero di serie sia positivo.
    if type(sets) is not int or sets <= 0:
        raise ValueError("Il numero di serie deve essere positivo.")

    # Il peso puo essere assente, ma se presente
    # deve essere un numero finito e positivo.
    if weight_kg is not None:
        weight_kg = float(weight_kg)

        if not isfinite(weight_kg) or weight_kg <= 0:
            raise ValueError("Il carico deve essere positivo.")

    # Se la data non viene specificata, utilizza quella odierna.
    if date is None:
        date = current_date.today().isoformat()
    else:
        date = current_date.fromisoformat(date).isoformat()

    # Impedisce di registrare allenamenti futuri.
    if date > current_date.today().isoformat():
        raise ValueError("Non puoi registrare allenamenti futuri.")

    # Apre la connessione al database.
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        # Avvia una transazione di scrittura.
        # Evita che due registrazioni simultanee utilizzino
        # lo stesso numero di serie.
        conn.execute("BEGIN IMMEDIATE")

        # Recupera l'identificativo dell'unico utente
        # presente nello storico originale.
        users = conn.execute("""
            SELECT DISTINCT user_id
            FROM workouts
        """).fetchall()

        # Il progetto e progettato per un singolo utente.
        if len(users) != 1:
            raise ValueError("Il database deve contenere un solo utente.")

        user_id = users[0][0]

        # Verifica l'unicità del nome anche ignorando maiuscole e spazi.
        names = conn.execute("""
            SELECT DISTINCT exercise FROM workouts WHERE user_id = ?
        """, (user_id,)).fetchall()
        matches = [row[0] for row in names
                   if normalize_exercise_name(row[0]) == normalize_exercise_name(exercise)]

        if new_muscle_group is not None:
            # Non converte un esercizio esistente in uno nuovo e non crea duplicati.
            if matches:
                raise ValueError("L'esercizio è già presente nello storico.")

            groups = conn.execute("""
                SELECT DISTINCT muscle_group_report FROM workouts
                WHERE user_id = ? AND muscle_group_report IS NOT NULL
            """, (user_id,)).fetchall()
            if new_muscle_group not in [row[0] for row in groups if row[0].strip()]:
                raise ValueError("Gruppo muscolare non valido.")
            muscle_group = new_muscle_group
        else:
            # Mantiene le denominazioni e il gruppo degli esercizi esistenti.
            if len(matches) != 1:
                raise ValueError("Esercizio non presente o ambiguo nello storico.")
            exercise = matches[0]
            muscle_group = conn.execute("""
                SELECT muscle_group_report FROM workouts
                WHERE user_id = ? AND exercise = ?
                ORDER BY date DESC, id DESC LIMIT 1
            """, (user_id, exercise)).fetchone()[0]

        # Recupera il numero dell'ultima serie registrata
        # per questo esercizio nella giornata indicata.
        last_set = conn.execute("""
            SELECT COALESCE(MAX(set_number), 0)
            FROM workouts
            WHERE user_id = ?
              AND date = ?
              AND exercise = ?
        """, (user_id, date, exercise)).fetchone()[0]

        # Se il carico non viene riportato,
        # mantiene la stessa convenzione del dataset Elevate.
        review_flag = (
            "no_load_reported"
            if weight_kg is None
            else None
        )

        # Inserisce tutte le nuove serie nel database.
        for i in range(sets):

            set_number = last_set + i + 1

            conn.execute("""
                INSERT INTO workouts (
                    user_id, date, exercise,
                    muscle_group_report, set_number,
                    weight_kg, reps, source,
                    source_page, review_flag
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                date,
                exercise,
                muscle_group,
                set_number,
                weight_kg,
                reps,
                "chatbot",
                None,
                review_flag
            ))

    # Restituisce un riepilogo della registrazione.
    return {
        "exercise": exercise,
        "date": date,
        "weight_kg": weight_kg,
        "reps": reps,
        "sets": sets,
        "first_set": last_set + 1,
        "last_set": last_set + sets
    }


def save_goal(exercise, target_weight_kg=None, target_reps=None):
    """
    Registra un obiettivo personale relativo a un esercizio.

    L'obiettivo puo riguardare il peso, le ripetizioni
    oppure entrambi.
    """

    # Verifica che sia stato specificato almeno un obiettivo.
    if target_weight_kg is None and target_reps is None:
        raise ValueError("Devi specificare almeno un obiettivo.")

    # Verifica la validita del carico obiettivo.
    if target_weight_kg is not None:

        target_weight_kg = float(target_weight_kg)

        if not isfinite(target_weight_kg) or target_weight_kg <= 0:
            raise ValueError("Il carico obiettivo deve essere positivo.")

    # Verifica la validita delle ripetizioni.
    if target_reps is not None:

        if type(target_reps) is not int or target_reps <= 0:
            raise ValueError("Le ripetizioni devono essere positive.")

    # Recupera la data corrente.
    created_at = current_date.today().isoformat()

    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        # Recupera l'unico utente presente nel database.
        users = conn.execute("""
            SELECT DISTINCT user_id
            FROM workouts
        """).fetchall()

        if len(users) != 1:
            raise ValueError("Il database deve contenere un solo utente.")

        user_id = users[0][0]

        # Verifica che l'esercizio sia presente nello storico.
        existing_exercise = conn.execute("""
            SELECT 1
            FROM workouts
            WHERE exercise = ?
            LIMIT 1
        """, (exercise,)).fetchone()

        if existing_exercise is None:
            raise ValueError("Esercizio non presente nello storico.")

        # Registra il nuovo obiettivo.
        cursor = conn.execute("""
            INSERT INTO goals (
                user_id,
                exercise,
                target_weight_kg,
                target_reps,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            exercise,
            target_weight_kg,
            target_reps,
            created_at
        ))

        # Recupera l'identificativo dell'obiettivo appena creato.
        goal_id = cursor.lastrowid

    # Restituisce il riepilogo dell'obiettivo registrato.
    return {
        "id": goal_id,
        "exercise": exercise,
        "target_weight_kg": target_weight_kg,
        "target_reps": target_reps,
        "created_at": created_at
    }


def get_goal(exercise):
    """
    Recupera gli obiettivi di un esercizio e valuta
    il loro raggiungimento.
    """

    results = []

    with closing(sqlite3.connect(DB_PATH)) as conn, conn:

        conn.row_factory = sqlite3.Row

        # Recupera tutti gli obiettivi dell'esercizio.
        goals = conn.execute("""
            SELECT *
            FROM goals
            WHERE exercise = ?
            ORDER BY created_at DESC, id DESC
        """, (exercise,)).fetchall()

        # Analizza separatamente ciascun obiettivo.
        for goal in goals:

            goal = dict(goal)

            target_weight = goal["target_weight_kg"]
            target_reps = goal["target_reps"]

            # Recupera le serie valide registrate
            # dalla data di creazione dell'obiettivo.
            workouts = conn.execute("""
                SELECT date, weight_kg, reps, set_number
                FROM workouts
                WHERE exercise = ?
                  AND user_id = ?
                  AND date >= ?
                  AND reps > 0
                  AND (
                      review_flag IS NULL
                      OR (
                          review_flag = 'no_load_reported'
                          AND weight_kg IS NULL
                      )
                  )
                ORDER BY date ASC, set_number ASC
            """, (
                exercise,
                goal["user_id"],
                goal["created_at"]
            )).fetchall()

            comparable = []
            achieved = []

            # Verifica ogni singola prestazione.
            for workout in workouts:

                workout = dict(workout)

                weight = workout["weight_kg"]
                reps = workout["reps"]

                # Se l'obiettivo richiede un carico,
                # esclude le serie senza peso valido.
                if target_weight is not None:

                    if weight is None or weight <= 0:
                        continue

                comparable.append(workout)

                # Verifica la condizione sul carico.
                weight_ok = (
                    target_weight is None
                    or weight >= target_weight
                )

                # Verifica la condizione sulle ripetizioni.
                reps_ok = (
                    target_reps is None
                    or reps >= target_reps
                )

                # Entrambe le condizioni devono essere
                # soddisfatte nella stessa serie.
                if weight_ok and reps_ok:
                    achieved.append(workout)

            # Determina lo stato dell'obiettivo.
            if achieved:
                goal["status"] = "achieved"
                goal["achievement"] = achieved[0]

            elif comparable:
                goal["status"] = "in_progress"
                goal["achievement"] = None

            else:
                goal["status"] = "not_evaluable"
                goal["achievement"] = None

            # Inizializza i valori mancanti al raggiungimento.
            goal["remaining_weight"] = None
            goal["remaining_reps"] = None

            if comparable:

                # Seleziona una prestazione di riferimento.
                if target_weight is not None and target_reps is not None:

                    # Per gli obiettivi combinati confronta
                    # le ripetizioni al carico richiesto.
                    suitable = [
                        w for w in comparable
                        if w["weight_kg"] >= target_weight
                    ]

                    if suitable:
                        best = max(
                            suitable,
                            key=lambda w: w["reps"]
                        )
                    else:
                        best = max(
                            comparable,
                            key=lambda w: (
                                w["weight_kg"], w["reps"]
                            )
                        )

                elif target_weight is not None:

                    best = max(
                        comparable,
                        key=lambda w: (
                            w["weight_kg"], w["reps"]
                        )
                    )

                else:

                    best = max(
                        comparable,
                        key=lambda w: w["reps"]
                    )

                # Se raggiunto, usa la prestazione che
                # ha effettivamente soddisfatto l'obiettivo.
                if achieved:
                    best = achieved[0]

                goal["reference_performance"] = best

                # Calcola quanto manca rispetto alla
                # prestazione di riferimento selezionata.
                if target_weight is not None:
                    goal["remaining_weight"] = round(
                        max(0, target_weight - best["weight_kg"]),
                        2
                    )

                if target_reps is not None:
                    goal["remaining_reps"] = max(
                        0, target_reps - best["reps"]
                    )

            else:
                goal["reference_performance"] = None

            results.append(goal)

    return results


def suggest_weight(exercise, min_reps=8, max_reps=12,
                   increment=2.5):
    """
    Suggerisce una progressione del carico sulla base
    dell'ultimo allenamento e della doppia progressione.
    """

    # Verifica la validita dell'intervallo di ripetizioni.
    if (
        type(min_reps) is not int
        or type(max_reps) is not int
        or min_reps <= 0
        or max_reps <= min_reps
    ):
        raise ValueError("Intervallo di ripetizioni non valido.")

    # Verifica la validita dell'incremento del carico.
    increment = float(increment)

    if not isfinite(increment) or increment <= 0:
        raise ValueError("Incremento del carico non valido.")

    # Recupera tutte le serie dell'ultimo allenamento.
    workouts = get_last_workout(exercise)

    # Inizializza il risultato del suggerimento.
    result = {
        "exercise": exercise,
        "date": None,
        "current_weight": None,
        "suggested_weight": None,
        "repetitions": [],
        "min_reps": min_reps,
        "max_reps": max_reps,
        "status": None,
        "reason": None
    }

    # Verifica la disponibilita dello storico.
    if not workouts:
        result["status"] = "insufficient_data"
        result["reason"] = "Nessun allenamento disponibile."
        return result

    # Memorizza la data dell'ultimo allenamento.
    result["date"] = workouts[0]["date"]

    # Verifica la presenza di serie anomale.
    # Non genera suggerimenti se la giornata
    # contiene prestazioni non attendibili.
    if any(
        row["reps"] <= 0
        or row["review_flag"] not in (
            None, "no_load_reported"
        )
        for row in workouts
    ):
        result["status"] = "invalid_data"
        result["reason"] = (
            "L'ultimo allenamento contiene serie anomale."
        )
        return result

    # Recupera i carichi e le ripetizioni registrate.
    weights = [
        row["weight_kg"] for row in workouts
    ]

    repetitions = [
        row["reps"] for row in workouts
    ]

    result["repetitions"] = repetitions

    # Non suggerisce un nuovo peso quando
    # tutti i carichi non sono stati riportati.
    if all(weight is None for weight in weights):
        result["status"] = "no_weight"
        result["reason"] = "Nessun carico registrato."
        return result

    # Esclude le giornate con carichi mancanti
    # o valori di carico non validi.
    if any(
        weight is None or weight <= 0
        for weight in weights
    ):
        result["status"] = "incomplete_data"
        result["reason"] = (
            "Sono presenti carichi mancanti o non validi."
        )
        return result

    # Verifica che tutte le serie siano state
    # eseguite con lo stesso carico.
    if len(set(weights)) != 1:
        result["status"] = "mixed_weights"
        result["reason"] = (
            "Sono stati utilizzati carichi differenti."
        )
        return result

    # Recupera il carico utilizzato nell'allenamento.
    current_weight = weights[0]

    result["current_weight"] = current_weight

    # Richiede almeno due serie prima di suggerire
    # una progressione automatica del peso.
    if len(workouts) < 2:
        result["status"] = "insufficient_data"
        result["reason"] = (
            "Serve piu di una serie per valutare la progressione."
        )
        return result

    # CASO 1: tutte le serie raggiungono
    # il limite superiore delle ripetizioni.
    if all(reps >= max_reps for reps in repetitions):

        result["status"] = "increase"

        result["suggested_weight"] = round(
            current_weight + increment, 2
        )

        result["reason"] = (
            "Tutte le serie hanno raggiunto "
            "il limite superiore delle ripetizioni."
        )

    # CASO 2: tutte le serie raggiungono
    # almeno il limite minimo.
    elif all(reps >= min_reps for reps in repetitions):

        result["status"] = "maintain"
        result["suggested_weight"] = current_weight

        result["reason"] = (
            "Mantieni il carico e prova ad aumentare "
            "gradualmente le ripetizioni."
        )

    # CASO 3: almeno una serie non raggiunge
    # il limite minimo delle ripetizioni.
    else:

        result["status"] = "review"

        result["reason"] = (
            "Almeno una serie non raggiunge "
            "il numero minimo di ripetizioni. "
            "Non aumentare il carico."
        )

    return result



# Esegue queste operazioni soltanto quando il file viene
# avviato direttamente, non quando viene importato da Rasa.
if __name__ == "__main__":
    create_database()
    import_workouts()
    verify_database()
