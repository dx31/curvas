from pathlib import Path
import math
import re
import sys

import matplotlib.pyplot as plt
import numpy as np

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "figuras"
SALIDA.mkdir(parents=True, exist_ok=True)

# Curvas declaradas con el mismo trazo que los archivos SVG de diseño.
CURVAS = [
    {
        "id": "jarron",
        "nombre": "Jarrón",
        "archivo": "jarron.svg",
        "eje": 118.0,
        "color": (0.72, 0.34, 0.20),
        "path": (
            "M78,36 C52,40 40,58 46,80 C52,104 86,112 92,142 "
            "C100,176 38,190 34,228 C30,268 58,292 80,312 "
            "C92,324 74,336 62,344 L104,344"
        ),
    },
    {
        "id": "copa",
        "nombre": "Copa",
        "archivo": "copa.svg",
        "eje": 124.0,
        "color": (0.78, 0.58, 0.20),
        "path": (
            "M62,34 C40,42 34,78 42,112 C48,138 70,154 78,170 "
            "C84,182 70,190 72,206 L76,252 C76,268 58,274 50,288 "
            "C42,304 52,320 74,328 L112,330"
        ),
    },
    {
        "id": "cuenco",
        "nombre": "Cuenco",
        "archivo": "cuenco.svg",
        "eje": 128.0,
        "color": (0.18, 0.52, 0.50),
        "path": (
            "M42,70 C40,78 42,96 48,112 C58,150 82,186 118,206 "
            "C124,210 128,212 128,212"
        ),
    },
]


def leer_svg(nombre):
    texto = (RAIZ / nombre).read_text(encoding="utf-8")
    path = re.search(r'<path[^>]*id="perfil"[^>]*>', texto, re.S)
    if not path:
        raise ValueError(f"No se encontró el perfil en {nombre}")
    etiqueta = path.group(0)
    d = re.search(r'\sd="([^"]+)"', etiqueta, re.S)
    if not d:
        # El atributo d puede estar en la línea siguiente del path.
        bloque = re.search(r'<path[^>]*id="perfil".*?>', texto, re.S)
        d = re.search(r'\sd="([^"]+)"', bloque.group(0), re.S)
    eje = re.search(r'data-eje="([^"]+)"', texto)
    return re.sub(r"\s+", " ", d.group(1)).strip(), float(eje.group(1)) if eje else None


def tokenizar(d):
    tokens = []
    patron = r"([MmLlHhVvCcSsQqTtZz])|(-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)"
    for m in re.finditer(patron, d):
        tokens.append(m.group(1) if m.group(1) else float(m.group(2)))
    return tokens


