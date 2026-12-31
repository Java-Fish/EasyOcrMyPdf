"""Kopiert die Laufzeitdateien von Ghostscript in den vendor-Ordner.

Homebrew und die Linux-Distributionen bauen Ghostscript so, dass es seine
Startdateien (gs_init.ps), Schriften und Farbprofile unter einem fest
einkompilierten Pfad sucht. Das Programm allein bricht deshalb auf Rechnern
ohne eigenes Ghostscript mit "Can't find initialization file" ab. Die
Anwendung zeigt über GS_LIB auf die hier abgelegte Kopie, siehe
dependencies.process_environment().

Unter Windows ist das nicht nötig; dort wird der komplette Ordner übernommen.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

FOLDERS = ("Resource", "lib", "iccprofiles", "fonts")


def find_share_dir(ghostscript: Path) -> Path:
    """Liest den Datenordner aus dem Suchpfad, den ``gs -h`` ausgibt."""
    output = subprocess.run(
        [str(ghostscript), "-h"], capture_output=True, text=True, check=True
    ).stdout
    for entry in output.replace("\n", " ").split(" : "):
        path = Path(entry.split()[-1]) if entry.split() else None
        if path is not None and (path / "gs_init.ps").is_file():
            return path.parent.parent
    raise RuntimeError(f"gs_init.ps not found in the search path of {ghostscript}")


def copy_ghostscript_data(ghostscript: Path, destination: Path) -> int:
    """Kopiert die Laufzeitdateien und liefert deren Größe in Bytes."""
    source = find_share_dir(ghostscript)
    for name in FOLDERS:
        if (source / name).is_dir():
            # Verweise auflösen: Debian verlinkt Schriften und Profile auf
            # Ordner außerhalb, die auf dem Zielrechner fehlen können.
            shutil.copytree(source / name, destination / name,
                            ignore_dangling_symlinks=True)
    return sum(f.stat().st_size for f in destination.rglob("*") if f.is_file())
