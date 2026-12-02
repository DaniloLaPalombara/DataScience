
from database import get_exercises


def normalize_name(value):
    """Ignora maiuscole, minuscole e spazi superflui."""
    return " ".join(value.casefold().split())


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
