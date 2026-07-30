import React, { useState, useEffect } from 'react';
import { Clock, ArrowRight, CheckCircle2, XCircle, Home } from 'lucide-react';

export default function PantallaPregunta({
  pregunta,
  indice,
  total,
  modo,
  segundosTranscurridos,
  onResponder,
  onSiguiente,
  onVolverMenu
}) {
  const [seleccion, setSeleccion] = useState('');
  const [respondida, setRespondida] = useState(false);
  const [esCorrecta, setEsCorrecta] = useState(false);

  // Reiniciar estado local al cambiar de pregunta
  useEffect(() => {
    setSeleccion('');
    setRespondida(false);
    setEsCorrecta(false);
  }, [pregunta]);

  // Atajos de teclado
  useEffect(() => {
    const handleKeyDown = (e) => {
      const key = e.key.toLowerCase();
      
      const mapa = { a: 'A', 1: 'A', b: 'B', 2: 'B', c: 'C', 3: 'C', d: 'D', 4: 'D' };
      
      if (!respondida && mapa[key]) {
        setSeleccion(mapa[key]);
      } else if (e.key === 'Enter') {
        if (!respondida && seleccion) {
          handleConfirmarRespuesta();
        } else if (respondida) {
          onSiguiente();
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [seleccion, respondida, pregunta]);

  const handleConfirmarRespuesta = () => {
    if (!seleccion) return;

    const correctaLetra = pregunta.respuesta_correcta.toUpperCase();
    const correcta = (seleccion === correctaLetra);

    setEsCorrecta(correcta);
    setRespondida(true);
    onResponder(pregunta, seleccion, correcta);
  };

  // Formato del cronómetro MM:SS o HH:MM:SS
  const formatTiempo = (secs) => {
    const hrs = Math.floor(secs / 3600);
    const mins = Math.floor((secs % 3600) / 60);
    const s = secs % 60;
    
    if (hrs > 0) {
      return `${String(hrs).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    }
    return `${String(mins).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
  };

  const letras = ['A', 'B', 'C', 'D'];
  const nombresModo = {
    estudio: 'Modo Estudio',
    simulacro: 'Simulacro de Examen',
    repaso: 'Repaso Inteligente'
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      {/* Cabecera de Pregunta */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <span style={{ fontSize: '0.9rem', fontWeight: '700', color: 'var(--accent-primary)' }}>
            {nombresModo[modo]}
          </span>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginLeft: '0.5rem' }}>
            • {indice + 1} de {total}
          </span>
        </div>

        {modo === 'simulacro' && (
          <div className="timer-badge">
            <Clock size={16} />
            <span>{formatTiempo(segundosTranscurridos)}</span>
          </div>
        )}
      </div>

      {/* Tarjeta de Pregunta */}
      <div className="card" style={{ padding: '1.25rem' }}>
        <h2 style={{ fontSize: '1.15rem', fontWeight: '600', color: 'var(--text-main)', lineHeight: '1.5' }}>
          {pregunta.pregunta}
        </h2>
      </div>

      {/* Opciones A, B, C, D */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
        {letras.map((letra) => {
          const clave = `opcion_${letra.toLowerCase()}`;
          const texto = pregunta[clave];
          if (!texto) return null;

          const correctaLetra = pregunta.respuesta_correcta.toUpperCase();
          let estadoClase = '';

          if (respondida) {
            if (letra === correctaLetra) {
              estadoClase = 'correct';
            } else if (letra === seleccion && !esCorrecta) {
              estadoClase = 'incorrect';
            }
          } else if (seleccion === letra) {
            estadoClase = 'selected';
          }

          return (
            <div
              key={letra}
              className={`option-card ${estadoClase}`}
              onClick={() => !respondida && setSeleccion(letra)}
            >
              <div className="option-badge">{letra}</div>
              <div className="option-text">{texto}</div>
            </div>
          );
        })}
      </div>

      {/* Feedback textual en Modo Estudio / Repaso */}
      {respondida && modo !== 'simulacro' && (
        <div className={`feedback-box ${esCorrecta ? 'correct' : 'incorrect'}`}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            {esCorrecta ? <CheckCircle2 size={20} /> : <XCircle size={20} />}
            <span>{esCorrecta ? '¡Respuesta Correcta!' : 'Respuesta Incorrecta'}</span>
          </div>
          {!esCorrecta && (
            <div style={{ fontSize: '0.9rem', marginTop: '0.4rem', color: 'var(--text-main)', fontWeight: '400' }}>
              Respuesta correcta: <strong>{pregunta.respuesta_correcta.toUpperCase()}) {pregunta[`opcion_${pregunta.respuesta_correcta.toLowerCase()}`]}</strong>
            </div>
          )}
        </div>
      )}

      {/* Acciones Rápida directamente debajo de Opciones */}
      <div className="actions-bar">
        {!respondida ? (
          <button
            onClick={handleConfirmarRespuesta}
            disabled={!seleccion}
            className="btn btn-primary"
            style={{ flex: 1 }}
          >
            Responder (Enter ↵)
          </button>
        ) : (
          <button
            onClick={onSiguiente}
            className="btn btn-primary"
            style={{ flex: 1 }}
          >
            <span>Siguiente (Enter ↵)</span>
            <ArrowRight size={18} />
          </button>
        )}

        <button
          onClick={onVolverMenu}
          className="btn btn-outline"
        >
          <Home size={18} />
          <span style={{ display: 'inline' }}>Menú</span>
        </button>
      </div>
    </div>
  );
}
