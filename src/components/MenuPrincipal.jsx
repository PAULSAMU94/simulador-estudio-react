import React from 'react';
import { BookOpen, Timer, Target, RotateCcw } from 'lucide-react';
import { obtenerEstadisticas, reiniciarProgreso } from '../services/storage';

export default function MenuPrincipal({ preguntas, progreso, onIniciarModo, setProgreso }) {
  const stats = obtenerEstadisticas(preguntas, progreso);

  const handleReset = () => {
    if (window.confirm("¿Seguro que deseas reiniciar todo tu progreso?")) {
      const nuevo = reiniciarProgreso(preguntas);
      setProgreso(nuevo);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Header Info */}
      <div style={{ textAlign: 'center', margin: '1rem 0' }}>
        <h1 style={{ fontSize: '1.8rem', fontWeight: '700', marginBottom: '0.3rem' }}>
          📘 Banco de Preguntas Complexivo
        </h1>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem' }}>
          Plataforma de Estudio e Inteligencia de Repaso
        </p>
      </div>

      {/* Tarjeta de Estadísticas */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <span style={{ fontSize: '0.85rem', fontWeight: '700', color: 'var(--text-muted)', letterSpacing: '0.05em' }}>
            RESUMEN DE TU PROGRESO
          </span>
          <button 
            onClick={handleReset} 
            className="btn btn-outline" 
            style={{ padding: '0.35rem 0.75rem', fontSize: '0.8rem' }}
            title="Reiniciar progreso"
          >
            <RotateCcw size={14} /> Reiniciar
          </button>
        </div>

        <div className="stats-grid" style={{ marginBottom: 0 }}>
          <div className="stat-box">
            <div className="stat-value">{stats.total}</div>
            <div className="stat-label">Total Preguntas</div>
          </div>
          <div className="stat-box">
            <div className="stat-value" style={{ color: 'var(--accent-primary)' }}>{stats.vistas}</div>
            <div className="stat-label">Respondidas</div>
          </div>
          <div className="stat-box">
            <div className="stat-value" style={{ color: 'var(--color-success)' }}>{stats.dominadas} 🏆</div>
            <div className="stat-label">Dominadas</div>
          </div>
        </div>
      </div>

      {/* Selección de Modos */}
      <div>
        <div 
          className="mode-card"
          onClick={() => onIniciarModo('estudio')}
        >
          <div className="mode-card-header">
            <BookOpen size={24} color="var(--accent-primary)" />
            <span className="mode-title">Modo Estudio</span>
          </div>
          <span className="mode-desc">
            Repasa todas las preguntas del banco a tu propio ritmo sin presión de tiempo.
          </span>
        </div>

        <div 
          className="mode-card"
          onClick={() => onIniciarModo('simulacro')}
        >
          <div className="mode-card-header">
            <Timer size={24} color="var(--color-warning)" />
            <span className="mode-title">Simulacro (100 Preguntas)</span>
          </div>
          <span className="mode-desc">
            Prueba de examen real con cronómetro en tiempo real y reporte al finalizar.
          </span>
        </div>

        <div 
          className="mode-card"
          onClick={() => onIniciarModo('repaso')}
        >
          <div className="mode-card-header">
            <Target size={24} color="var(--color-success)" />
            <span className="mode-title">Repaso Inteligente</span>
          </div>
          <span className="mode-desc">
            Algoritmo adaptativo: prioriza automáticamente las preguntas que más has fallado.
          </span>
        </div>
      </div>
    </div>
  );
}
