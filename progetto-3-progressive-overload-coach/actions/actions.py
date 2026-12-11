import json
import math
import re

from datetime import date, datetime, timedelta
from typing import Any, Dict, Text, List

from rasa_sdk import Action, Tracker
from rasa_sdk.events import SlotSet
from rasa_sdk.forms import FormValidationAction
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.types import DomainDict

from exercise_resolver import resolve_exercise, find_exercise_in_message

from database import (
    save_workout,
    get_muscle_groups,
    valid_new_exercise_name,
    get_history,
    get_last_workout,
    get_personal_record,
    get_progress,
    compare_progress,
    save_goal,
    get_goal,
    suggest_weight
)


# ============================================================
# COSTANTI
# ============================================================

# Rappresentazione di un allenamento senza carico aggiuntivo.
BODYWEIGHT = "corpo libero"

# Valore interno: il gruppo è già noto per un esercizio esistente.
EXISTING_EXERCISE = "__existing__"

# Conferme testuali esplicite: una predizione NLU non basta a salvare.
EXPLICIT_CONFIRMATIONS = {
    "/affirm", "sì", "si", "confermo", "va bene", "certo", "esatto",
    "corretto", "sì confermo", "si confermo", "procedi pure",
    "assolutamente sì", "assolutamente si", "ok confermato", "è giusto", "ok"
}


def is_explicit_confirmation(tracker):
    text = tracker.latest_message.get("text") or ""
    return " ".join(text.casefold().strip().rstrip(".!").split()) in EXPLICIT_CONFIRMATIONS


def workout_exercise_data(exercise, group):
    """Ricontrolla nome e gruppo prima del riepilogo e del salvataggio."""
    matches = resolve_exercise(exercise)
    if group == EXISTING_EXERCISE and len(matches) == 1:
        return matches[0], None
    if not matches and valid_new_exercise_name(exercise) and group in get_muscle_groups():
        return exercise, group
    return None


# Intent associati alle operazioni di consultazione.
CONSULTATION_INTENTS = (
    "get_history",
    "get_last_workout",
    "get_progress",
    "get_personal_record",
    "get_goal",
    "suggest_weight"
)


# ============================================================
# INTERPRETAZIONE E VALIDAZIONE DEI DATI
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
    match = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(?:kg|chili|chilogrammi)?", text)

    if match is None:
        return None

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

    unit_pattern = "|".join(re.escape(unit) for unit in units)

    pattern = rf"(\d+)\s*(?:{unit_pattern})?"

    match = re.fullmatch(pattern, text)

    if match is None:
        return None

    number = int(match.group(1))

    if number <= 0:
        return None

    return number


def parse_workout_date(value):
    """
    Converte la data dell'allenamento nel formato ISO.
    Supporta date relative e numeriche.
    """

    text = str(value).strip().lower()
    today = date.today()

    if text in ("oggi", "stamattina", "questa mattina"):
        workout_date = today
    elif text == "ieri":
        workout_date = today - timedelta(days=1)
    elif text == "l'altro ieri":
        workout_date = today - timedelta(days=2)
    else:
        formats = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")

        workout_date = None

        for date_format in formats:
            try:
                workout_date = datetime.strptime(text, date_format).date()

                break
            except ValueError:
                continue

    # Esclude date inesistenti o future.
    if workout_date is None or workout_date > today:
        return None

    return workout_date.isoformat()


def parse_goal_weight(value):
    """
    Valida il carico relativo a un obiettivo.
    A differenza della registrazione di un allenamento,
    il carico obiettivo deve essere numerico e positivo.
    """

    weight = parse_weight(value)

    if weight is None or weight == BODYWEIGHT:
        return None

    return weight


def validate_goal_data(exercise, raw_weight, raw_reps):
    """Valida un obiettivo prima della conferma e prima del salvataggio.

    Restituisce il nome canonico e i valori numerici, oppure None.
    Almeno un requisito deve essere presente; un requisito fornito ma
    non valido non può essere ignorato trasformandolo in un valore assente.
    """
    matches = resolve_exercise(exercise)
    target_weight = parse_goal_weight(raw_weight) if raw_weight is not None else None
    target_reps = (
        parse_positive_integer(raw_reps, ("ripetizioni", "ripetizione", "rep", "reps"))
        if raw_reps is not None else None
    )
    if (
        len(matches) != 1
        or (raw_weight is not None and target_weight is None)
        or (raw_reps is not None and target_reps is None)
        or (target_weight is None and target_reps is None)
    ):
        return None
    return matches[0], target_weight, target_reps


# ============================================================
# RESET DEGLI SLOT
# ============================================================

def reset_workout_slots():
    """
    Svuota gli slot relativi alla registrazione
    dell'allenamento concluso o annullato.
    """

    return [
        SlotSet("exercise", None),
        SlotSet("new_muscle_group", None),
        SlotSet("weight", None),
        SlotSet("sets", None),
        SlotSet("reps", None),
        SlotSet("date", None),
        SlotSet("limit", None),
        SlotSet("target_weight", None),
        SlotSet("target_reps", None),
        SlotSet("goal_target", None),
        SlotSet("pending_workout", None),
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
        SlotSet("requested_operation", None),
        SlotSet("target_weight", None),
        SlotSet("target_reps", None),
        SlotSet("goal_target", None)
    ]


def reset_goal_slots():
    """
    Svuota gli slot utilizzati durante
    la registrazione di un obiettivo.
    """

    return [
        SlotSet("exercise", None),
        SlotSet("target_weight", None),
        SlotSet("target_reps", None),
        SlotSet("goal_target", None),
        SlotSet("pending_goal", None),
        SlotSet("awaiting_goal_confirmation", False),
        SlotSet("weight", None),
        SlotSet("sets", None),
        SlotSet("reps", None),
        SlotSet("date", None),
        SlotSet("limit", None),
        SlotSet("requested_operation", None)
    ]


