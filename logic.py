"""
logic.py – Lógica de estudio y algoritmos de selección de preguntas.
No depende de Tkinter ni de ningún elemento de interfaz.
"""

import random
from storage import cargar_preguntas, cargar_progreso, guardar_progreso

# Cuántos aciertos consecutivos necesita una pregunta para considerarse "dominada"
ACIERTOS_PARA_DOMINAR = 3


class Gestor:
    """
    Centraliza el estado de la sesión: preguntas cargadas, progreso
    individual por pregunta y lógica de selección para cada modo.
    """

    def __init__(self):
        self.preguntas = cargar_preguntas()
        self.progreso  = cargar_progreso()
        self._inicializar_progreso()

    # ------------------------------------------------------------------
    # Inicialización
    # ------------------------------------------------------------------

    def _inicializar_progreso(self):
        """Crea entradas de progreso para preguntas nuevas."""
        for p in self.preguntas:
            pid = str(p["id"])
            if pid not in self.progreso:
                self.progreso[pid] = {
                    "veces_acertada":       0,
                    "veces_fallada":        0,
                    "aciertos_consecutivos": 0,
                }
        guardar_progreso(self.progreso)

    # ------------------------------------------------------------------
    # Responder
    # ------------------------------------------------------------------

    def registrar_respuesta(self, pregunta_id: int, correcta: bool) -> None:
        """Actualiza el progreso de una pregunta y persiste."""
        pid = str(pregunta_id)
        entrada = self.progreso[pid]

        if correcta:
            entrada["veces_acertada"]        += 1
            entrada["aciertos_consecutivos"] += 1
        else:
            entrada["veces_fallada"]          += 1
            entrada["aciertos_consecutivos"]   = 0  # reinicio al fallar

        guardar_progreso(self.progreso)

    # ------------------------------------------------------------------
    # Modo Estudio
    # ------------------------------------------------------------------

    def cola_estudio(self) -> list[dict]:
        """Devuelve todas las preguntas en orden aleatorio."""
        preguntas = list(self.preguntas)
        random.shuffle(preguntas)
        return preguntas

    # ------------------------------------------------------------------
    # Modo Simulacro
    # ------------------------------------------------------------------

    def cola_simulacro(self, n: int = 100) -> list[dict]:
        """Devuelve n preguntas aleatorias (o todas si hay menos de n)."""
        muestra = min(n, len(self.preguntas))
        return random.sample(self.preguntas, muestra)

    # ------------------------------------------------------------------
    # Modo Repaso Inteligente
    # ------------------------------------------------------------------

    def cola_repaso(self) -> list[dict]:
        """
        Devuelve preguntas ordenadas por peso:
        - Más errores → mayor peso → aparece antes.
        - Dominada (≥ ACIERTOS_PARA_DOMINAR consecutivos) → peso muy bajo.
        La lista se barajea dentro de bandas de peso para evitar ser
        perfectamente determinista.
        """
        def peso(p):
            pid    = str(p["id"])
            e      = self.progreso.get(pid, {})
            falladas   = e.get("veces_fallada", 0)
            consecutivos = e.get("aciertos_consecutivos", 0)

            if consecutivos >= ACIERTOS_PARA_DOMINAR:
                return 1   # dominada: peso mínimo
            return max(1, falladas * 3 + 1)

        # Crea pares (peso, pregunta) y construye una lista ponderada
        pares = [(peso(p), p) for p in self.preguntas]

        # Muestreo ponderado sin reemplazo usando random.choices
        total     = sum(w for w, _ in pares)
        preguntas = [p for _, p in pares]
        pesos     = [w for w, _ in pares]

        n = len(preguntas)
        seleccionadas = []
        disponibles   = list(zip(pesos, preguntas))

        while disponibles:
            suma   = sum(w for w, _ in disponibles)
            r      = random.uniform(0, suma)
            acum   = 0
            elegido_idx = 0
            for i, (w, _) in enumerate(disponibles):
                acum += w
                if r <= acum:
                    elegido_idx = i
                    break
            _, elegida = disponibles.pop(elegido_idx)
            seleccionadas.append(elegida)

        return seleccionadas

    # ------------------------------------------------------------------
    # Estadísticas generales
    # ------------------------------------------------------------------

    def estadisticas(self) -> dict:
        total    = len(self.preguntas)
        dominadas = sum(
            1 for pid, e in self.progreso.items()
            if e.get("aciertos_consecutivos", 0) >= ACIERTOS_PARA_DOMINAR
        )
        vistas = sum(
            1 for e in self.progreso.values()
            if e.get("veces_acertada", 0) + e.get("veces_fallada", 0) > 0
        )
        return {
            "total":    total,
            "dominadas": dominadas,
            "vistas":   vistas,
        }
