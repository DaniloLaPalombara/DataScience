
import math
import re

from datetime import date, datetime, timedelta
from typing import Any, Dict, Text

from rasa_sdk import Action, Tracker
from rasa_sdk.events import SlotSet
from rasa_sdk.forms import FormValidationAction
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.types import DomainDict

from exercise_resolver import resolve_exercise

from database import (
    save_workout,
    get_history,
    get_last_workout,
    get_personal_record,
    get_progress,
    compare_progress
)


# ============================================================
# COSTANTI
# ============================================================

# Valore utilizzato negli slot per rappresentare
# un esercizio svolto senza carico aggiuntivo.
BODYWEIGHT = "corpo libero"


# Intent associati alle funzionalità di consultazione.
CONSULTATION_INTENTS = (
    "get_history",
    "get_last_workout",
    "get_progress",
    "get_personal_record",
    "get_goal",
    "suggest_weight"
)


# ============================================================
# FUNZIONI DI INTERPRETAZIONE E VALIDAZIONE DEI DATI
# ============================================================

def parse_weight(value):
    """
    Converte il carico ricevuto in un numero decimale.
    Gestisce il punto, la virgola e l'unità di misura.
    """

    text = str(value).strip().lower()

    # Gestione degli esercizi senza carico aggiuntivo.
    if text in (
        "corpo libero",
        "a corpo libero",
        "senza peso",
        "senza carico",
        "nessun peso",
        "nessun carico"
    ):
        return BODYWEIGHT

    # Verifica il formato del valore numerico.
    match = re.fullmatch(
        r"(\d+(?:[.,]\d+)?)\s*(?:kg|chili|chilogrammi)?",
        text
    )

    if match is None:
        return None

    # Uniforma il separatore decimale.
    weight = float(match.group(1).replace(",", "."))

    # Esclude valori non finiti o non positivi.
    if not math.isfinite(weight) or weight <= 0:
        return None

    return weight


def parse_positive_integer(value, units):
    """
    Converte un valore in un intero positivo.
    Accetta anche l'eventuale unità testuale.
    """

    text = str(value).strip().lower()

    # Costruisce il pattern delle unità ammesse.
    unit_pattern = "|".join(
        re.escape(unit) for unit in units
    )

    pattern = rf"(\d+)\s*(?:{unit_pattern})?"

    match = re.fullmatch(pattern, text)

    if match is None:
        return None

    number = int(match.group(1))

    # Il valore deve essere strettamente positivo.
    if number <= 0:
        return None

    return number


def parse_workout_date(value):
    """
    Converte la data dell'allenamento nel formato ISO.
    Supporta oggi, ieri e alcuni formati numerici.
    """

    text = str(value).strip().lower()
    today = date.today()

    # Gestione delle date relative.
    if text in ("oggi", "stamattina", "questa mattina"):
        workout_date = today

    elif text == "ieri":
        workout_date = today - timedelta(days=1)

    elif text == "l'altro ieri":
        workout_date = today - timedelta(days=2)

    else:

        # Formati numerici supportati.
        formats = (
            "%Y-%m-%d",
            "%d/%m/%Y",
            "%d-%m-%Y"
        )

        workout_date = None

        # Prova i diversi formati.
        for date_format in formats:

            try:
                workout_date = datetime.strptime(
                    text, date_format
                ).date()

                break

            except ValueError:
                continue

    # Esclude date inesistenti o future.
    if workout_date is None or workout_date > today:
        return None

    # Formato utilizzato nel database SQLite.
    return workout_date.isoformat()


# ============================================================
# FUNZIONI DI RESET DEGLI SLOT
# ============================================================

def reset_workout_slots():
    """
    Svuota gli slot relativi alla registrazione
    dell'allenamento appena concluso o annullato.
    """

    return [
        SlotSet("exercise", None),
        SlotSet("weight", None),
        SlotSet("sets", None),
        SlotSet("reps", None),
        SlotSet("date", None),
        SlotSet("awaiting_workout_confirmation", False)
    ]


def reset_consultation_slots():
    """
    Svuota gli slot utilizzati durante
    le operazioni di consultazione.
    """

    return [
        SlotSet("exercise", None),
        SlotSet("limit", None),
        SlotSet("requested_operation", None)
    ]


