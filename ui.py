"""
ui.py – Interfaz gráfica moderna con Tkinter.
Presenta una estética cuidada, respuesta rápida (vía botones y atajos de teclado)
y cronómetro para el modo simulacro.
"""

import time
import tkinter as tk
from tkinter import messagebox
from logic import Gestor, ACIERTOS_PARA_DOMINAR

import sys

# ==============================================================================
# SISTEMA DE ESTILOS Y PALETA DE COLORES (Tema Oscuro Elegante)
# ==============================================================================
BG_MAIN     = "#0F172A"  # Slate 900 (Fondo principal)
BG_CARD     = "#1E293B"  # Slate 800 (Fondo tarjetas/paneles)
BG_CARD_ALT = "#334155"  # Slate 700 (Fondo secundario / hover)
TEXT_MAIN   = "#F8FAFC"  # Slate 50 (Texto primario)
TEXT_MUTED  = "#94A3B8"  # Slate 400 (Texto secundario)
ACCENT_PRIMARY = "#4F46E5"  # Indigo 600 (Botón principal / acento)
ACCENT_HOVER   = "#4338CA"  # Indigo 700 (Hover botón principal)
COLOR_SUCCESS  = "#10B981"  # Emerald 500 (Aciertos)
COLOR_DANGER   = "#EF4444"  # Red 500 (Errores)
COLOR_WARNING  = "#F59E0B"  # Amber 500 (Avisos / Cronómetro)
FONT_FAMILY    = "Segoe UI" if sys.platform == "win32" else "Helvetica"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Banco de Preguntas – Examen Complexivo")
        self.geometry("820x650")
        self.minsize(750, 580)
        self.configure(bg=BG_MAIN)

        self.gestor = Gestor()

        # Estado de la sesión actual
        self._cola: list[dict] = []
        self._indice: int = 0
        self._modo: str = ""
        self._respuestas_simulacro: list[dict] = []

        # Cronómetro
        self._tiempo_inicio: float = 0.0
        self._segundos_transcurridos: int = 0
        self._timer_id = None
        self._lbl_timer = None

        # Atajos de teclado
        self.bind("<Key>", self._manejador_teclado)

        self._construir_menu_principal()

    # ==================================================================
    # MENÚ PRINCIPAL
    # ==================================================================

    def _construir_menu_principal(self):
        self._detener_cronometro()
        self._limpiar_ventana()

        stats = self.gestor.estadisticas()

        # Contenedor central
        container = tk.Frame(self, bg=BG_MAIN)
        container.pack(expand=True, fill="both", padx=40, pady=30)

        # Encabezado
        lbl_titulo = tk.Label(
            container, text="📘 Banco de Preguntas Complexivo",
            font=(FONT_FAMILY, 20, "bold"), fg=TEXT_MAIN, bg=BG_MAIN
        )
        lbl_titulo.pack(pady=(10, 5))

        lbl_sub = tk.Label(
            container, text="Plataforma de Estudio e Inteligencia de Repaso",
            font=(FONT_FAMILY, 11), fg=TEXT_MUTED, bg=BG_MAIN
        )
        lbl_sub.pack(pady=(0, 25))

        # Tarjeta de Estadísticas
        card_stats = tk.Frame(container, bg=BG_CARD, bd=0, highlightthickness=1, highlightbackground=BG_CARD_ALT)
        card_stats.pack(fill="x", pady=(0, 30), ipadx=15, ipady=12)

        tk.Label(card_stats, text="RESUMEN DE TU PROGRESO", font=(FONT_FAMILY, 9, "bold"), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", padx=10, pady=(0, 8))

        stats_frame = tk.Frame(card_stats, bg=BG_CARD)
        stats_frame.pack(fill="x", padx=10)

        self._crear_stat_item(stats_frame, "Total Preguntas", str(stats["total"]), TEXT_MAIN).pack(side="left", expand=True)
        self._crear_stat_item(stats_frame, "Respondidas", str(stats["vistas"]), ACCENT_PRIMARY).pack(side="left", expand=True)
        self._crear_stat_item(stats_frame, "Dominadas 🏆", str(stats["dominadas"]), COLOR_SUCCESS).pack(side="left", expand=True)

        # Botones de Modos de Juego
        btn_frame = tk.Frame(container, bg=BG_MAIN)
        btn_frame.pack(fill="x", pady=10)

        self._crear_boton_modo(
            btn_frame, "📖  Modo Estudio",
            "Repasa todo el banco de preguntas a tu propio ritmo",
            self._iniciar_estudio
        ).pack(fill="x", pady=6)

        self._crear_boton_modo(
            btn_frame, "⏱️  Simulacro de Examen (100 Preguntas)",
            "Prueba con tiempo límite y cronómetro en vivo",
            self._iniciar_simulacro
        ).pack(fill="x", pady=6)

        self._crear_boton_modo(
            btn_frame, "🎯  Repaso Inteligente",
            "Algoritmo adaptativo: se enfoca en las preguntas que más fallas",
            self._iniciar_repaso
        ).pack(fill="x", pady=6)

        # Salir
        btn_salir = tk.Button(
            container, text="Salir", font=(FONT_FAMILY, 10),
            fg=TEXT_MUTED, bg=BG_MAIN, activebackground=BG_CARD, activeforeground=TEXT_MAIN,
            bd=0, cursor="hand2", command=self.destroy
        )
        btn_salir.pack(pady=(20, 0))

    def _crear_stat_item(self, parent, titulo, valor, color):
        f = tk.Frame(parent, bg=BG_CARD)
        tk.Label(f, text=valor, font=(FONT_FAMILY, 18, "bold"), fg=color, bg=BG_CARD).pack()
        tk.Label(f, text=titulo, font=(FONT_FAMILY, 9), fg=TEXT_MUTED, bg=BG_CARD).pack()
        return f

    def _crear_boton_modo(self, parent, titulo, desc, comando):
        frame = tk.Frame(parent, bg=BG_CARD, highlightthickness=1, highlightbackground=BG_CARD_ALT, cursor="hand2")

        lbl_t = tk.Label(frame, text=titulo, font=(FONT_FAMILY, 12, "bold"), fg=TEXT_MAIN, bg=BG_CARD, anchor="w")
        lbl_t.pack(fill="x", padx=15, pady=(10, 2))

        lbl_d = tk.Label(frame, text=desc, font=(FONT_FAMILY, 9), fg=TEXT_MUTED, bg=BG_CARD, anchor="w")
        lbl_d.pack(fill="x", padx=15, pady=(0, 10))

        for w in (frame, lbl_t, lbl_d):
            w.bind("<Button-1>", lambda e: comando())
            w.bind("<Enter>", lambda e, f=frame: f.configure(bg=BG_CARD_ALT))
            w.bind("<Leave>", lambda e, f=frame: f.configure(bg=BG_CARD))

        return frame

    # ==================================================================
    # INICIO DE MODOS
    # ==================================================================

    def _iniciar_estudio(self):
        if not self.gestor.preguntas:
            messagebox.showwarning("Sin preguntas", "No hay preguntas cargadas.")
            return
        self._modo   = "estudio"
        self._cola   = self.gestor.cola_estudio()
        self._indice = 0
        self._mostrar_pregunta()

    def _iniciar_simulacro(self):
        if not self.gestor.preguntas:
            messagebox.showwarning("Sin preguntas", "No hay preguntas cargadas.")
            return
        self._modo   = "simulacro"
        self._cola   = self.gestor.cola_simulacro()
        self._indice = 0
        self._respuestas_simulacro = []

        # Iniciar Cronómetro
        self._segundos_transcurridos = 0
        self._tiempo_inicio = time.time()

        self._mostrar_pregunta()
        self._actualizar_cronometro()

    def _iniciar_repaso(self):
        if not self.gestor.preguntas:
            messagebox.showwarning("Sin preguntas", "No hay preguntas cargadas.")
            return
        self._modo   = "repaso"
        self._cola   = self.gestor.cola_repaso()
        self._indice = 0
        self._mostrar_pregunta()

    # ==================================================================
    # CRONÓMETRO (SIMULACRO)
    # ==================================================================

    def _actualizar_cronometro(self):
        if self._modo != "simulacro":
            return

        self._segundos_transcurridos = int(time.time() - self._tiempo_inicio)
        mins, segs = divmod(self._segundos_transcurridos, 60)
        horas, mins = divmod(mins, 60)

        fmt = f"⏱️ {horas:02d}:{mins:02d}:{segs:02d}" if horas > 0 else f"⏱️ {mins:02d}:{segs:02d}"

        if self._lbl_timer and self._lbl_timer.winfo_exists():
            self._lbl_timer.config(text=fmt)

        self._timer_id = self.after(1000, self._actualizar_cronometro)

    def _detener_cronometro(self):
        if self._timer_id:
            self.after_cancel(self._timer_id)
            self._timer_id = None

    # ==================================================================
    # PANTALLA DE PREGUNTA
    # ==================================================================

    def _mostrar_pregunta(self):
        if self._indice >= len(self._cola):
            self._finalizar_sesion()
            return

        self._limpiar_ventana()
        pregunta = self._cola[self._indice]

        container = tk.Frame(self, bg=BG_MAIN)
        container.pack(expand=True, fill="both", padx=25, pady=15)

        # 1. Cabecera (Modo + Progreso + Cronómetro)
        header_frame = tk.Frame(container, bg=BG_MAIN)
        header_frame.pack(fill="x", pady=(0, 10))

        nombres = {"estudio": "Modo Estudio", "simulacro": "Simulacro de Examen", "repaso": "Repaso Inteligente"}
        total   = len(self._cola)
        actual  = self._indice + 1

        lbl_modo = tk.Label(
            header_frame, text=f"{nombres[self._modo]}  •  Pregunta {actual} de {total}",
            font=(FONT_FAMILY, 11, "bold"), fg=ACCENT_PRIMARY, bg=BG_MAIN
        )
        lbl_modo.pack(side="left")

        if self._modo == "simulacro":
            mins, segs = divmod(self._segundos_transcurridos, 60)
            horas, mins = divmod(mins, 60)
            fmt = f"⏱️ {horas:02d}:{mins:02d}:{segs:02d}" if horas > 0 else f"⏱️ {mins:02d}:{segs:02d}"

            self._lbl_timer = tk.Label(
                header_frame, text=fmt,
                font=(FONT_FAMILY, 11, "bold"), fg=COLOR_WARNING, bg=BG_MAIN
            )
            self._lbl_timer.pack(side="right")

        # 2. Enunciado de la Pregunta
        card_q = tk.Frame(container, bg=BG_CARD, bd=0, highlightthickness=1, highlightbackground=BG_CARD_ALT)
        card_q.pack(fill="x", pady=(0, 12), ipadx=12, ipady=12)

        lbl_q_text = tk.Label(
            card_q, text=pregunta["pregunta"],
            font=(FONT_FAMILY, 12, "bold"), fg=TEXT_MAIN, bg=BG_CARD,
            wraplength=700, justify="left"
        )
        lbl_q_text.pack(anchor="w")

        # 3. Opciones de Respuesta Rápidas (Tarjetas Clicables)
        self._var_respuesta = tk.StringVar(master=self, value="")
        self._option_widgets = {}

        letras = ["A", "B", "C", "D"]
        opts_frame = tk.Frame(container, bg=BG_MAIN)
        opts_frame.pack(fill="x", pady=(0, 10))

        for idx, letra in enumerate(letras):
            clave = f"opcion_{letra.lower()}"
            if clave not in pregunta:
                continue

            opt_card = tk.Frame(
                opts_frame, bg=BG_CARD, bd=0,
                highlightthickness=2, highlightbackground=BG_CARD_ALT,
                cursor="hand2"
            )
            opt_card.pack(fill="x", pady=4, ipady=8, ipadx=10)

            lbl_badge = tk.Label(
                opt_card, text=f" {letra} ",
                font=(FONT_FAMILY, 10, "bold"), fg=TEXT_MAIN, bg=ACCENT_PRIMARY
            )
            lbl_badge.pack(side="left", padx=(10, 12))

            lbl_txt = tk.Label(
                opt_card, text=pregunta[clave],
                font=(FONT_FAMILY, 10), fg=TEXT_MAIN, bg=BG_CARD,
                wraplength=620, justify="left", anchor="w"
            )
            lbl_txt.pack(side="left", fill="x", expand=True)

            self._option_widgets[letra] = {
                "card": opt_card, "badge": lbl_badge, "txt": lbl_txt
            }

            # Asignar clics directos
            for w in (opt_card, lbl_badge, lbl_txt):
                w.bind("<Button-1>", lambda e, l=letra: self._seleccionar_opcion(l))

        # 4. Zona de Feedback Visual (Respuesta Correcta / Incorrecta)
        self._frame_feedback = tk.Frame(container, bg=BG_MAIN)
        self._frame_feedback.pack(fill="x", pady=(0, 10))

        # 5. BOTONES DE ACCIÓN RÁPIDA (Directamente debajo de las opciones)
        action_frame = tk.Frame(container, bg=BG_MAIN)
        action_frame.pack(fill="x", pady=5)

        self._btn_responder = tk.Button(
            action_frame, text="Responder (Enter ↵)",
            font=(FONT_FAMILY, 11, "bold"), fg=TEXT_MAIN, bg=ACCENT_PRIMARY,
            activebackground=ACCENT_HOVER, activeforeground=TEXT_MAIN,
            bd=0, padx=20, pady=8, cursor="hand2",
            command=lambda p=pregunta: self._responder(p)
        )
        self._btn_responder.pack(side="left", padx=(0, 10))

        self._btn_siguiente = tk.Button(
            action_frame, text="Siguiente (Enter ↵) →",
            font=(FONT_FAMILY, 11, "bold"), fg=TEXT_MAIN, bg=BG_CARD_ALT,
            activebackground=ACCENT_PRIMARY, activeforeground=TEXT_MAIN,
            bd=0, padx=20, pady=8, state="disabled", cursor="hand2",
            command=self._siguiente_pregunta
        )
        self._btn_siguiente.pack(side="left", padx=(0, 10))

        btn_menu = tk.Button(
            action_frame, text="Menú Principal",
            font=(FONT_FAMILY, 10), fg=TEXT_MUTED, bg=BG_MAIN,
            activebackground=BG_CARD, activeforeground=TEXT_MAIN,
            bd=0, padx=10, pady=8, cursor="hand2",
            command=self._confirmar_salir_sesion
        )
        btn_menu.pack(side="right")

    # ==================================================================
    # SELECCIÓN Y RESPUESTA
    # ==================================================================

    def _seleccionar_opcion(self, letra: str):
        if self._btn_responder.cget("state") == "disabled":
            return  # Ya fue respondida

        self._var_respuesta.set(letra)

        for l, item in self._option_widgets.items():
            if l == letra:
                item["card"].config(highlightbackground=ACCENT_PRIMARY, bg=BG_CARD_ALT)
                item["txt"].config(bg=BG_CARD_ALT)
            else:
                item["card"].config(highlightbackground=BG_CARD_ALT, bg=BG_CARD)
                item["txt"].config(bg=BG_CARD)

    def _manejador_teclado(self, event):
        key = event.char.lower()
        key_sym = event.keysym

        # Atajos A, B, C, D o 1, 2, 3, 4
        mapa_teclas = {"a": "A", "1": "A", "b": "B", "2": "B", "c": "C", "3": "C", "d": "D", "4": "D"}

        if key in mapa_teclas and self._option_widgets:
            letra = mapa_teclas[key]
            if letra in self._option_widgets:
                self._seleccionar_opcion(letra)

        # Tecla Enter para responder o avanzar rápido
        elif key_sym in ("Return", "KP_Enter"):
            if hasattr(self, "_btn_responder") and self._btn_responder.winfo_exists():
                if self._btn_responder.cget("state") == "normal":
                    self._btn_responder.invoke()
                elif self._btn_siguiente.cget("state") == "normal":
                    self._btn_siguiente.invoke()

    def _responder(self, pregunta: dict):
        seleccion = self._var_respuesta.get()
        if not seleccion:
            messagebox.showinfo("Atención", "Selecciona una opción (haz clic o presiona A, B, C, D).")
            return

        correcta_letra = pregunta["respuesta_correcta"].upper()
        es_correcta    = (seleccion == correcta_letra)

        # Registrar respuestas
        if self._modo in ("estudio", "repaso"):
            self.gestor.registrar_respuesta(pregunta["id"], es_correcta)
        elif self._modo == "simulacro":
            self._respuestas_simulacro.append({
                "pregunta":  pregunta,
                "seleccion": seleccion,
                "correcta":  es_correcta,
            })

        # Desactivar botón responder y activar botón siguiente
        self._btn_responder.config(state="disabled", bg=BG_CARD_ALT)
        self._btn_siguiente.config(state="normal", bg=ACCENT_PRIMARY)

        # Colorear opciones según el resultado
        for l, item in self._option_widgets.items():
            if l == correcta_letra:
                item["card"].config(highlightbackground=COLOR_SUCCESS, bg="#064E3B")
                item["badge"].config(bg=COLOR_SUCCESS)
                item["txt"].config(bg="#064E3B")
            elif l == seleccion and not es_correcta:
                item["card"].config(highlightbackground=COLOR_DANGER, bg="#7F1D1D")
                item["badge"].config(bg=COLOR_DANGER)
                item["txt"].config(bg="#7F1D1D")

        # Feedback en texto (en modo estudio y repaso)
        if self._modo in ("estudio", "repaso"):
            for w in self._frame_feedback.winfo_children():
                w.destroy()

            if es_correcta:
                lbl = tk.Label(
                    self._frame_feedback, text="✓  ¡Respuesta Correcta!",
                    font=(FONT_FAMILY, 11, "bold"), fg=COLOR_SUCCESS, bg=BG_MAIN
                )
                lbl.pack(anchor="w")
            else:
                clave_c = f"opcion_{correcta_letra.lower()}"
                lbl = tk.Label(
                    self._frame_feedback,
                    text=f"✗ Incorrecto. Respuesta correcta: {correcta_letra}) {pregunta.get(clave_c, '')}",
                    font=(FONT_FAMILY, 11, "bold"), fg=COLOR_DANGER, bg=BG_MAIN,
                    wraplength=700, justify="left"
                )
                lbl.pack(anchor="w")

    # ==================================================================
    # AVANCE Y FINALIZACIÓN
    # ==================================================================

    def _siguiente_pregunta(self):
        self._indice += 1
        self._mostrar_pregunta()

    def _finalizar_sesion(self):
        self._detener_cronometro()

        if self._modo == "simulacro":
            self._mostrar_resultados_simulacro()
        else:
            messagebox.showinfo("Sesión completada", "Has terminado todas las preguntas de esta sesión.")
            self._construir_menu_principal()

    # ==================================================================
    # RESULTADOS SIMULACRO
    # ==================================================================

    def _mostrar_resultados_simulacro(self):
        self._limpiar_ventana()

        correctas   = sum(1 for r in self._respuestas_simulacro if r["correcta"])
        total_p     = len(self._respuestas_simulacro)
        incorrectas = total_p - correctas
        puntaje     = round((correctas / total_p * 100), 1) if total_p > 0 else 0

        # Formatear tiempo empleado
        mins, segs = divmod(self._segundos_transcurridos, 60)
        horas, mins = divmod(mins, 60)
        tiempo_str = f"{horas}h {mins}m {segs}s" if horas > 0 else f"{mins}m {segs}s"

        container = tk.Frame(self, bg=BG_MAIN)
        container.pack(expand=True, fill="both", padx=40, pady=30)

        lbl_t = tk.Label(
            container, text="📊 Resultados del Simulacro",
            font=(FONT_FAMILY, 18, "bold"), fg=TEXT_MAIN, bg=BG_MAIN
        )
        lbl_t.pack(pady=(0, 20))

        # Tarjeta de resumen
        card_res = tk.Frame(container, bg=BG_CARD, bd=0, highlightthickness=1, highlightbackground=BG_CARD_ALT)
        card_res.pack(fill="x", pady=10, ipadx=20, ipady=15)

        color_puntaje = COLOR_SUCCESS if puntaje >= 70 else COLOR_DANGER

        tk.Label(card_res, text=f"PUNTAJE FINAL: {puntaje}%", font=(FONT_FAMILY, 18, "bold"), fg=color_puntaje, bg=BG_CARD).pack(pady=(0, 10))

        info_frame = tk.Frame(card_res, bg=BG_CARD)
        info_frame.pack(fill="x", pady=5)

        self._crear_stat_item(info_frame, "Aciertos", str(correctas), COLOR_SUCCESS).pack(side="left", expand=True)
        self._crear_stat_item(info_frame, "Errores", str(incorrectas), COLOR_DANGER).pack(side="left", expand=True)
        self._crear_stat_item(info_frame, "Tiempo Empleado ⏱️", tiempo_str, COLOR_WARNING).pack(side="left", expand=True)

        # Botones de Acción
        btn_frame = tk.Frame(container, bg=BG_MAIN)
        btn_frame.pack(pady=25)

        incorrectas_lista = [r for r in self._respuestas_simulacro if not r["correcta"]]
        if incorrectas_lista:
            btn_rev = tk.Button(
                btn_frame, text="🔍 Revisar Incorrectas",
                font=(FONT_FAMILY, 11, "bold"), fg=TEXT_MAIN, bg=ACCENT_PRIMARY,
                bd=0, padx=15, pady=8, cursor="hand2",
                command=lambda: self._revisar_incorrectas(incorrectas_lista)
            )
            btn_rev.pack(side="left", padx=10)

        btn_menu = tk.Button(
            btn_frame, text="Menú Principal",
            font=(FONT_FAMILY, 11), fg=TEXT_MAIN, bg=BG_CARD_ALT,
            bd=0, padx=15, pady=8, cursor="hand2",
            command=self._construir_menu_principal
        )
        btn_menu.pack(side="left", padx=10)

    def _revisar_incorrectas(self, incorrectas: list[dict]):
        self._incorrectas_revision = incorrectas
        self._revision_idx = 0
        self._mostrar_revision()

    def _mostrar_revision(self):
        self._limpiar_ventana()
        idx   = self._revision_idx
        total = len(self._incorrectas_revision)

        if idx >= total:
            self._construir_menu_principal()
            return

        r        = self._incorrectas_revision[idx]
        pregunta = r["pregunta"]

        container = tk.Frame(self, bg=BG_MAIN)
        container.pack(expand=True, fill="both", padx=25, pady=15)

        tk.Label(
            container, text=f"Revisión de Errores  •  {idx + 1} de {total}",
            font=(FONT_FAMILY, 11, "bold"), fg=COLOR_WARNING, bg=BG_MAIN
        ).pack(anchor="w", pady=(0, 10))

        # Enunciado
        card_q = tk.Frame(container, bg=BG_CARD, bd=0, highlightthickness=1, highlightbackground=BG_CARD_ALT)
        card_q.pack(fill="x", pady=(0, 12), ipadx=12, ipady=12)

        tk.Label(
            card_q, text=pregunta["pregunta"],
            font=(FONT_FAMILY, 12, "bold"), fg=TEXT_MAIN, bg=BG_CARD,
            wraplength=700, justify="left"
        ).pack(anchor="w")

        # Opciones
        letras = ["A", "B", "C", "D"]
        correcta_letra = pregunta["respuesta_correcta"].upper()

        opts_frame = tk.Frame(container, bg=BG_MAIN)
        opts_frame.pack(fill="x", pady=(0, 10))

        for letra in letras:
            clave = f"opcion_{letra.lower()}"
            if clave not in pregunta:
                continue

            es_correcta     = (letra == correcta_letra)
            es_seleccionada = (letra == r["seleccion"])

            bg_c = BG_CARD
            border_c = BG_CARD_ALT
            sufijo = ""

            if es_correcta:
                bg_c = "#064E3B"
                border_c = COLOR_SUCCESS
                sufijo = "  ← Respuesta Correcta ✓"
            elif es_seleccionada:
                bg_c = "#7F1D1D"
                border_c = COLOR_DANGER
                sufijo = "  ← Tu Selección ✗"

            opt_card = tk.Frame(opts_frame, bg=bg_c, bd=0, highlightthickness=2, highlightbackground=border_c)
            opt_card.pack(fill="x", pady=4, ipady=8, ipadx=10)

            tk.Label(opt_card, text=f" {letra} ", font=(FONT_FAMILY, 10, "bold"), fg=TEXT_MAIN, bg=border_c).pack(side="left", padx=(10, 12))
            tk.Label(opt_card, text=f"{pregunta[clave]}{sufijo}", font=(FONT_FAMILY, 10), fg=TEXT_MAIN, bg=bg_c, wraplength=600, justify="left").pack(side="left")

        # Botones navegación
        btn_frame = tk.Frame(container, bg=BG_MAIN)
        btn_frame.pack(pady=15)

        if idx + 1 < total:
            tk.Button(
                btn_frame, text="Siguiente Error →",
                font=(FONT_FAMILY, 11, "bold"), fg=TEXT_MAIN, bg=ACCENT_PRIMARY,
                bd=0, padx=15, pady=8, cursor="hand2",
                command=self._sig_revision
            ).pack(side="left", padx=5)

        tk.Button(
            btn_frame, text="Terminar Revisión",
            font=(FONT_FAMILY, 11), fg=TEXT_MAIN, bg=BG_CARD_ALT,
            bd=0, padx=15, pady=8, cursor="hand2",
            command=self._construir_menu_principal
        ).pack(side="left", padx=5)

    def _sig_revision(self):
        self._revision_idx += 1
        self._mostrar_revision()

    # ==================================================================
    # UTILIDADES
    # ==================================================================

    def _confirmar_salir_sesion(self):
        if messagebox.askyesno("Salir", "¿Deseas volver al menú principal? Se perderá el avance de esta sesión."):
            self._detener_cronometro()
            self._construir_menu_principal()

    def _limpiar_ventana(self):
        for widget in self.winfo_children():
            widget.destroy()
