"""Ricerca locale dei layout F1DB 2024 verificati nel manifest degli asset."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from gare import GranPremio


@dataclass(frozen=True)
class ImmagineCircuito:
    layout_id: str
    percorso: Path
    svg: str

    def svg_per_visualizzazione(self) -> str:
        """Aggiunge solo un fondo bianco alla copia mostrata, anche in tema scuro.

        L'SVG originale su disco e il tracciato non vengono modificati.
        """
        return re.sub(r"(<svg\b[^>]*>)", r'\1<rect width="100%" height="100%" fill="white"/>', self.svg, count=1)


def trova_circuito(gara: GranPremio | None, cartella: Path | None = None) -> ImmagineCircuito | None:
    """Restituisce un'immagine soltanto se stagione, round, data e circuitId combaciano.

    Assenza, corruzione o mancata corrispondenza non bloccano la simulazione.
    Nessun download o associazione congetturale avviene a runtime.
    """
    if gara is None or gara.anno != 2024:
        return None
    if cartella is None:
        cartella = Path(__file__).resolve().parent / "assets" / "circuits"
    try:
        manifest = json.loads((cartella / "manifest.json").read_text(encoding="utf-8"))
        layout = next((e for e in manifest["layout"] if e["anno"] == gara.anno
                       and e["round"] == gara.round and e["data"] == gara.data
                       and e["circuitId"] == gara.circuito), None)
        if layout is None:
            return None
        file = layout["file"]
        # Il manifest non può indirizzare il programma fuori dalla cartella degli asset.
        if Path(file).name != file or not file.endswith(".svg"):
            return None
        percorso = cartella / file
        dati = percorso.read_bytes()
        if hashlib.sha256(dati).hexdigest() != layout["sha256_svg"]:
            return None
        elemento = ET.fromstring(dati)
        if elemento.tag.split("}")[-1] != "svg":
            return None
        return ImmagineCircuito(layout["circuitLayoutId"], percorso, dati.decode("utf-8"))
    except (OSError, ValueError, UnicodeError, KeyError, TypeError, ET.ParseError):
        return None