def muestrear(d, pasos=16):
    """Convierte una ruta SVG en una lista de puntos (x, y)."""
    tokens = tokenizar(d)
    puntos = []
    i = 0
    cx = cy = sx = sy = 0.0

    def agregar(x, y):
        if not puntos or math.hypot(puntos[-1][0] - x, puntos[-1][1] - y) > 1e-6:
            puntos.append((x, y))

    def hay_numero():
        return i < len(tokens) and isinstance(tokens[i], float)

    def numero():
        nonlocal i
        valor = tokens[i]
        i += 1
        return valor

    while i < len(tokens):
        if not isinstance(tokens[i], str):
            break
        comando = tokens[i]
        i += 1
        relativo = comando.islower()
        tipo = comando.upper()

        if tipo == "M":
            x, y = numero(), numero()
            cx = cx + x if relativo else x
            cy = cy + y if relativo else y
            sx, sy = cx, cy
            agregar(cx, cy)
            while hay_numero():
                x, y = numero(), numero()
                lx = cx + x if relativo else x
                ly = cy + y if relativo else y
                for s in range(1, 9):
                    t = s / 8
                    agregar(cx + (lx - cx) * t, cy + (ly - cy) * t)
                cx, cy = lx, ly
        elif tipo == "L":
            while True:
                x, y = numero(), numero()
                lx = cx + x if relativo else x
                ly = cy + y if relativo else y
                for s in range(1, 9):
                    t = s / 8
                    agregar(cx + (lx - cx) * t, cy + (ly - cy) * t)
                cx, cy = lx, ly
                if not hay_numero():
                    break
        elif tipo == "H":
            while True:
                x = numero()
                lx = cx + x if relativo else x
                for s in range(1, 7):
                    t = s / 6
                    agregar(cx + (lx - cx) * t, cy)
                cx = lx
                if not hay_numero():
                    break
        elif tipo == "V":
            while True:
                y = numero()
                ly = cy + y if relativo else y
                for s in range(1, 7):
                    t = s / 6
                    agregar(cx, cy + (ly - cy) * t)
                cy = ly
                if not hay_numero():
                    break
        elif tipo == "C":
            while True:
                x1, y1 = numero(), numero()
                x2, y2 = numero(), numero()
                x, y = numero(), numero()
                if relativo:
                    x1 += cx
                    y1 += cy
                    x2 += cx
                    y2 += cy
                    x += cx
                    y += cy
                for s in range(1, pasos + 1):
                    t = s / pasos
                    u = 1 - t
                    px = u**3 * cx + 3 * u**2 * t * x1 + 3 * u * t**2 * x2 + t**3 * x
                    py = u**3 * cy + 3 * u**2 * t * y1 + 3 * u * t**2 * y2 + t**3 * y
                    agregar(px, py)
                cx, cy = x, y
                if not hay_numero():
                    break
        elif tipo == "Q":
            while True:
                x1, y1 = numero(), numero()
                x, y = numero(), numero()
                if relativo:
                    x1 += cx
                    y1 += cy
                    x += cx
                    y += cy
                for s in range(1, pasos + 1):
                    t = s / pasos
                    u = 1 - t
                    px = u**2 * cx + 2 * u * t * x1 + t**2 * x
                    py = u**2 * cy + 2 * u * t * y1 + t**2 * y
                    agregar(px, py)
                cx, cy = x, y
                if not hay_numero():
                    break
        elif tipo == "Z":
            for s in range(1, 9):
                t = s / 8
                agregar(cx + (sx - cx) * t, cy + (sy - cy) * t)
            cx, cy = sx, sy
        else:
            raise ValueError(f"Comando SVG no soportado: {comando}")
    return puntos


def perfil_3d(puntos, eje):
    perfil = np.array([(max(0.0, abs(eje - x)), -y) for x, y in puntos], dtype=float)
    ymin, ymax = perfil[:, 1].min(), perfil[:, 1].max()
    rmax = perfil[:, 0].max()
    escala = 1.7 / max(ymax - ymin, rmax * 2.1, 1e-6)
    centro = 0.5 * (ymin + ymax)
    perfil[:, 0] *= escala
    perfil[:, 1] = (perfil[:, 1] - centro) * escala
    return perfil


def revolucionar(perfil, segmentos=64):
    angulos = np.linspace(0.0, 2.0 * np.pi, segmentos + 1)
    radios = perfil[:, 0]
    alturas = perfil[:, 1]
    x = np.outer(np.cos(angulos), radios)
    z = np.outer(np.sin(angulos), radios)
    y = np.outer(np.ones_like(angulos), alturas)
    return x, y, z


def guardar_puntos(curva, puntos):
    destino = SALIDA / f"puntos_{curva['id']}.txt"
    with destino.open("w", encoding="utf-8") as f:
        f.write("x,y\n")
        for x, y in puntos:
            f.write(f"{x:.4f},{y:.4f}\n")
    return destino


def guardar_obj(curva, x, y, z):
    filas, columnas = x.shape
    destino = SALIDA / f"{curva['id']}.obj"
    with destino.open("w", encoding="utf-8") as f:
        f.write(f"# {curva['nombre']} generado desde {curva['archivo']}\n")
        for i in range(filas):
            for j in range(columnas):
                f.write(f"v {x[i, j]:.6f} {y[i, j]:.6f} {z[i, j]:.6f}\n")
        for i in range(filas - 1):
            for j in range(columnas - 1):
                a = i * columnas + j + 1
                b = a + 1
                c = a + columnas
                d = c + 1
                f.write(f"f {a} {c} {b}\n")
                f.write(f"f {b} {c} {d}\n")
    return destino


