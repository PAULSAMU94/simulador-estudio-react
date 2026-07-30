import React from 'react';
import { Trophy, CheckCircle, XCircle, Clock, Home, Search } from 'lucide-react';

export default function ResultadosSimulacro({
  respuestas,
  segundosTranscurridos,
  onRevisarIncorrectas,
  onVolverMenu
}) {
  const total = respuestas.length;
  const correctas = respuestas.filter(r => r.correcta).length;
  const incorrectas = total - correctas;
  const puntaje = total > 0 ? ((correctas / total) * 100).toFixed(1) : 0;

  const formatTiempo = (secs) => {
    const hrs = Math.floor(secs / 3600);
    const mins = Math.floor((secs % 3600) / 60);
    const s = secs % 60;
    if (hrs > 0) return `${hrs}h ${mins}m ${s}s`;
    return `${mins}m ${s}s`;
  };

  const incorrectasLista = respuestas.filter(r => !r.correcta);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', textAlign: 'center' }}>
      <div>
        <h1 style={{ fontSize: '1.75rem', fontWeight: '700', marginBottom: '0.5rem' }}>
          📊 Resultados del Simulacro
        </h1>
        <p style={{ color: 'var(--text-muted)' }}>
          Resumen final de tu desempeño en la evaluación
        </p>
      </div>

      {/* Tarjeta de Puntaje Principal */}
      <div className="card" style={{ padding: '1.75rem' }}>
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1rem' }}>
          <Trophy size={48} color={puntaje >= 70 ? 'var(--color-success)' : 'var(--color-danger)'} />
        </div>

        <div style={{
          fontSize: '2.5rem',
          fontWeight: '800',
          color: puntaje >= 70 ? 'var(--color-success)' : 'var(--color-danger)',
          marginBottom: '0.2rem'
        }}>
          {puntaje}%
        </div>

        <div style={{ fontSize: '0.95rem', color: 'var(--text-muted)', marginBottom: '1.5rem' }}>
          {puntaje >= 70 ? '¡Excelente trabajo! Has superado el simulacro.' : 'Sigue practicando para mejorar tu puntaje.'}
        </div>

        {/* Métrica en Grid */}
        <div className="stats-grid" style={{ marginBottom: 0 }}>
          <div className="stat-box">
            <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '0.2rem' }}>
              <CheckCircle size={20} color="var(--color-success)" />
            </div>
            <div className="stat-value" style={{ color: 'var(--color-success)' }}>{correctas}</div>
            <div className="stat-label">Correctas</div>
          </div>

          <div className="stat-box">
            <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '0.2rem' }}>
              <XCircle size={20} color="var(--color-danger)" />
            </div>
            <div className="stat-value" style={{ color: 'var(--color-danger)' }}>{incorrectas}</div>
            <div className="stat-label">Incorrectas</div>
          </div>

          <div className="stat-box">
            <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '0.2rem' }}>
              <Clock size={20} color="var(--color-warning)" />
            </div>
            <div className="stat-value" style={{ fontSize: '1.3rem', color: 'var(--color-warning)' }}>
              {formatTiempo(segundosTranscurridos)}
            </div>
            <div className="stat-label">Tiempo Total</div>
          </div>
        </div>
      </div>

      {/* Acciones */}
      <div className="actions-bar" style={{ justifyContent: 'center' }}>
        {incorrectasLista.length > 0 && (
          <button
            onClick={() => onRevisarIncorrectas(incorrectasLista)}
            className="btn btn-primary"
            style={{ flex: 1 }}
          >
            <Search size={18} />
            <span>Revisar Incorrectas ({incorrectasLista.length})</span>
          </button>
        )}

        <button
          onClick={onVolverMenu}
          className="btn btn-secondary"
          style={{ flex: incorrectasLista.length > 0 ? '0 0 auto' : 1 }}
        >
          <Home size={18} />
          <span>Menú Principal</span>
        </button>
      </div>
    </div>
  );
}