# ============================================================
# FORMATTAZIONE DELLE VARIAZIONI DELLE PRESTAZIONI
# ============================================================

def format_progress_change(label, change, unit=""):
    """
    Costruisce la descrizione della variazione
    di un indicatore tra due allenamenti.

    Gestisce anche i valori mancanti e le
    variazioni percentuali non calcolabili.
    """

    # Verifica se il confronto è possibile.
    if change is None:
        return f"{label}: confronto non disponibile"

    # Recupera i risultati calcolati dal database.
    initial = change["initial"]
    final = change["final"]
    absolute = change["absolute_change"]
    percentage = change["percentage_change"]

    # Costruisce la descrizione della variazione.
    text = (
        f"{label}: {initial:g}{unit} -> "
        f"{final:g}{unit}"
    )

    # Mostra la variazione assoluta, se disponibile.
    if absolute is not None:
        text += f" | Variazione: {absolute:+g}{unit}"

    # Mostra la variazione percentuale.
    if percentage is not None:
        text += f" ({percentage:+.2f}%)"

    else:
        text += " (percentuale non calcolabile)"

    return text


# ============================================================
# VALIDAZIONE DEL FORM DI REGISTRAZIONE
# ============================================================

class ValidateWorkoutForm(FormValidationAction):
    """
    Valida le informazioni raccolte dal workout_form.
    """

    def name(self) -> Text:

        # Nome con cui Rasa identifica la custom action.
        return "validate_workout_form"

    def validate_exercise(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:

        # Cerca l'esercizio nel database tramite
        # il resolver sviluppato nella seconda giornata.
        matches = resolve_exercise(slot_value)

        # Nessun esercizio corrispondente.
        if len(matches) == 0:

            dispatcher.utter_message(
                text="Non ho trovato questo esercizio "
                     "nel tuo storico."
            )

            return {"exercise": None}

        # Più esercizi corrispondenti.
        if len(matches) > 1:

            options = "\n".join(
                f"- {exercise}" for exercise in matches
            )

            dispatcher.utter_message(
                text="Ho trovato più varianti. "
                     "Quale intendi?\n\n" + options
            )

            return {"exercise": None}

        # Una sola corrispondenza:
        # salva il nome canonico dell'esercizio.
        return {"exercise": matches[0]}

    def validate_weight(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:

        weight = parse_weight(slot_value)

        if weight is None:

            dispatcher.utter_message(
                text="Inserisci un carico positivo in kg "
                     "oppure scrivi corpo libero."
            )

            return {"weight": None}

        return {"weight": weight}

    def validate_sets(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:

        sets = parse_positive_integer(
            slot_value,
            ("serie", "set")
        )

        if sets is None:

            dispatcher.utter_message(
                text="Il numero di serie deve essere "
                     "un intero maggiore di zero."
            )

            return {"sets": None}

        return {"sets": sets}

    def validate_reps(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:

        reps = parse_positive_integer(
            slot_value,
            ("ripetizioni", "ripetizione", "rep", "reps")
        )

        if reps is None:

            dispatcher.utter_message(
                text="Il numero di ripetizioni deve essere "
                     "un intero maggiore di zero."
            )

            return {"reps": None}

        return {"reps": reps}

    def validate_date(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:

        workout_date = parse_workout_date(slot_value)

        if workout_date is None:

            dispatcher.utter_message(
                text="Inserisci una data valida e non futura, "
                     "ad esempio oggi, ieri oppure GG/MM/AAAA."
            )

            return {"date": None}

        return {"date": workout_date}


# ============================================================
# CONFERMA DELLA REGISTRAZIONE
# ============================================================

class ActionConfirmWorkout(Action):
    """
    Mostra il riepilogo dell'allenamento
    e richiede la conferma dell'utente.
    """

    def name(self) -> Text:
        return "action_confirm_workout"

    def run(self, dispatcher, tracker, domain):

        # Recupera i valori raccolti dal form.
        exercise = tracker.get_slot("exercise")
        weight = tracker.get_slot("weight")
        sets = tracker.get_slot("sets")
        reps = tracker.get_slot("reps")
        workout_date = tracker.get_slot("date")

        # Distingue il corpo libero dal carico numerico.
        if weight == BODYWEIGHT:
            weight_text = "Corpo libero"

        else:
            weight_text = f"{weight} kg"

        # Mostra il riepilogo prima della registrazione.
        dispatcher.utter_message(
            text=(
                "Confermi la registrazione di questo allenamento?\n\n"
                f"Esercizio: {exercise}\n"
                f"Carico: {weight_text}\n"
                f"Serie: {sets}\n"
                f"Ripetizioni per serie: {reps}\n"
                f"Data: {workout_date}\n\n"
                "Rispondi sì oppure no."
            )
        )

        # Segnala che il chatbot attende una conferma.
        return [
            SlotSet("awaiting_workout_confirmation", True)
        ]


# ============================================================
# SALVATAGGIO DELL'ALLENAMENTO
# ============================================================

class ActionSaveWorkout(Action):
    """
    Registra l'allenamento nel database SQLite
    dopo la conferma dell'utente.
    """

    def name(self) -> Text:
        return "action_save_workout"

    def run(self, dispatcher, tracker, domain):

        # Controlla che esista una registrazione
        # effettivamente in attesa di conferma.
        if tracker.get_slot(
            "awaiting_workout_confirmation"
        ) is not True:

            dispatcher.utter_message(
                text="Non ci sono allenamenti da confermare."
            )

            return []

        # Recupera e ricontrolla i valori degli slot.
        exercise = tracker.get_slot("exercise")

        weight = parse_weight(
            tracker.get_slot("weight")
        )

        sets = parse_positive_integer(
            tracker.get_slot("sets"),
            ("serie", "set")
        )

        reps = parse_positive_integer(
            tracker.get_slot("reps"),
            ("ripetizioni", "ripetizione", "rep", "reps")
        )

        workout_date = parse_workout_date(
            tracker.get_slot("date")
        )

        matches = resolve_exercise(exercise)

        # Impedisce il salvataggio di dati incompleti
        # oppure non validi.
        if (
            len(matches) != 1
            or weight is None
            or sets is None
            or reps is None
            or workout_date is None
        ):

            dispatcher.utter_message(
                text="I dati non sono validi. "
                     "L'allenamento non è stato registrato."
            )

            return reset_workout_slots()

        # Utilizza il nome canonico dell'esercizio.
        exercise = matches[0]

        # Converte il corpo libero in NULL per SQLite.
        weight_kg = None if weight == BODYWEIGHT else weight

        try:

            # Richiama la funzione sviluppata
            # durante la prima giornata.
            save_workout(
                exercise=exercise,
                weight_kg=weight_kg,
                reps=reps,
                sets=sets,
                date=workout_date
            )

        except Exception as error:

            # Mostra l'errore nel terminale dell'action server.
            print(f"Errore registrazione allenamento: {error}")

            dispatcher.utter_message(
                text="Si è verificato un errore durante "
                     "la registrazione dell'allenamento."
            )

            return reset_workout_slots()

        # Prepara il carico da mostrare all'utente.
        if weight == BODYWEIGHT:
            weight_text = "Corpo libero"

        else:
            weight_text = f"{weight} kg"

        # Comunica l'avvenuta registrazione.
        dispatcher.utter_message(
            text=(
                "Allenamento registrato correttamente!\n\n"
                f"Esercizio: {exercise}\n"
                f"Carico: {weight_text}\n"
                f"Serie registrate: {sets}\n"
                f"Ripetizioni per serie: {reps}\n"
                f"Data: {workout_date}"
            )
        )

        # Prepara il chatbot per una nuova richiesta.
        return reset_workout_slots()


# ============================================================
# ANNULLAMENTO DELLA REGISTRAZIONE
# ============================================================

class ActionCancelWorkout(Action):
    """
    Annulla la registrazione senza modificare
    il database e svuota gli slot.
    """

    def name(self) -> Text:
        return "action_cancel_workout"

    def run(self, dispatcher, tracker, domain):

        dispatcher.utter_message(
            text="Operazione annullata. "
                 "Nessun allenamento è stato registrato."
        )

        return reset_workout_slots()


# ============================================================
# PREPARAZIONE DELLE OPERAZIONI DI CONSULTAZIONE
# ============================================================

class ActionPrepareConsultation(Action):
    """
    Memorizza l'operazione richiesta dall'utente
    prima dell'attivazione dell'exercise_form.
    """

    def name(self) -> Text:
        return "action_prepare_consultation"

    def run(self, dispatcher, tracker, domain):

        # Recupera l'intent riconosciuto dal modello NLU.
        operation = tracker.latest_message.get(
            "intent", {}
        ).get("name")

        # Verifica che l'operazione sia supportata.
        if operation not in CONSULTATION_INTENTS:

            dispatcher.utter_message(
                text="Non ho riconosciuto "
                     "l'operazione richiesta."
            )

            return reset_consultation_slots()

        # Memorizza l'operazione negli slot.
        return [
            SlotSet("requested_operation", operation)
        ]


# ============================================================
# VALIDAZIONE DEL FORM DI CONSULTAZIONE
# ============================================================

class ValidateExerciseForm(FormValidationAction):
    """
    Valida l'esercizio richiesto durante
    le operazioni di consultazione.
    """

    def name(self) -> Text:
        return "validate_exercise_form"

    def validate_exercise(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:

        # Riutilizza la validazione già implementata
        # per la registrazione degli allenamenti.
        validator = ValidateWorkoutForm()

        return validator.validate_exercise(
            slot_value,
            dispatcher,
            tracker,
            domain
        )


# ============================================================
# ANNULLAMENTO DELLA CONSULTAZIONE
# ============================================================

class ActionCancelConsultation(Action):
    """
    Annulla la richiesta di consultazione
    e svuota gli slot associati.
    """

    def name(self) -> Text:
        return "action_cancel_consultation"

    def run(self, dispatcher, tracker, domain):

        dispatcher.utter_message(
            text="Consultazione annullata."
        )

        return reset_consultation_slots()


# ============================================================
# ESECUZIONE DELLE OPERAZIONI DI CONSULTAZIONE
# ============================================================

class ActionExecuteConsultation(Action):
    """
    Esegue l'operazione di consultazione richiesta
    dall'utente dopo la validazione dell'esercizio.
    """

    def name(self) -> Text:
        return "action_execute_consultation"

    def run(self, dispatcher, tracker, domain):

        # Recupera l'operazione originariamente richiesta.
        operation = tracker.get_slot("requested_operation")

        # Recupera l'esercizio selezionato.
        exercise = tracker.get_slot("exercise")

        # Verifica nuovamente l'esistenza dell'esercizio.
        matches = resolve_exercise(exercise)

        if len(matches) != 1:

            dispatcher.utter_message(
                text="Non è stato possibile identificare "
                     "l'esercizio richiesto."
            )

            return reset_consultation_slots()

        # Utilizza il nome canonico dell'esercizio.
        exercise = matches[0]

        try:

            # =================================================
            # CONSULTAZIONE DELLO STORICO
            # E RECUPERO DELL'ULTIMO ALLENAMENTO
            # =================================================

            if operation in (
                "get_history",
                "get_last_workout"
            ):

                if operation == "get_history":

                    # Recupera il numero di giornate richieste.
                    raw_limit = tracker.get_slot("limit")

                    # Utilizza cinque giornate come valore
                    # predefinito.
                    if raw_limit is None:

                        limit = 5

                    else:

                        limit = parse_positive_integer(
                            raw_limit,
                            (
                                "giornate",
                                "sessioni",
                                "allenamenti"
                            )
                        )

                        if limit is None:

                            dispatcher.utter_message(
                                text="Il numero di giornate "
                                     "deve essere un intero "
                                     "positivo."
                            )

                            return reset_consultation_slots()

                    # Recupera lo storico dell'esercizio.
                    history = get_history(
                        exercise,
                        limit=limit
                    )

                    title = f"Storico allenamenti: {exercise}"

                else:

                    # Recupera soltanto l'ultima giornata.
                    history = get_last_workout(exercise)

                    title = f"Ultimo allenamento: {exercise}"

                # Verifica la presenza di allenamenti.
                if not history:

                    dispatcher.utter_message(
                        text=f"Non risultano allenamenti "
                             f"registrati per {exercise}."
                    )

                    return reset_consultation_slots()

                # Prepara il messaggio iniziale.
                lines = [title]

                # Mostra il numero di giornate soltanto
                # durante la consultazione dello storico.
                if operation == "get_history":

                    days = len({
                        row["date"] for row in history
                    })

                    lines.append(
                        f"Giornate visualizzate: {days}"
                    )

                lines.append("")

                # Memorizza la data elaborata.
                current_day = None

                # Scorre le serie restituite dal database.
                for row in history:

                    # Inserisce una nuova intestazione
                    # quando cambia la giornata.
                    if row["date"] != current_day:

                        current_day = row["date"]

                        formatted_date = datetime.strptime(
                            current_day,
                            "%Y-%m-%d"
                        ).strftime("%d/%m/%Y")

                        lines.append(f"Data: {formatted_date}")

                    # Recupera il carico della serie.
                    weight = row["weight_kg"]

                    # Gestisce i carichi non registrati.
                    if weight is None:

                        weight_text = "Carico non registrato"

                    else:

                        weight_text = f"{weight:g} kg"

                    # Aggiunge la descrizione della serie.
                    lines.append(
                        f"  Serie {row['set_number']}: "
                        f"{weight_text} - "
                        f"{row['reps']} ripetizioni"
                    )

                # Invia il risultato all'utente.
                dispatcher.utter_message(
                    text="\n".join(lines)
                )

            # =================================================
            # CONSULTAZIONE DEI RECORD PERSONALI
            # =================================================

            elif operation == "get_personal_record":

                # Recupera i record dell'esercizio.
                records = get_personal_record(exercise)

                # Separa il record di carico da quello
                # di ripetizioni senza carico registrato.
                weight_record = records["weight_record"]
                reps_record = records["reps_record"]

                # Verifica la presenza di almeno un record.
                if weight_record is None and reps_record is None:

                    dispatcher.utter_message(
                        text=f"Non risultano record personali "
                             f"validi per {exercise}."
                    )

                    return reset_consultation_slots()

                # Prepara l'intestazione.
                lines = [
                    f"Record personali: {exercise}",
                    ""
                ]

                # RECORD DI CARICO
                if weight_record is not None:

                    record_date = datetime.strptime(
                        weight_record["date"],
                        "%Y-%m-%d"
                    ).strftime("%d/%m/%Y")

                    lines.extend([
                        "Record di carico:",
                        f"Carico: {weight_record['weight_kg']:g} kg",
                        f"Ripetizioni: {weight_record['reps']}",
                        f"Serie: {weight_record['set_number']}",
                        f"Data: {record_date}"
                    ])

                else:

                    lines.append(
                        "Record di carico non disponibile."
                    )

                lines.append("")

                # RECORD DI RIPETIZIONI
                if reps_record is not None:

                    record_date = datetime.strptime(
                        reps_record["date"],
                        "%Y-%m-%d"
                    ).strftime("%d/%m/%Y")

                    lines.extend([
                        "Record di ripetizioni "
                        "senza carico registrato:",
                        f"Ripetizioni: {reps_record['reps']}",
                        f"Serie: {reps_record['set_number']}",
                        f"Data: {record_date}"
                    ])

                else:

                    lines.append(
                        "Record di ripetizioni senza "
                        "carico registrato non disponibile."
                    )

                # Invia i record personali all'utente.
                dispatcher.utter_message(
                    text="\n".join(lines)
                )

            # =================================================
            # ANALISI DEI PROGRESSI
            # =================================================

            elif operation == "get_progress":

                # Recupera il numero di giornate richieste.
                raw_limit = tracker.get_slot("limit")

                # Utilizza cinque giornate come valore
                # predefinito.
                if raw_limit is None:

                    limit = 5

                else:

                    limit = parse_positive_integer(
                        raw_limit,
                        (
                            "giornate",
                            "sessioni",
                            "allenamenti"
                        )
                    )

                    if limit is None:

                        dispatcher.utter_message(
                            text="Il numero di giornate "
                                 "deve essere un intero "
                                 "positivo."
                        )

                        return reset_consultation_slots()

                # Recupera gli indicatori giornalieri.
                progress = get_progress(
                    exercise,
                    limit=limit
                )

                # Verifica la disponibilità dei dati.
                if not progress:

                    dispatcher.utter_message(
                        text=f"Non risultano allenamenti "
                             f"registrati per {exercise}."
                    )

                    return reset_consultation_slots()

                # Prepara il messaggio iniziale.
                lines = [
                    f"Analisi dei progressi: {exercise}",
                    f"Giornate analizzate: {len(progress)}",
                    ""
                ]

                # Mostra gli indicatori di ogni giornata.
                for row in progress:

                    formatted_date = datetime.strptime(
                        row["date"],
                        "%Y-%m-%d"
                    ).strftime("%d/%m/%Y")

                    # Recupera gli indicatori giornalieri.
                    max_weight = row["max_weight"]
                    volume = row["volume"]

                    # Gestisce il carico massimo mancante.
                    if max_weight is None:
                        weight_text = "Non disponibile"

                    else:
                        weight_text = f"{max_weight:g} kg"

                    # Gestisce il volume mancante.
                    if volume is None:
                        volume_text = "Non disponibile"

                    else:
                        volume_text = (
                            f"{volume:g} kg x ripetizioni"
                        )

                    lines.extend([
                        f"Data: {formatted_date}",
                        f"  Carico massimo: {weight_text}",
                        f"  Volume: {volume_text}",
                        f"  Ripetizioni: {row['total_reps']}",
                        f"  Serie: {row['total_sets']}"
                    ])

                    # Evidenzia la presenza di serie
                    # senza carico numerico registrato.
                    if row["sets_without_weight"] > 0:

                        lines.append(
                            "  Serie senza carico registrato: "
                            f"{row['sets_without_weight']}"
                        )

                        # Se sono presenti sia serie con carico
                        # sia serie senza carico, il volume
                        # riguarda solo i carichi disponibili.
                        if volume is not None:
                            lines.append(
                                "  Volume calcolato soltanto "
                                "sui carichi disponibili."
                            )

                    lines.append("")

                # Sono necessarie almeno due giornate
                # per effettuare un confronto temporale.
                if len(progress) >= 2:

                    comparison = compare_progress(
                        exercise,
                        limit=limit
                    )

                    if comparison:

                        first_date = datetime.strptime(
                            comparison["first_date"],
                            "%Y-%m-%d"
                        ).strftime("%d/%m/%Y")

                        last_date = datetime.strptime(
                            comparison["last_date"],
                            "%Y-%m-%d"
                        ).strftime("%d/%m/%Y")

                        lines.extend([
                            "CONFRONTO DELLE PRESTAZIONI",
                            f"Dal {first_date} al {last_date}",
                            ""
                        ])

                        # Confronto del carico massimo.
                        lines.append(
                            format_progress_change(
                                "Carico massimo",
                                comparison["weight_change"],
                                " kg"
                            )
                        )

                        # Confronto del volume.
                        lines.append(
                            format_progress_change(
                                "Volume",
                                comparison["volume_change"]
                            )
                        )

                        # Confronto delle ripetizioni.
                        lines.append(
                            format_progress_change(
                                "Ripetizioni totali",
                                comparison["reps_change"]
                            )
                        )

                        # Confronto del numero di serie.
                        lines.append(
                            format_progress_change(
                                "Serie totali",
                                comparison["sets_change"]
                            )
                        )

                        lines.extend([
                            "",
                            "Le variazioni confrontano la prima "
                            "e l'ultima giornata del periodo.",
                            "Non rappresentano una valutazione "
                            "complessiva della forza."
                        ])

                else:

                    lines.append(
                        "È necessaria almeno un'altra giornata "
                        "per confrontare le prestazioni."
                    )

                # Invia il risultato all'utente.
                dispatcher.utter_message(
                    text="\n".join(lines)
                )

            # =================================================
            # FUNZIONALITÀ NON ANCORA IMPLEMENTATE
            # =================================================

            else:

                dispatcher.utter_message(
                    text="Questa funzionalità "
                         "non è ancora disponibile."
                )

        except Exception as error:

            # Registra eventuali errori nel terminale
            # dell'action server.
            print(f"Errore durante la consultazione: {error}")

            dispatcher.utter_message(
                text="Si è verificato un errore "
                     "durante la consultazione dei dati."
            )

        # Svuota gli slot dopo la consultazione.
        return reset_consultation_slots()