def dibujar_curva(ax, curva, puntos, eje):
    xs = [p[0] for p in puntos]
    ys = [p[1] for p in puntos]
    ax.plot(xs, ys, color=curva["color"], lw=2.0)
    paso = max(1, len(puntos) // 55)
    ax.scatter(xs[::paso], ys[::paso], s=12, c="#1f4f9a", zorder=3)
    ax.axvline(eje, color="#9a9084", ls="--", lw=1)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.set_title(f"{curva['nombre']} ({len(puntos)} puntos)")
    ax.set_xlabel("x")
    ax.set_ylabel("y")


def dibujar_objeto(ax, curva, perfil, segmentos=64):
    x, y, z = revolucionar(perfil, segmentos)
    ax.plot_surface(x, z, y, color=curva["color"], linewidth=0, antialiased=True, shade=True)
    ax.plot(perfil[:, 0], np.zeros(len(perfil)), perfil[:, 1], color="#1f4f9a", lw=1.2)
    ax.set_title(curva["nombre"])
    ax.set_xlabel("x")
    ax.set_ylabel("z")
    ax.set_zlabel("y")
    radio = max(float(perfil[:, 0].max()), 0.4)
    ax.set_xlim(-radio * 1.15, radio * 1.15)
    ax.set_ylim(-radio * 1.15, radio * 1.15)
    ax.set_zlim(float(perfil[:, 1].min()) - 0.1, float(perfil[:, 1].max()) + 0.1)
    try:
        ax.set_box_aspect((1, 1, 1.35))
    except Exception:
        pass
    ax.view_init(elev=18, azim=-58)
    return x, y, z


def procesar(curva, pasos=16):
    puntos = muestrear(curva["path"], pasos)
    perfil = perfil_3d(puntos, curva["eje"])
    guardar_puntos(curva, puntos)
    return {
        "curva": curva,
        "eje": curva["eje"],
        "puntos": puntos,
        "perfil": perfil,
        "d": curva["path"],
    }


def main(mostrar=True):
    resultados = [procesar(curva) for curva in CURVAS]

    fig, ejes = plt.subplots(1, 3, figsize=(10.4, 4.6), dpi=140)
    for ax, item in zip(ejes, resultados):
        dibujar_curva(ax, item["curva"], item["puntos"], item["eje"])
        print(f"{item['curva']['nombre']}: {len(item['puntos'])} puntos de {item['curva']['archivo']}")
    fig.tight_layout()
    fig.savefig(SALIDA / "curvas.png", bbox_inches="tight", facecolor="white")

    fig = plt.figure(figsize=(11.6, 4.4), dpi=140)
    for i, item in enumerate(resultados, start=1):
        ax = fig.add_subplot(1, 3, i, projection="3d")
        x, y, z = dibujar_objeto(ax, item["curva"], item["perfil"])
        guardar_obj(item["curva"], x, y, z)

        individual = plt.figure(figsize=(5.2, 5.0), dpi=140)
        ax1 = individual.add_subplot(111, projection="3d")
        dibujar_objeto(ax1, item["curva"], item["perfil"])
        individual.tight_layout()
        individual.savefig(SALIDA / f"objeto_{item['curva']['id']}.png", bbox_inches="tight", facecolor="white")
        plt.close(individual)

        plano = plt.figure(figsize=(3.4, 4.6), dpi=140)
        ax2 = plano.add_subplot(111)
        dibujar_curva(ax2, item["curva"], item["puntos"], item["eje"])
        plano.tight_layout()
        plano.savefig(SALIDA / f"curva_{item['curva']['id']}.png", bbox_inches="tight", facecolor="white")
        plt.close(plano)

    fig.tight_layout()
    fig.savefig(SALIDA / "objetos.png", bbox_inches="tight", facecolor="white")
    print("Figuras y mallas en", SALIDA)

    if mostrar:
        plt.show()
    else:
        plt.close("all")


if __name__ == "__main__":
    main()
