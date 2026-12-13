"""Regenera las figuras del ejercicio 1 y las copia al informe."""

from pathlib import Path
import shutil

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import curvas

INFORME = Path(__file__).resolve().parent.parent / "informe" / "figuras"
INFORME.mkdir(parents=True, exist_ok=True)


def main():
    curvas.main(mostrar=False)
    copias = {
        "curvas.png": "curvas_tres.png",
        "objetos.png": "objetos_tres.png",
        "curva_jarron.png": "curva_jarron.png",
        "curva_copa.png": "curva_copa.png",
        "curva_cuenco.png": "curva_cuenco.png",
        "objeto_jarron.png": "objeto_jarron.png",
        "objeto_copa.png": "objeto_copa.png",
        "objeto_cuenco.png": "objeto_cuenco.png",
    }
    for origen, destino in copias.items():
        shutil.copy2(curvas.SALIDA / origen, INFORME / destino)
    print("Figuras copiadas a", INFORME)


if __name__ == "__main__":
    main()
