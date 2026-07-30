import json
with open("preguntas.json", encoding="utf-8") as f:
    qs = json.load(f)
print(f"Total: {len(qs)} preguntas")
print()
for q in qs[:2]:
    print(f"[{q['id']}] {q['pregunta']}")
    print(f"  A) {q['opcion_a']}")
    print(f"  B) {q['opcion_b']}")
    print(f"  C) {q['opcion_c']}")
    print(f"  D) {q['opcion_d']}")
    print(f"  Correcta: {q['respuesta_correcta']}")
    print()
print("...")
for q in qs[-2:]:
    print(f"[{q['id']}] {q['pregunta']}")
    print(f"  Correcta: {q['respuesta_correcta']}")