# ============================================================
# FORMATTAZIONE DELLE RISPOSTE
# ============================================================

def format_progress_change(label, change, unit=""):
    """
    Costruisce la descrizione della variazione
    di un indicatore tra due allenamenti.
    """

    if change is None:
        return f"{label}: confronto non disponibile"

    initial = change["initial"]
    final = change["final"]
    absolute = change["absolute_change"]
    percentage = change["percentage_change"]

    if initial is None or final is None:
        return f"{label}: confronto non disponibile"

    text = (f"{label}: {initial:g}{unit} -> " f"{final:g}{unit}")

    if absolute is not None:
        text += f" | Variazione: {absolute:+g}{unit}"

    if percentage is not None:
        text += f" ({percentage:+.2f}%)"
    else:
        text += " (percentuale non calcolabile)"

    return text


def format_date(value):
    """
    Converte una data ISO nel formato italiano.
    """

    return datetime.strptime(value, "%Y-%m-%d").strftime("%d/%m/%Y")


def format_weight(value):
    """
    Mostra il carico numerico senza interpretare
    automaticamente i valori mancanti come corpo libero.
    """

    if value is None:
        return "Carico non registrato"

    return f"{value:g} kg"


def confirmation_buttons():
    """Restituisce i pulsanti condivisi da allenamenti e obiettivi."""
    return [
        {"title": "✅ Conferma", "payload": "/affirm"},
        {"title": "❌ Annulla", "payload": "/deny"}
    ]


def workout_description(exercise, weight, sets, reps, workout_date,
                        *, new_group=None):
    """Costruisce il riepilogo in un formato leggibile su Telegram."""
    weight_text = "Corpo libero" if weight == BODYWEIGHT else format_weight(weight)
    lines = [f"🏋️ Esercizio: {exercise}"]
    if new_group is not None:
        lines.append(f"🆕 Gruppo muscolare: {new_group.title()}")
    lines.extend([
        f"⚖️ Carico: {weight_text}",
        f"🔁 Serie: {sets} × {reps} ripetizioni",
        f"📅 Data: {format_date(workout_date)}"
    ])
    return "\n".join(lines)


def goal_description(exercise, target_weight, target_reps):
    """
    Costruisce il riepilogo di un obiettivo.
    Mostra esclusivamente i requisiti specificati.
    """

    lines = [f"🏋️ Esercizio: {exercise}"]

    if target_weight is not None:
        lines.append(f"⚖️ Carico obiettivo: {target_weight:g} kg")

    if target_reps is not None:
        lines.append(f"🔁 Ripetizioni obiettivo: {target_reps}")

    return "\n".join(lines)


# ============================================================
# VALIDAZIONE DEL WORKOUT FORM
# ============================================================

