import re

from database import get_exercises, normalize_exercise_name as normalize_name


# Alias univoci, coerenti con i sinonimi di nlu.yml.
ALIASES = {
    "trazioni": "Trazioni alla sbarra presa prona (Pull-up)",
    "pull-up": "Trazioni alla sbarra presa prona (Pull-up)",
    "pull up": "Trazioni alla sbarra presa prona (Pull-up)",
    "trazioni presa prona": "Trazioni alla sbarra presa prona (Pull-up)",
}

# Espressioni generiche che richiedono una scelta esplicita.
# I nomi sono mantenuti distinti come nello storico originale.
AMBIGUOUS = {
    "leg press": (
        "Leg Press 45°", "Leg Press 45° Monopodalico",
        "Leg Press a una gamba", "Pressa orizzontale",
    ),
    "leg curl": (
        "Leg Curl a una gamba", "Leg Curl sdraiato",
        "Leg curl da sdraiato alla macchina", "Leg Curl seduto",
        "Curl femorali seduto",
    ),
    "squat": (
        "1-1/4 squat al Multipower", "Belt Squat (Squat con cintura)",
        "Hack Squat", "Squat al Multipower", "V-Squat Machine",
    ),
}


def resolve_exercise(value):
    
    if not isinstance(value, str) or not value.strip():
        return []

    # Recupera il vocabolario effettivo, conservando i nomi originali.
    exercises = get_exercises()
    name = normalize_name(value)

    # Cerca prima una corrispondenza esatta, ignorando il case.
    exact = [e for e in exercises if normalize_name(e) == name]
    if exact:
        return exact

    # Cerca un alias univoco e controlla che esista nello storico.
    if name in ALIASES:
        return [e for e in exercises if e == ALIASES[name]]

    # Restituisce le varianti disponibili senza sceglierne una.
    if name in AMBIGUOUS:
        return [e for e in exercises if e in AMBIGUOUS[name]]

    # Non inventa corrispondenze per nomi sconosciuti.
    return []



def find_exercise_in_message(text):
    """Recupera un nome noto dalla frase quando l'entità NLU manca."""
    if not isinstance(text, str) or not text.strip() or text.startswith("/"):
        return None

    # Il vocabolario proviene da SQLite, quindi include i nuovi esercizi
    # senza richiedere un nuovo addestramento del modello Rasa.
    message = normalize_name(text)
    names = {normalize_name(name) for name in get_exercises()}
    names.update(ALIASES)
    names.update(AMBIGUOUS)
    occurrences = []

    for name in names:
        # Cerca il nome intero, non una porzione interna a un'altra parola.
        pattern = rf"(?<!\w){re.escape(name)}(?!\w)"
        for match in re.finditer(pattern, message):
            occurrences.append((match.start(), match.end(), name))

    # Una denominazione completa prevale sulle sue sottostringhe:
    # ad esempio Low Row Unilaterale prevale su Low Row.
    complete = {
        name for start, end, name in occurrences
        if not any(
            other_start <= start and end <= other_end
            and (other_start < start or end < other_end)
            for other_start, other_end, _ in occurrences
        )
    }

    # Se sono citati più esercizi, non scegliere arbitrariamente.
    if len(complete) != 1:
        return None

    # Anche un nome generico (es. Leg Press) resta soggetto alla normale
    # disambiguazione del form, senza selezionare una variante arbitraria.
    return next(iter(complete))
