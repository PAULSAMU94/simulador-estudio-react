/**
 * logic.js – Lógica e algoritmos de selección de preguntas.
 * Réplica exacta del comportamiento de logic.py.
 */

const ACIERTOS_PARA_DOMINAR = 3;

/**
 * Baraja un arreglo usando el algoritmo Fisher-Yates.
 */
function shuffle(array) {
  const copy = [...array];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

/**
 * Modo Estudio: Devuelve todas las preguntas en orden aleatorio.
 */
export function colaEstudio(preguntas) {
  return shuffle(preguntas);
}

/**
 * Modo Simulacro: Devuelve n preguntas aleatorias (por defecto 100).
 */
export function colaSimulacro(preguntas, n = 100) {
  const barajadas = shuffle(preguntas);
  return barajadas.slice(0, Math.min(n, preguntas.length));
}

/**
 * Modo Repaso Inteligente:
 * Devuelve preguntas ordenadas ponderadamente según el número de errores.
 * Preguntas dominadas (>= 3 aciertos consecutivos) tienen peso mínimo 1.
 */
export function colaRepaso(preguntas, progreso) {
  function calcularPeso(p) {
    const pid = String(p.id);
    const e = progreso[pid] || {};
    const falladas = e.veces_fallada || 0;
    const consecutivos = e.aciertos_consecutivos || 0;

    if (consecutivos >= ACIERTOS_PARA_DOMINAR) {
      return 1;
    }
    return Math.max(1, falladas * 3 + 1);
  }

  let disponibles = preguntas.map(p => ({
    peso: calcularPeso(p),
    pregunta: p
  }));

  const seleccionadas = [];

  while (disponibles.length > 0) {
    const suma = disponibles.reduce((acc, item) => acc + item.peso, 0);
    let r = Math.random() * suma;
    let acum = 0;
    let elegidoIdx = 0;

    for (let i = 0; i < disponibles.length; i++) {
      acum += disponibles[i].peso;
      if (r <= acum) {
        elegidoIdx = i;
        break;
      }
    }

    const [elegido] = disponibles.splice(elegidoIdx, 1);
    seleccionadas.push(elegido.pregunta);
  }

  return seleccionadas;
}
