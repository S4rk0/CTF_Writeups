import os
from urllib.parse import quote

BASE_DIR = "DockerLabs"

def actualizar_indices():
    if not os.path.exists(BASE_DIR):
        return

    total_plataforma = 0
    resumen_dificultades = []

    dificultades = sorted([
        d for d in os.listdir(BASE_DIR)
        if os.path.isdir(os.path.join(BASE_DIR, d)) and not d.startswith(".")
    ])

    for dif in dificultades:
        ruta_dif = os.path.join(BASE_DIR, dif)
        maquinas = sorted([
            m for m in os.listdir(ruta_dif)
            if os.path.isdir(os.path.join(ruta_dif, m)) and not m.startswith(".")
        ])

        cantidad = len(maquinas)
        total_plataforma += cantidad
        resumen_dificultades.append((dif, cantidad))

        # 1. Actualizar README dentro de cada dificultad (ej. DockerLabs/Muy Facil/README.md)
        contenido_dif = f"# Dificultad: {dif}\n\n"
        contenido_dif += f"**Total de máquinas resueltas en este nivel:** {cantidad}\n\n"
        contenido_dif += "| Máquina | Writeup |\n| :--- | :--- |\n"
        for m in maquinas:
            enlace = f"./{quote(m)}/README.md"
            contenido_dif += f"| {m} | [Ver solución]({enlace}) |\n"

        with open(os.path.join(ruta_dif, "README.md"), "w", encoding="utf-8") as f:
            f.write(contenido_dif)

    # 2. Actualizar README de la plataforma (ej. DockerLabs/README.md)
    contenido_plat = f"# Writeups - {BASE_DIR}\n\n"
    contenido_plat += f"**Total de máquinas resueltas:** {total_plataforma}\n\n"
    contenido_plat += "| Dificultad | Cantidad | Índice |\n| :--- | :---: | :--- |\n"
    for dif, cant in resumen_dificultades:
        enlace = f"./{quote(dif)}/README.md"
        contenido_plat += f"| {dif} | {cant} | [Explorar](./{quote(dif)}/README.md) |\n"

    with open(os.path.join(BASE_DIR, "README.md"), "w", encoding="utf-8") as f:
        f.write(contenido_plat)

if __name__ == "__main__":
    actualizar_indices()
