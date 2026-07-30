import React, { useState, useEffect, useRef } from 'react';
import preguntasData from './data/preguntas.json';
import { cargarProgreso, inicializarProgreso, registrarRespuesta } from './services/storage';
import { colaEstudio, colaSimulacro, colaRepaso } from './services/logic';

import MenuPrincipal from './components/MenuPrincipal';
import PantallaPregunta from './components/PantallaPregunta';
import ResultadosSimulacro from './components/ResultadosSimulacro';
import RevisionIncorrectas from './components/RevisionIncorrectas';

export default function App() {
  const [preguntas] = useState(preguntasData);
  const [progreso, setProgreso] = useState(() => {
    const cargado = cargarProgreso();
    return inicializarProgreso(preguntasData, cargado);
  });

  // Pantalla actual: 'menu' | 'pregunta' | 'resultados' | 'revision'
  const [pantalla, setPantalla] = useState('menu');

  // Estado de la sesión de juego
  const [modo, setModo] = useState(''); // 'estudio' | 'simulacro' | 'repaso'
  const [cola, setCola] = useState([]);
  const [indice, setIndice] = useState(0);
  const [respuestasSimulacro, setRespuestasSimulacro] = useState([]);
  const [incorrectasRevision, setIncorrectasRevision] = useState([]);

  // Estado del Cronómetro (Simulacro)
  const [segundosTranscurridos, setSegundosTranscurridos] = useState(0);
  const timerRef = useRef(null);

  // Limpiar timer al desmontar o cambiar de pantalla
  const detenerCronometro = () => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
  };

  useEffect(() => {
    return () => detenerCronometro();
  }, []);

  const iniciarModo = (nuevoModo) => {
    detenerCronometro();
    setModo(nuevoModo);
    setIndice(0);
    setRespuestasSimulacro([]);

    let nuevaCola = [];
    if (nuevoModo === 'estudio') {
      nuevaCola = colaEstudio(preguntas);
    } else if (nuevoModo === 'simulacro') {
      nuevaCola = colaSimulacro(preguntas, 100);
      setSegundosTranscurridos(0);
      
      // Iniciar timer
      timerRef.current = setInterval(() => {
        setSegundosTranscurridos((prev) => prev + 1);
      }, 1000);
    } else if (nuevoModo === 'repaso') {
      nuevaCola = colaRepaso(preguntas, progreso);
    }

    setCola(nuevaCola);
    setPantalla('pregunta');
  };

  const handleResponder = (pregunta, seleccion, esCorrecta) => {
    if (modo === 'estudio' || modo === 'repaso') {
      const nuevoProgreso = registrarRespuesta(pregunta.id, esCorrecta, progreso);
      setProgreso(nuevoProgreso);
    } else if (modo === 'simulacro') {
      setRespuestasSimulacro((prev) => [
        ...prev,
        { pregunta, seleccion, correcta: esCorrecta }
      ]);
    }
  };

  const handleSiguiente = () => {
    if (indice + 1 < cola.length) {
      setIndice((prev) => prev + 1);
    } else {
      // Fin de la sesión
      detenerCronometro();
      if (modo === 'simulacro') {
        setPantalla('resultados');
      } else {
        alert('Has completado todas las preguntas de esta sesión.');
        setPantalla('menu');
      }
    }
  };

  const handleRevisarIncorrectas = (listaIncorrectas) => {
    setIncorrectasRevision(listaIncorrectas);
    setPantalla('revision');
  };

  const handleVolverMenu = () => {
    detenerCronometro();
    setPantalla('menu');
  };

  return (
    <div className="app-viewport">
      {/* Header fijo */}
      <header className="app-header">
        <div className="brand-title" onClick={handleVolverMenu} style={{ cursor: 'pointer' }}>
          <span className="brand-icon">📘</span>
          <span>Examen Complexivo</span>
        </div>
      </header>

      {/* Renderizado de Pantallas */}
      <main style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        {pantalla === 'menu' && (
          <MenuPrincipal
            preguntas={preguntas}
            progreso={progreso}
            onIniciarModo={iniciarModo}
            setProgreso={setProgreso}
          />
        )}

        {pantalla === 'pregunta' && cola.length > 0 && (
          <PantallaPregunta
            pregunta={cola[indice]}
            indice={indice}
            total={cola.length}
            modo={modo}
            segundosTranscurridos={segundosTranscurridos}
            onResponder={handleResponder}
            onSiguiente={handleSiguiente}
            onVolverMenu={handleVolverMenu}
          />
        )}

        {pantalla === 'resultados' && (
          <ResultadosSimulacro
            respuestas={respuestasSimulacro}
            segundosTranscurridos={segundosTranscurridos}
            onRevisarIncorrectas={handleRevisarIncorrectas}
            onVolverMenu={handleVolverMenu}
          />
        )}

        {pantalla === 'revision' && (
          <RevisionIncorrectas
            incorrectas={incorrectasRevision}
            onVolverMenu={handleVolverMenu}
          />
        )}
      </main>
    </div>
  );
}
