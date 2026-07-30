/**
 * storage.js – Persistencia en localStorage para la web app.
 */

const STORAGE_KEY = "examen_complexivo_progreso_v1";
const ACIERTOS_PARA_DOMINAR = 3;

/**
 * Carga el progreso desde localStorage.
 * Si no existe, retorna un objeto vacío.
 */
export function cargarProgreso() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    return JSON.parse(raw);
  } catch (err) {
    console.error("Error al cargar el progreso desde localStorage:", err);
    return {};
  }
}

/**
 * Guarda el objeto de progreso en localStorage.
 */
export function guardarProgreso(progreso) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(progreso));
  } catch (err) {
    console.error("Error al guardar progreso en localStorage:", err);
  }
}

/**
 * Inicializa el objeto de progreso asegurando que cada pregunta tenga su registro.
 */
export function inicializarProgreso(preguntas, progresoActual = {}) {
  const nuevoProgreso = { ...progresoActual };
  let cambio = false;

  for (const p of preguntas) {
    const pid = String(p.id);
    if (!nuevoProgreso[pid]) {
      nuevoProgreso[pid] = {
        veces_acertada: 0,
        veces_fallada: 0,
        aciertos_consecutivos: 0,
      };
      cambio = true;
    }
  }

  if (cambio) {
    guardarProgreso(nuevoProgreso);
  }
  return nuevoProgreso;
}

/**
 * Actualiza el progreso de una pregunta tras responderla.
 */
export function registrarRespuesta(preguntaId, esCorrecta, progreso) {
  const pid = String(preguntaId);
  const entrada = progreso[pid] || {
    veces_acertada: 0,
    veces_fallada: 0,
    aciertos_consecutivos: 0,
  };

  const actualizada = {
    ...entrada,
    veces_acertada: esCorrecta ? entrada.veces_acertada + 1 : entrada.veces_acertada,
    veces_fallada: !esCorrecta ? entrada.veces_fallada + 1 : entrada.veces_fallada,
    aciertos_consecutivos: esCorrecta ? entrada.aciertos_consecutivos + 1 : 0,
  };

  const nuevoProgreso = {
    ...progreso,
    [pid]: actualizada,
  };

  guardarProgreso(nuevoProgreso);
  return nuevoProgreso;
}

/**
 * Retorna las estadísticas generales del progreso.
 */
export function obtenerEstadisticas(preguntas, progreso) {
  const total = preguntas.length;
  let dominadas = 0;
  let vistas = 0;

  for (const p of preguntas) {
    const pid = String(p.id);
    const e = progreso[pid];
    if (e) {
      if (e.aciertos_consecutivos >= ACIERTOS_PARA_DOMINAR) {
        dominadas++;
      }
      if (e.veces_acertada + e.veces_fallada > 0) {
        vistas++;
      }
    }
  }

  return { total, dominadas, vistas };
}

/**
 * Reinicia todo el progreso del usuario.
 */
export function reiniciarProgreso(preguntas) {
  const vacio = {};
  for (const p of preguntas) {
    vacio[String(p.id)] = {
      veces_acertada: 0,
      veces_fallada: 0,
      aciertos_consecutivos: 0,
    };
  }
  guardarProgreso(vacio);
  return vacio;
}
