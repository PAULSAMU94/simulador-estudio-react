"""
Script de uso unico para extraer preguntas del PDF y generar preguntas.json
Ejecutar desde la carpeta del proyecto:  python extraer_pdf.py
"""

import os
import re
import json
import pdfplumber

SALIDA = "preguntas.json"

HEADER_KEYWORDS = re.compile(
    r"TECNOECUATORIANO|CARRERA DE DESARROLLO|CUESTIONARIO DE PREGUNTAS|"
    r"INSTRUCCIONES GENERALES|OBJETIVOS DEL BANCO|RECOMENDACIONES|"
    r"NSTITUTO SUPERIOR|Estimado.a. estudiante|Examen Complexivo de Titulaci",
    re.IGNORECASE,
)

FOOTER_RE = re.compile(
    r"P[a\xe1]gina \d+ de \d+\s*\nCoordinaci[o\xf3]n de la Carrera[^\n]*\n?",
    re.IGNORECASE,
)

HEADER_BLOCK_RE = re.compile(
    r"INSTITUTO SUPERIOR[^\n]*\n"
    r"CARRERA DE DESARROLLO[^\n]*\n"
    r"TECNOECUATORIANO[^\n]*\n"
    r"DE SOFTWARE[^\n]*\n"
    r"CUESTIONARIO[^\n]*\n"
    r"FECHA DE[^\n]*\n"
    r"DE SOFTWARE[^\n]*\n",
    re.IGNORECASE,
)

# Bloque de instrucciones al inicio del documento (solo aparece una vez)
INSTRUCCIONES_BLOCK_RE = re.compile(
    r"INSTRUCCIONES GENERALES[\s\S]*?RECOMENDACIONES[\s\S]*?"
    r"(?=[\xbf\xc2\xa1\?])",   # termina justo antes de la primera pregunta (signo ?)
    re.IGNORECASE,
)


def limpiar_texto(texto):
    texto = HEADER_BLOCK_RE.sub("\n", texto)
    texto = FOOTER_RE.sub("\n", texto)
    texto = re.sub(r"BANCO DE PREGUNTAS[^\n]*\n", "\n", texto, flags=re.IGNORECASE)
    texto = re.sub(r"FECHA DE\s*\n", "", texto, flags=re.IGNORECASE)
    texto = re.sub(r"REALIZACI[O\xd3]N\s*\n", "", texto, flags=re.IGNORECASE)
    texto = re.sub(r"NSTITUTO SUPERIOR[^\n]*\n", "", texto, flags=re.IGNORECASE)
    # Eliminar el bloque completo de instrucciones del inicio
    texto = INSTRUCCIONES_BLOCK_RE.sub("\n", texto)
    # Eliminar lineas sueltas con texto de instrucciones
    lineas = texto.split("\n")
    lineas_filtradas = []
    for l in lineas:
        if HEADER_KEYWORDS.search(l):
            continue
        lineas_filtradas.append(l)
    return "\n".join(lineas_filtradas)


def extraer_preguntas(texto):
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = limpiar_texto(texto)

    patron = re.compile(
        r"([\s\S]+?)"
        r"A[\.\)]\s*(.+?)\n"
        r"B[\.\)]\s*(.+?)\n"
        r"C[\.\)]\s*(.+?)\n"
        r"D[\.\)]\s*(.+?)\n"
        r"ANSWER:\s*([ABCD])",
        re.IGNORECASE,
    )

    preguntas = []
    pid = 1

    for m in patron.finditer(texto):
        bloque_pre = m.group(1).strip()
        lineas = [l.strip() for l in bloque_pre.split("\n") if l.strip()]
        if not lineas:
            continue

        # Descartar residuos del bloque anterior (todo antes del ultimo ANSWER:)
        lineas_limpias = []
        for l in lineas:
            if re.match(r"^ANSWER\s*:", l, re.IGNORECASE):
                lineas_limpias = []
            elif HEADER_KEYWORDS.search(l):
                continue
            elif re.match(r"^(P[a\xe1]gina|Coordinaci)", l, re.IGNORECASE):
                continue
            else:
                lineas_limpias.append(l)

        if not lineas_limpias:
            continue

        pregunta_texto = " ".join(lineas_limpias).strip()

        if len(pregunta_texto) < 10:
            continue
        if HEADER_KEYWORDS.search(pregunta_texto):
            continue

        preguntas.append({
            "id":                 pid,
            "pregunta":           pregunta_texto,
            "opcion_a":           m.group(2).strip(),
            "opcion_b":           m.group(3).strip(),
            "opcion_c":           m.group(4).strip(),
            "opcion_d":           m.group(5).strip(),
            "respuesta_correcta": m.group(6).upper(),
        })
        pid += 1

    return preguntas


def encontrar_pdf():
    downloads = r"C:\Users\pauls\Downloads"
    for nombre in os.listdir(downloads):
        if "Banco de Preguntas" in nombre and nombre.endswith(".pdf"):
            return os.path.join(downloads, nombre)
    return None


def main():
    path = encontrar_pdf()
    if not path:
        print("ERROR: No se encontro el PDF en Downloads.")
        return

    print(f"Leyendo: {os.path.basename(path)}")
    with pdfplumber.open(path) as pdf:
        npages = len(pdf.pages)
        texto = ""
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                texto += t + "\n"

    print(f"  >> {npages} paginas, {len(texto)} caracteres extraidos")

    preguntas = extraer_preguntas(texto)
    print(f"  >> {len(preguntas)} preguntas encontradas")

    if not preguntas:
        print("ERROR: No se encontraron preguntas.")
        return

    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(preguntas, f, ensure_ascii=False, indent=2)

    print(f"  >> Guardado en: {SALIDA}")

    print("\nPrimeras 3 preguntas:")
    for p in preguntas[:3]:
        print(f"  [{p['id']}] {p['pregunta'][:80]}")
        print(f"       A) {p['opcion_a'][:60]}")
        print(f"       Respuesta: {p['respuesta_correcta']}")

    print(f"\nUltimas 2 preguntas:")
    for p in preguntas[-2:]:
        print(f"  [{p['id']}] {p['pregunta'][:80]}")
        print(f"       Respuesta: {p['respuesta_correcta']}")

    cortas = [q for q in preguntas if len(q["pregunta"]) < 20]
    if cortas:
        print(f"\nATENCION: {len(cortas)} preguntas con enunciado muy corto:")
        for q in cortas:
            print(f"  [{q['id']}] {q['pregunta']}")
    else:
        print("\nTodas las preguntas tienen enunciado completo.")


if __name__ == "__main__":
    main()
