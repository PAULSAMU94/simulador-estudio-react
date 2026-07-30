import React, { useState } from 'react';
import { ArrowRight, Home, CheckCircle2, XCircle } from 'lucide-react';

export default function RevisionIncorrectas({ incorrectas, onVolverMenu }) {
  const [idx, setIdx] = useState(0);

  if (!incorrectas || incorrectas.length === 0 || idx >= incorrectas.length) {
    return (
      <div style={{ textAlign: 'center', padding: '2rem' }}>
        <h2>¡Revisión completada!</h2>
        <button onClick={onVolverMenu} className="btn btn-primary" style={{ marginTop: '1rem' }}>
          Volver al Menú Principal
        </button>
      </div>
    );
  }

  const actual = incorrectas[idx];
  const pregunta = actual.pregunta;
  const letras = ['A', 'B', 'C', 'D'];
  const correctaLetra = pregunta.respuesta_correcta.toUpperCase();

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <span style={{ fontSize: '0.9rem', fontWeight: '700', color: 'var(--color-warning)' }}>
          🔍 Revisión de Errores
        </span>
        <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
          {idx + 1} de {incorrectas.length}
        </span>
      </div>

      <div className="card">
        <h2 style={{ fontSize: '1.1rem', fontWeight: '600', color: 'var(--text-main)' }}>
          {pregunta.pregunta}
        </h2>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
        {letras.map((letra) => {
          const clave = `opcion_${letra.toLowerCase()}`;
          const texto = pregunta[clave];
          if (!texto) return null;

          const esCorrecta = (letra === correctaLetra);
          const esSeleccionada = (letra === actual.seleccion);

          let estadoClase = '';
          let sufijo = null;

          if (esCorrecta) {
            estadoClase = 'correct';
            sufijo = <span style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: '0.3rem', fontSize: '0.85rem' }}><CheckCircle2 size={16} /> Respuesta Correcta</span>;
          } else if (esSeleccionada) {
            estadoClase = 'incorrect';
            sufijo = <span style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: '0.3rem', fontSize: '0.85rem' }}><XCircle size={16} /> Tu Selección</span>;
          }

          return (
            <div key={letra} className={`option-card ${estadoClase}`}>
              <div className="option-badge">{letra}</div>
              <div className="option-text">{texto}</div>
              {sufijo}
            </div>
          );
        })}
      </div>

      <div className="actions-bar">
        {idx + 1 < incorrectas.length ? (
          <button onClick={() => setIdx(idx + 1)} className="btn btn-primary" style={{ flex: 1 }}>
            <span>Siguiente Error</span>
            <ArrowRight size={18} />
          </button>
        ) : (
          <button onClick={onVolverMenu} className="btn btn-primary" style={{ flex: 1 }}>
            Finalizar Revisión
          </button>
        )}

        <button onClick={onVolverMenu} className="btn btn-outline">
          <Home size={18} />
          <span>Menú</span>
        </button>
      </div>
    </div>
  );
}