class ValidateWorkoutForm(FormValidationAction):
    def name(self) -> Text:
        return "validate_workout_form"

    def validate_exercise(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict,
        *, allow_new=True
    ) -> Dict[Text, Any]:
        # Una risposta al form può contenere un nome non visto durante il training.
        raw = tracker.latest_message.get("text") or ""
        requested = tracker.get_slot("requested_slot") == "exercise"
        if requested and not raw.startswith("/"):
            # Usa il nome completo se noto, senza dipendere da un'entità parziale.
            if resolve_exercise(raw) or raw.casefold().startswith("nuovo:"):
                slot_value = raw

        value = str(slot_value).strip()
        explicit_new = allow_new and value.casefold().startswith("nuovo:")
        if explicit_new:
            value = " ".join(value.split(":", 1)[1].split())

        matches = resolve_exercise(value)
        if not matches and allow_new:
            # Un nome nuovo richiede una scelta esplicita, non viene salvato per errore.
            if explicit_new:
                if valid_new_exercise_name(value):
                    return {"exercise": value, "new_muscle_group": None}
                dispatcher.utter_message(text="⚠️ Il nome non è valido. Scrivi nuovo: seguito dal nome dell'esercizio.")
            elif requested and not raw.startswith("/"):
                name = " ".join(raw.split())
                if valid_new_exercise_name(name) and not resolve_exercise(name):
                    payload = "/inform" + json.dumps({"exercise": "nuovo: " + name}, ensure_ascii=False, separators=(",", ":"))
                    buttons = ([{"title": "➕ Aggiungi esercizio", "payload": payload},
                                {"title": "❌ Annulla", "payload": "/cancel"}]
                               if len(payload.encode("utf-8")) <= 64 else [])
                    # Le istruzioni testuali servono solo se il nome è troppo
                    # lungo per essere trasmesso tramite un pulsante Telegram.
                    text = f"🔍 Non ho trovato {name} nel tuo storico.\nVuoi aggiungerlo?"
                    if not buttons:
                        text += f"\nScrivi nuovo: {name}, indica un altro esercizio oppure scrivi annulla."
                    dispatcher.utter_message(text=text, buttons=buttons)
                else:
                    dispatcher.utter_message(text="🔍 Non riconosco questo esercizio. Scrivimi il nome completo.")
            else:
                dispatcher.utter_message(text="🔍 Non riconosco questo esercizio. Scrivimi il nome completo; se è nuovo, puoi usare nuovo: nome dell'esercizio.")
            return {"exercise": None, "new_muscle_group": None}

        if not matches:
            dispatcher.utter_message(text="🔍 Non ho trovato questo esercizio nel tuo storico. Prova con il nome completo.")
            return {"exercise": None}

        # Gestisce gli esercizi con più varianti.
        if len(matches) > 1:
            buttons = []
            text_only = []

            for exercise in matches:
                # Trasmette l'intent inform e il nome canonico.
                payload = "/inform" + json.dumps(
                    {"exercise": exercise},
                    ensure_ascii=False,
                    separators=(",", ":")
                )

                # Telegram limita le callback dei pulsanti inline a 64 byte.
                if len(payload.encode("utf-8")) <= 64:
                    buttons.append({
                        "title": exercise,
                        "payload": payload
                    })

                else:
                    text_only.append(exercise)

            # Mostra per iscritto soltanto le varianti senza pulsante,
            # così anche i nomi con payload troppo lunghi restano selezionabili.
            text = "🔍 Ho trovato più varianti! Quale intendevi?"
            if text_only:
                text += "\n\nPuoi anche scrivere il nome di una di queste varianti:\n"
                text += "\n".join(f"- {exercise}" for exercise in text_only)
            dispatcher.utter_message(text=text, buttons=buttons)
            return {"exercise": None, "new_muscle_group": None} if allow_new else {"exercise": None}

        # Un esercizio già noto non richiede un altro gruppo muscolare.
        if allow_new:
            if explicit_new:
                dispatcher.utter_message(
                    text=f"ℹ️ {matches[0]} è già presente nel tuo storico!\n"
                         "Continuiamo con la registrazione dell'allenamento. 💪"
                )
            return {"exercise": matches[0], "new_muscle_group": EXISTING_EXERCISE}
        return {"exercise": matches[0]}

    def validate_new_muscle_group(self, slot_value, dispatcher, tracker, domain):
        if slot_value == EXISTING_EXERCISE and len(resolve_exercise(tracker.get_slot("exercise"))) == 1:
            return {"new_muscle_group": EXISTING_EXERCISE}
        groups = get_muscle_groups()
        # Il gruppo deve corrispondere a una categoria del dataset.
        # I pulsanti forniscono l'entità; una risposta testuale può indicare il nome.
        value = str(slot_value).strip().casefold()
        raw = (tracker.latest_message.get("text") or "").strip().casefold()
        if any(group.casefold() == raw for group in groups):
            value = raw
        matches = [group for group in groups if group.casefold() == value]
        if len(matches) != 1:
            dispatcher.utter_message(text="⚠️ Scegli uno dei gruppi muscolari proposti, così registriamo l'esercizio nella categoria corretta.")
            return {"new_muscle_group": None}
        return {"new_muscle_group": matches[0]}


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
                text="⚠️ Il carico deve essere positivo. Inseriscilo in kg "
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
        sets = parse_positive_integer(slot_value, ("serie", "set"))

        if sets is None:
            dispatcher.utter_message(
                text="⚠️ Il numero di serie deve essere "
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
        reps = parse_positive_integer(slot_value, ("ripetizioni", "ripetizione", "rep", "reps"))

        if reps is None:
            dispatcher.utter_message(
                text="⚠️ Il numero di ripetizioni deve essere "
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
                text="📅 Mi serve una data valida e non futura, "
                     "ad esempio oggi, ieri oppure GG/MM/AAAA."
            )

            return {"date": None}

        return {"date": workout_date}


class ActionAskWorkoutGroup(Action):
    """Mostra le categorie del database solo quando serve un nuovo gruppo."""
    def name(self) -> Text:
        return "action_ask_workout_form_new_muscle_group"

    def run(self, dispatcher, tracker, domain):
        groups = get_muscle_groups()
        buttons = []
        text_only = []
        for group in groups:
            payload = "/inform" + json.dumps({"muscle_group": group}, ensure_ascii=False, separators=(",", ":"))
            if len(payload.encode("utf-8")) <= 64:
                buttons.append({"title": group.title(), "payload": payload})
            else:
                text_only.append(group.title())

        # Le categorie già visualizzate nei pulsanti non vengono ripetute.
        text = "🎯 A quale gruppo muscolare appartiene il nuovo esercizio?"
        if text_only:
            text += "\nPuoi anche scrivere: " + ", ".join(text_only)
        dispatcher.utter_message(text=text, buttons=buttons)
        return []


# ============================================================
# CONFERMA DELLA REGISTRAZIONE
# ============================================================

class ActionConfirmWorkout(Action):
    def name(self) -> Text:
        return "action_confirm_workout"

    def run(self, dispatcher, tracker, domain):
        # Recupera i dati raccolti dal form.
        exercise = tracker.get_slot("exercise")
        weight = tracker.get_slot("weight")
        sets = tracker.get_slot("sets")
        reps = tracker.get_slot("reps")
        workout_date = tracker.get_slot("date")

        group = tracker.get_slot("new_muscle_group")
        validated = workout_exercise_data(exercise, group)
        weight = parse_weight(weight)
        sets = parse_positive_integer(sets, ("serie", "set"))
        reps = parse_positive_integer(reps, ("ripetizioni", "ripetizione", "rep", "reps"))
        workout_date = parse_workout_date(workout_date)
        if (validated is None or weight is None or sets is None
                or reps is None or workout_date is None):
            dispatcher.utter_message(text="⚠️ Non posso confermare questi dati. Scrivi annulla e riprova: non ho salvato nulla.")
            return [SlotSet("pending_workout", None), SlotSet("awaiting_workout_confirmation", True)]
        exercise, new_group = validated

        # Conserva una copia dei dati mostrati all'utente.
        pending_workout = {
            "exercise": exercise,
            "weight": weight,
            "sets": sets,
            "reps": reps,
            "date": workout_date,
            "new_muscle_group": group
        }

        dispatcher.utter_message(
            text=(
                "📝 Ecco il riepilogo del tuo allenamento!\n\n"
                + workout_description(exercise, weight, sets, reps, workout_date, new_group=new_group)
                + ("\n\nIl nuovo esercizio sarà aggiunto allo storico." if new_group else "")
                + "\n\nÈ tutto corretto?"
            ),
            buttons=confirmation_buttons()
        )

        return [
            SlotSet("pending_workout", pending_workout),
            SlotSet("awaiting_workout_confirmation", True)
        ]


# ============================================================
# SALVATAGGIO DELL'ALLENAMENTO
# ============================================================

class ActionSaveWorkout(Action):
    def name(self) -> Text:
        return "action_save_workout"

    def run(self, dispatcher, tracker, domain):
        if tracker.get_slot("awaiting_workout_confirmation") is not True:
            dispatcher.utter_message(text="Non ci sono allenamenti da confermare.")

            return []

        # La classificazione affirm da sola non autorizza la scrittura.
        if not is_explicit_confirmation(tracker):
            dispatcher.utter_message(text="⚠️ Non ho ricevuto una conferma esplicita. Ho annullato l'operazione senza salvare nulla. Riprova e usa il pulsante Conferma oppure scrivi sì.")
            return reset_workout_slots()

        # Recupera la copia dei dati confermati.
        pending_workout = tracker.get_slot("pending_workout")

        if not isinstance(pending_workout, dict):
            dispatcher.utter_message(
                text="Non sono disponibili i dati "
                     "dell'allenamento da confermare."
            )

            return reset_workout_slots()

        # Ricontrolla i valori prima del salvataggio.
        exercise = pending_workout.get("exercise")

        weight = parse_weight(pending_workout.get("weight"))

        sets = parse_positive_integer(pending_workout.get("sets"), ("serie", "set"))

        reps = parse_positive_integer(
            pending_workout.get("reps"),
            ("ripetizioni", "ripetizione", "rep", "reps")
        )

        workout_date = parse_workout_date(pending_workout.get("date"))

        validated = workout_exercise_data(exercise, pending_workout.get("new_muscle_group"))

        if (validated is None or weight is None or sets is None
                or reps is None or workout_date is None):
            dispatcher.utter_message(text="⚠️ I dati non sono validi. Non ho registrato l'allenamento.")
            return reset_workout_slots()

        exercise, new_group = validated

        # Il corpo libero viene memorizzato come NULL.
        weight_kg = None if weight == BODYWEIGHT else weight

        try:
            save_workout(
                exercise=exercise,
                weight_kg=weight_kg,
                reps=reps,
                sets=sets,
                date=workout_date,
                new_muscle_group=new_group
            )
        except Exception as error:
            print(f"Errore registrazione allenamento: {error}")

            dispatcher.utter_message(
                text="⚠️ Non sono riuscito a registrare l’allenamento. Riprova tra poco."
            )

            return reset_workout_slots()

        dispatcher.utter_message(
            text=(
                "✅ Allenamento registrato! Ottimo lavoro, ho aggiornato il tuo storico. 💪\n\n"
                + workout_description(exercise, weight, sets, reps, workout_date, new_group=new_group)
                + ("\n\n🆕 Il nuovo esercizio è ora disponibile anche nelle consultazioni." if new_group else "")
            )
        )

        return reset_workout_slots()


# ============================================================
# ANNULLAMENTO DELL'ALLENAMENTO
# ============================================================

class ActionCancelWorkout(Action):
    def name(self) -> Text:
        return "action_cancel_workout"

    def run(self, dispatcher, tracker, domain):
        dispatcher.utter_message(
            text="👌 Nessun problema, ho annullato l’operazione. "
                 "Nessun allenamento è stato registrato."
        )

        return reset_workout_slots()


# ============================================================
# PREPARAZIONE DELLA CONSULTAZIONE
# ============================================================

class ActionPrepareConsultation(Action):
    def name(self) -> Text:
        return "action_prepare_consultation"

    def run(self, dispatcher, tracker, domain):
        operation = tracker.latest_message.get("intent", {}).get("name")

        if operation not in CONSULTATION_INTENTS:
            dispatcher.utter_message(text="Non ho riconosciuto " "l'operazione richiesta.")

            return reset_consultation_slots()

        # Conserva l'intent originario della richiesta.
        events = [SlotSet("requested_operation", operation)]

        # Se il modello non ha estratto un esercizio valido, cerca il nome
        # nella frase usando il vocabolario aggiornato del database.
        # Il form effettuerà comunque la normale validazione dell'esercizio.
        if not resolve_exercise(tracker.get_slot("exercise")):
            text = tracker.latest_message.get("text") or ""
            exercise = find_exercise_in_message(text)
            if exercise is not None:
                events.append(SlotSet("exercise", exercise))

        return events


# ============================================================
# VALIDAZIONE DEL FORM DI CONSULTAZIONE
# ============================================================

class ValidateExerciseForm(FormValidationAction):
    def name(self) -> Text:
        return "validate_exercise_form"

    def validate_exercise(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:
        # Riutilizza la validazione del workout form.
        return ValidateWorkoutForm().validate_exercise(slot_value, dispatcher, tracker, domain, allow_new=False)


# ============================================================
# ANNULLAMENTO DELLA CONSULTAZIONE
# ============================================================

class ActionCancelConsultation(Action):
    def name(self) -> Text:
        return "action_cancel_consultation"

    def run(self, dispatcher, tracker, domain):
        dispatcher.utter_message(text="👌 Va bene, ho annullato la consultazione.")

        return reset_consultation_slots()


# ============================================================
# VALIDAZIONE DINAMICA DEL GOAL FORM
# ============================================================

class ValidateGoalForm(FormValidationAction):
    """
    Gestisce gli obiettivi di carico, ripetizioni
    e gli obiettivi combinati.
    """

    def name(self) -> Text:
        return "validate_goal_form"

    async def required_slots(
        self,
        domain_slots: List[Text],
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> List[Text]:
        # L'esercizio è sempre obbligatorio.
        required = ["exercise"]

        target_weight = tracker.get_slot("target_weight")
        target_reps = tracker.get_slot("target_reps")
        goal_target = tracker.get_slot("goal_target")

        # Include gli obiettivi numerici già estratti,
        # affinché vengano validati.
        if target_weight is not None:
            required.append("target_weight")

        if target_reps is not None:
            required.append("target_reps")

        # Se non è presente alcun valore numerico,
        # richiede una descrizione dell'obiettivo.
        if (
            target_weight is None
            and target_reps is None
        ) or goal_target is not None:
            required.append("goal_target")

        return required

    def validate_exercise(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:
        # Condivide la validazione con gli altri form.
        return ValidateWorkoutForm().validate_exercise(slot_value, dispatcher, tracker, domain, allow_new=False)

    def validate_target_weight(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:
        weight = parse_goal_weight(slot_value)

        if weight is None:
            dispatcher.utter_message(text="⚠️ Il carico obiettivo deve essere " "un numero positivo.")

            return {
                "target_weight": None,
                "target_reps": None,
                "goal_target": None
            }

        return {"target_weight": weight}

    def validate_target_reps(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:
        reps = parse_positive_integer(slot_value, ("ripetizioni", "ripetizione", "rep", "reps"))

        if reps is None:
            dispatcher.utter_message(
                text="⚠️ Il numero di ripetizioni obiettivo "
                     "deve essere un intero positivo."
            )

            return {
                "target_weight": None,
                "target_reps": None,
                "goal_target": None
            }

        return {"target_reps": reps}

    def validate_goal_target(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict
    ) -> Dict[Text, Any]:
        # Recupera le entità estratte dal modello NLU
        # nell'ultimo messaggio.
        entities = tracker.latest_message.get("entities", [])

        weight_values = [
            entity["value"]
            for entity in entities
            if entity["entity"] == "weight"
        ]

        reps_values = [
            entity["value"]
            for entity in entities
            if entity["entity"] == "reps"
        ]

        # Evita obiettivi con più valori alternativi
        # dello stesso tipo.
        if len(weight_values) > 1 or len(reps_values) > 1:
            dispatcher.utter_message(
                text="🎯 Indica un solo carico obiettivo "
                     "e un solo numero di ripetizioni."
            )

            return {
                "goal_target": None,
                "target_weight": None,
                "target_reps": None
            }

        target_weight = None
        target_reps = None

        if weight_values:
            target_weight = parse_goal_weight(weight_values[0])

        if reps_values:
            target_reps = parse_positive_integer(
                reps_values[0],
                ("ripetizioni", "ripetizione", "rep", "reps")
            )

        # Verifica che i valori estratti siano validi.
        invalid_weight = (bool(weight_values) and target_weight is None)

        invalid_reps = (bool(reps_values) and target_reps is None)

        if (
            invalid_weight
            or invalid_reps
            or (
                target_weight is None
                and target_reps is None
            )
        ):
            dispatcher.utter_message(
                text="🎯 Indica un obiettivo valido, "
                     "ad esempio 100 kg, 15 ripetizioni "
                     "oppure 100 kg per 10 ripetizioni."
            )

            return {
                "goal_target": None,
                "target_weight": None,
                "target_reps": None
            }

        # Memorizza i valori numerici validati.
        return {
            "goal_target": str(slot_value),
            "target_weight": target_weight,
            "target_reps": target_reps
        }


# ============================================================
# CONFERMA DELL'OBIETTIVO
# ============================================================

class ActionConfirmGoal(Action):
    def name(self) -> Text:
        return "action_confirm_goal"

    def run(self, dispatcher, tracker, domain):
        exercise = tracker.get_slot("exercise")
        raw_weight = tracker.get_slot("target_weight")
        raw_reps = tracker.get_slot("target_reps")

        # La stessa validazione viene ripetuta prima del salvataggio.
        validated = validate_goal_data(exercise, raw_weight, raw_reps)
        if validated is None:
            dispatcher.utter_message(
                text="L'obiettivo non è valido. "
                     "Nessun obiettivo è stato registrato. "
                     "Scrivi annulla per chiudere l'operazione e riprovare."
            )

            # Non conserva dati non validi. Mantiene lo stato di conferma
            # previsto dalla regola di completamento del goal_form di V13.
            # L'utente può uscire con annulla; anche un sì non salva nulla.
            return [
                SlotSet("pending_goal", None),
                SlotSet("exercise", None),
                SlotSet("target_weight", None),
                SlotSet("target_reps", None),
                SlotSet("goal_target", None),
                SlotSet("awaiting_goal_confirmation", True)
            ]

        exercise, target_weight, target_reps = validated

        # Conserva una copia dell'obiettivo mostrato.
        pending_goal = {
            "exercise": exercise,
            "target_weight": target_weight,
            "target_reps": target_reps
        }

        description = goal_description(exercise, target_weight, target_reps)

        dispatcher.utter_message(
            text=(
                "🎯 Ecco il tuo nuovo obiettivo!\n\n"
                + description
                + "\n\nÈ tutto corretto?"
            ),
            buttons=confirmation_buttons()
        )

        return [
            SlotSet("pending_goal", pending_goal),
            SlotSet("awaiting_goal_confirmation", True)
        ]


# ============================================================
# SALVATAGGIO DELL'OBIETTIVO
# ============================================================

class ActionSaveGoal(Action):
    def name(self) -> Text:
        return "action_save_goal"

    def run(self, dispatcher, tracker, domain):
        if tracker.get_slot("awaiting_goal_confirmation") is not True:
            dispatcher.utter_message(text="Non ci sono obiettivi da confermare.")

            return []

        # La classificazione affirm da sola non autorizza la scrittura.
        if not is_explicit_confirmation(tracker):
            dispatcher.utter_message(text="⚠️ Non ho ricevuto una conferma esplicita. Ho annullato l'operazione senza salvare nulla. Riprova e usa il pulsante Conferma oppure scrivi sì.")
            return reset_goal_slots()

        # Recupera esclusivamente la copia dell'obiettivo
        # mostrato durante la conferma.
        pending_goal = tracker.get_slot("pending_goal")

        if not isinstance(pending_goal, dict):
            dispatcher.utter_message(text="Non è disponibile un obiettivo valido " "da registrare.")

            return reset_goal_slots()

        exercise = pending_goal.get("exercise")
        raw_weight = pending_goal.get("target_weight")
        raw_reps = pending_goal.get("target_reps")

        # Ricontrolla la copia con gli stessi criteri usati per la conferma.
        validated = validate_goal_data(exercise, raw_weight, raw_reps)
        if validated is None:
            dispatcher.utter_message(text="L'obiettivo non è valido. " "Non è stato registrato.")

            return reset_goal_slots()

        exercise, target_weight, target_reps = validated

        try:
            # Riutilizza la funzione del database.
            result = save_goal(
                exercise=exercise,
                target_weight_kg=target_weight,
                target_reps=target_reps
            )
        except Exception as error:
            print(f"Errore registrazione obiettivo: {error}")

            dispatcher.utter_message(
                text="⚠️ Non sono riuscito a registrare l’obiettivo. Riprova tra poco."
            )

            return reset_goal_slots()

        description = goal_description(
            result["exercise"],
            result["target_weight_kg"],
            result["target_reps"]
        )

        dispatcher.utter_message(
            text=(
                "✅ Obiettivo registrato! Un passo alla volta, continua così! 💪\n\n"
                + description
                + "\n📅 Data di creazione: "
                + format_date(result["created_at"])
            )
        )

        return reset_goal_slots()


# ============================================================
# ANNULLAMENTO DELL'OBIETTIVO
# ============================================================

class ActionCancelGoal(Action):
    def name(self) -> Text:
        return "action_cancel_goal"

    def run(self, dispatcher, tracker, domain):
        dispatcher.utter_message(
            text="👌 Nessun problema, ho annullato l’operazione. "
                 "Nessun obiettivo è stato registrato."
        )

        return reset_goal_slots()


# ============================================================
# ESECUZIONE DELLE CONSULTAZIONI
# ============================================================

class ActionExecuteConsultation(Action):
    def name(self) -> Text:
        return "action_execute_consultation"

    def run(self, dispatcher, tracker, domain):
        operation = tracker.get_slot("requested_operation")
        exercise = tracker.get_slot("exercise")

        matches = resolve_exercise(exercise)

        if len(matches) != 1:
            dispatcher.utter_message(
                text="Non è stato possibile identificare "
                     "l'esercizio richiesto."
            )

            return reset_consultation_slots()

        exercise = matches[0]

        try:
            # =================================================
            # VALIDAZIONE DEL LIMITE DELLE GIORNATE
            # =================================================

            # Il limite serve soltanto per storico e progressi.
            if operation in ("get_history", "get_progress"):
                raw_limit = tracker.get_slot("limit")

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

            # =================================================
            # STORICO E ULTIMO ALLENAMENTO
            # =================================================

            if operation in ("get_history", "get_last_workout"):
                if operation == "get_history":
                    history = get_history(exercise, limit=limit)

                    title = f"📋 Ecco il tuo storico di {exercise}!"
                else:
                    history = get_last_workout(exercise)

                    title = f"🕒 Ecco il tuo ultimo allenamento di {exercise}!"

                if not history:
                    dispatcher.utter_message(
                        text=f"📋 Non trovo ancora allenamenti per {exercise}. Potrai consultarli dopo aver registrato una sessione!"
                    )

                    return reset_consultation_slots()

                lines = [title]

                if operation == "get_history":
                    days = len({
                        row["date"] for row in history
                    })

                    lines.append(f"Giornate visualizzate: {days}")

                lines.append("")

                current_day = None

                for row in history:
                    if row["date"] != current_day:
                        current_day = row["date"]

                        lines.append(f"\n📅 {format_date(current_day)}")

                    weight_text = format_weight(row["weight_kg"])

                    lines.append(
                        f"  • Serie {row['set_number']}: "
                        f"{weight_text} - "
                        f"{row['reps']} ripetizioni"
                    )

                dispatcher.utter_message(text="\n".join(lines))

            # =================================================
            # RECORD PERSONALI
            # =================================================
            elif operation == "get_personal_record":
                records = get_personal_record(exercise)

                weight_record = records["weight_record"]
                reps_record = records["reps_record"]

                if weight_record is None and reps_record is None:
                    dispatcher.utter_message(
                        text=f"🏆 Non ho ancora un record valido per {exercise}. Continua a registrare le tue prestazioni!"
                    )

                    return reset_consultation_slots()

                lines = [
                    f"🏆 Ecco i tuoi record per {exercise}!",
                    ""
                ]

                # Record di carico.
                if weight_record is not None:
                    lines.extend([
                        "🏋️ Record di carico:",
                        f"Carico: {format_weight(weight_record['weight_kg'])}",
                        f"Ripetizioni: {weight_record['reps']}",
                        f"Serie: {weight_record['set_number']}",
                        f"Data: {format_date(weight_record['date'])}"
                    ])
                else:
                    lines.append("Record di carico non disponibile.")

                lines.append("")

                # Record di ripetizioni senza carico registrato.
                if reps_record is not None:
                    lines.extend([
                        "🔁 Record di ripetizioni "
                        "senza carico registrato:",
                        f"Ripetizioni: {reps_record['reps']}",
                        f"Serie: {reps_record['set_number']}",
                        f"Data: {format_date(reps_record['date'])}"
                    ])
                else:
                    lines.append(
                        "Record di ripetizioni senza "
                        "carico registrato non disponibile."
                    )

                dispatcher.utter_message(text="\n".join(lines))

            # =================================================
            # ANALISI DEI PROGRESSI
            # =================================================
            elif operation == "get_progress":
                progress = get_progress(exercise, limit=limit)

                if not progress:
                    dispatcher.utter_message(
                        text=f"📋 Non trovo ancora allenamenti per {exercise}. Potrai consultarli dopo aver registrato una sessione!"
                    )

                    return reset_consultation_slots()

                lines = [
                    f"📈 Vediamo come sono cambiate le tue prestazioni in {exercise}!",
                    f"Giornate analizzate: {len(progress)}",
                    ""
                ]

                # Mostra gli indicatori giornalieri.
                for row in progress:
                    max_weight = row["max_weight"]
                    volume = row["volume"]

                    if max_weight is None:
                        weight_text = "Non disponibile"
                    else:
                        weight_text = f"{max_weight:g} kg"

                    if volume is None:
                        volume_text = "Non disponibile"
                    else:
                        volume_text = (f"{volume:g} kg x ripetizioni")

                    lines.extend([
                        f"📅 {format_date(row['date'])}",
                        f"  Carico massimo: {weight_text}",
                        f"  Volume: {volume_text}",
                        f"  Ripetizioni: {row['total_reps']}",
                        f"  Serie: {row['total_sets']}"
                    ])

                    if row["sets_without_weight"] > 0:
                        lines.append(
                            "  Serie senza carico registrato: "
                            f"{row['sets_without_weight']}"
                        )

                        if volume is not None:
                            lines.append("  Volume calcolato soltanto " "sui carichi disponibili.")

                    lines.append("")

                # Confronta gli estremi del periodo.
                if len(progress) >= 2:
                    # Riutilizza gli stessi indicatori mostrati all'utente.
                    comparison = compare_progress(exercise, limit=limit, progress=progress)

                    if comparison:
                        first_date = format_date(comparison["first_date"])

                        last_date = format_date(comparison["last_date"])

                        lines.extend([
                            "📊 Confronto delle prestazioni",
                            f"Dal {first_date} al {last_date}",
                            ""
                        ])

                        # Tutti gli indicatori usano la stessa formattazione;
                        # l'unità è specificata solo per il carico, come prima.
                        indicators = (
                            ("Carico massimo", "weight_change", " kg"),
                            ("Volume", "volume_change", ""),
                            ("Ripetizioni totali", "reps_change", ""),
                            ("Serie totali", "sets_change", "")
                        )
                        for label, key, unit in indicators:
                            lines.append(format_progress_change(label, comparison[key], unit))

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

                dispatcher.utter_message(text="\n".join(lines))

            # =================================================
            # CONSULTAZIONE DEGLI OBIETTIVI
            # =================================================
            elif operation == "get_goal":
                # Recupera tutti gli obiettivi dell'esercizio.
                goals = get_goal(exercise)

                if not goals:
                    dispatcher.utter_message(
                        text=f"🎯 Non hai ancora fissato obiettivi per {exercise}. Quando vuoi, possiamo impostarne uno!"
                    )

                    return reset_consultation_slots()

                lines = [
                    f"🎯 Vediamo a che punto sei con {exercise}!",
                    f"Obiettivi registrati: {len(goals)}",
                    ""
                ]

                # Analizza separatamente ogni obiettivo.
                for goal in goals:
                    target_weight = goal["target_weight_kg"]
                    target_reps = goal["target_reps"]
                    status = goal["status"]

                    lines.extend([
                        f"Obiettivo n. {goal['id']}",
                        f"Creato il: {format_date(goal['created_at'])}"
                    ])

                    if target_weight is not None:
                        lines.append(f"⚖️ Carico obiettivo: {target_weight:g} kg")

                    if target_reps is not None:
                        lines.append(f"🔁 Ripetizioni obiettivo: {target_reps}")

                    # Traduce lo stato dell'obiettivo.
                    if status == "achieved":
                        lines.append("✅ Stato: raggiunto! Complimenti! 💪")
                    elif status == "in_progress":
                        lines.append("🟡 Stato: in corso")
                    else:
                        lines.append("⏳ Stato: non ancora valutabile")

                    # Recupera la prestazione utilizzata
                    # dal database per valutare l'obiettivo.
                    reference = goal["reference_performance"]

                    if reference is not None:
                        reference_weight = format_weight(reference["weight_kg"])

                        lines.extend([
                            "🏋️ Prestazione di riferimento:",
                            f"  Data: {format_date(reference['date'])}",
                            f"  Serie: {reference['set_number']}",
                            f"  Carico: {reference_weight}",
                            f"  Ripetizioni: {reference['reps']}"
                        ])

                    # Mostra quanto manca al raggiungimento.
                    if status == "in_progress":
                        remaining_weight = goal["remaining_weight"]
                        remaining_reps = goal["remaining_reps"]

                        if remaining_weight is not None:
                            lines.append(f"Carico mancante: " f"{remaining_weight:g} kg")

                        if remaining_reps is not None:
                            lines.append(f"Ripetizioni mancanti: " f"{remaining_reps}")

                    # Mostra la data della prima prestazione
                    # che ha soddisfatto l'obiettivo.
                    elif status == "achieved":
                        achievement = goal["achievement"]

                        if achievement is not None:
                            lines.append("Raggiunto il: " + format_date(achievement["date"]))

                    # Nessuna prestazione confrontabile.
                    elif status == "not_evaluable":
                        lines.append(
                            "Non sono disponibili prestazioni "
                            "valutabili dalla data di creazione."
                        )

                    lines.append("")

                lines.append(
                    "Gli obiettivi sono valutati considerando "
                    "gli allenamenti dalla data di creazione inclusa."
                )

                dispatcher.utter_message(text="\n".join(lines))


            # =================================================
            # SUGGERIMENTO DI PROGRESSIONE DEL CARICO
            # =================================================
            elif operation == "suggest_weight":
                # Recupera il suggerimento elaborato
                # sulla base dell'ultimo allenamento.
                result = suggest_weight(exercise)

                # Recupera le informazioni restituite
                # dalla funzione del database.
                status = result["status"]
                workout_date = result["date"]
                current_weight = result["current_weight"]
                suggested_weight = result["suggested_weight"]
                repetitions = result["repetitions"]
                min_reps = result["min_reps"]
                max_reps = result["max_reps"]
                reason = result["reason"]

                # Prepara il messaggio iniziale.
                lines = [
                    f"💪 Vediamo quale carico potresti utilizzare per {exercise}!",
                    ""
                ]

                # Mostra la data dell'ultimo allenamento,
                # se disponibile.
                if workout_date is not None:
                    lines.append(f"📅 Ultimo allenamento: {format_date(workout_date)}")

                # Mostra l'intervallo di ripetizioni
                # utilizzato dall'algoritmo.
                lines.append(f"Intervallo di riferimento: " f"{min_reps}-{max_reps} ripetizioni")

                # Mostra il carico utilizzato soltanto
                # se è stato identificato un peso uniforme.
                if current_weight is not None:
                    lines.append(f"⚖️ Carico attuale: {format_weight(current_weight)}")

                # Mostra le ripetizioni di ogni serie.
                if repetitions:
                    lines.append("")
                    lines.append("🔁 Serie dell’ultimo allenamento:")

                    for index, reps in enumerate(repetitions, start=1):
                        lines.append(f"  Serie {index}: " f"{reps} ripetizioni")

                lines.append("")

                # La logica decisionale rimane nel database: reason contiene
                # già la spiegazione per ciascuno degli otto stati possibili.
                if reason is not None:
                    lines.append(f"💡 {reason}")
                else:
                    lines.append("Decisione: suggerimento non disponibile.")

                # Accompagna il risultato con un messaggio coerente con lo stato.
                if status == "increase":
                    lines.append("Ottimo! Se ti senti pronto e mantieni una buona tecnica, puoi valutare un piccolo aumento.")
                elif status == "maintain":
                    lines.append("Continua con il carico attuale e prova a migliorare le ripetizioni.")
                elif status == "review":
                    lines.append("Non avere fretta di aumentare: riparti da un carico gestibile.")

                # Un valore numerico è disponibile solo per aumento o mantenimento.
                if suggested_weight is not None:
                    lines.append(f"📈 Carico suggerito: {format_weight(suggested_weight)}")

                # Mostra l'incremento solo quando è stato proposto un aumento.
                if status == "increase":
                    increment = suggested_weight - current_weight
                    lines.append(f"Incremento suggerito: {increment:g} kg")

                # L'algoritmo non dispone di informazioni sulle condizioni fisiche.
                lines.extend([
                    "",
                    "⚠️ Il suggerimento non tiene conto della tecnica di esecuzione, "
                    "della fatica o delle condizioni fisiche."
                ])

                # Invia il risultato all'utente.
                dispatcher.utter_message(text="\n".join(lines))

            # =================================================
            # OPERAZIONE NON RICONOSCIUTA
            # =================================================
            else:
                dispatcher.utter_message(text="Operazione non riconosciuta.")
        except Exception as error:
            print(f"Errore durante la consultazione: {error}")

            dispatcher.utter_message(
                text="⚠️ Non sono riuscito a consultare i tuoi dati. Riprova tra poco."
            )

        return reset_consultation_slots()


# ============================================================
# GESTIONE DEL FALLBACK
# ============================================================

class ActionHandleFallback(Action):
    """Gestisce progressivamente i fallback NLU consecutivi."""

    def name(self) -> Text:
        return "action_handle_fallback"

    def run(self, dispatcher, tracker, domain):
        fallback_count = 0

        # Analizza gli eventi della conversazione dal più recente.
        for event in reversed(tracker.events):
            # Non considera gli eventi precedenti a un riavvio,
            # una nuova sessione o un annullamento di eventi.
            if event.get("event") in (
                "restart", "session_started", "rewind", "undo"
            ):
                break

            # Considera esclusivamente i messaggi dell'utente.
            if event.get("event") != "user":
                continue

            intent = (
                event.get("parse_data", {})
                .get("intent", {})
                .get("name")
            )

            # Conta soltanto i fallback consecutivi.
            if intent == "nlu_fallback":
                fallback_count += 1
            else:
                break

        # Recupera l'eventuale form attivo.
        active_form = tracker.active_loop.get("name")

        # Verifica se è in corso una conferma.
        awaiting_confirmation = (
            tracker.get_slot("awaiting_workout_confirmation")
            or tracker.get_slot("awaiting_goal_confirmation")
        )

        # Primo fallback: richiede di riformulare.
        if fallback_count <= 1:
            dispatcher.utter_message(response="utter_fallback")

        # Secondo fallback: fornisce indicazioni contestuali.
        elif fallback_count == 2:
            if active_form:
                dispatcher.utter_message(
                    text="🙂 Prova a rispondere soltanto "
                         "alla domanda che ti ho posto."
                )
            elif awaiting_confirmation:
                dispatcher.utter_message(response="utter_confirmation_required")
            else:
                dispatcher.utter_message(
                    text="💡 Prova a formulare una richiesta "
                         "più precisa, ad esempio: "
                         "mostrami lo storico di Low Row."
                )

        # Terzo fallback e successivi: offre assistenza.
        else:
            if active_form:
                dispatcher.utter_message(
                    text="😅 Non riesco ancora a comprendere "
                         "la risposta. Puoi riprovare oppure "
                         "scrivere annulla per interrompere "
                         "l'operazione."
                )
            elif awaiting_confirmation:
                dispatcher.utter_message(response="utter_confirmation_required")
            else:
                dispatcher.utter_message(
                    text="😅 Non riesco ancora a comprendere "
                         "la tua richiesta."
                )
                dispatcher.utter_message(response="utter_help")

        # Non modifica gli slot né interrompe l'operazione.
        return []
