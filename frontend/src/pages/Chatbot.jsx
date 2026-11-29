import React, { useState, useRef, useEffect } from 'react';
import {
  MessageSquare,
  Send,
  Sparkles,
  ChevronDown,
  ChevronUp,
  AlertCircle,
  Database,
  Bot,
  User,
} from 'lucide-react';
import { enviarPregunta } from '../api/cliente';

/**
 * Traduce el código de error de IA del backend a un mensaje claro para el usuario.
 */
function traducirErrorIA(err) {
  const msg = err.message || '';
  if (msg.includes('servicio_ia_no_disponible')) {
    return 'El asistente no está disponible en este momento.';
  }
  if (msg.includes('cuota_ia_agotada')) {
    return 'Se alcanzó el límite del servicio de IA. Intenta más tarde.';
  }
  if (msg.includes('servicio_ia_saturado')) {
    return 'El servicio de IA está saturado. Intenta de nuevo en unos minutos.';
  }
  return msg || 'Ocurrió un error al consultar los datos.';
}

/**
 * Convierte texto enriquecido simple sin librerías:
 * - Líneas que empiezan con "###" se muestran como título pequeño en negrita.
 * - Texto entre dobles asteriscos (**así**) se muestra en negrita.
 * - Líneas que empiezan con "* " o "- " se muestran como elementos de lista.
 * - Líneas "---" se muestran como separador horizontal.
 * - Los demás saltos de línea se respetan.
 */
function formatearTextoResumen(texto) {
  if (!texto) return null;

  const parsearNegrita = (lineaTexto) => {
    const partes = lineaTexto.split(/(\*\*.*?\*\*)/g);
    return partes.map((parte, i) => {
      if (parte.startsWith('**') && parte.endsWith('**')) {
        return (
          <strong key={i} className="font-bold text-slate-900">
            {parte.slice(2, -2)}
          </strong>
        );
      }
      return parte;
    });
  };

  const lineas = texto.split('\n');
  return (
    <div className="space-y-1.5">
      {lineas.map((linea, idx) => {
        const trimmed = linea.trim();

        // 1. Separador "---"
        if (trimmed === '---') {
          return <hr key={idx} className="my-2 border-slate-200" />;
        }

        // 2. Título pequeño "###"
        if (trimmed.startsWith('###')) {
          const contenidoTitulo = trimmed.replace(/^###\s*/, '');
          return (
            <h5 key={idx} className="font-bold text-slate-900 text-xs mt-2 mb-1">
              {parsearNegrita(contenidoTitulo)}
            </h5>
          );
        }

        // 3. Elementos de lista "* " o "- "
        if (trimmed.startsWith('* ') || trimmed.startsWith('- ')) {
          const contenidoItem = trimmed.slice(2);
          return (
            <div key={idx} className="flex items-start gap-2 pl-2">
              <span className="w-1.5 h-1.5 rounded-full bg-slate-500 shrink-0 mt-1.5" />
              <span className="flex-1">{parsearNegrita(contenidoItem)}</span>
            </div>
          );
        }

        // 4. Línea vacía
        if (!trimmed) {
          return <div key={idx} className="h-1" />;
        }

        // 5. Línea normal
        return (
          <p key={idx} className="leading-relaxed">
            {parsearNegrita(linea)}
          </p>
        );
      })}
    </div>
  );
}

const PREGUNTAS_SUGERIDAS = [
  '¿Qué productos tienen riesgo de agotamiento?',
  '¿Qué sucursal vende menos?',
  '¿Qué productos son de baja rotación?',
];

export default function Chatbot() {
  const [mensajes, setMensajes] = useState([]);
  const [inputPregunta, setInputPregunta] = useState('');
  const [cargando, setCargando] = useState(false);
  const [fuentesAbiertas, setFuentesAbiertas] = useState({});
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [mensajes, cargando]);

  const toggleFuentes = (idx) => {
    setFuentesAbiertas((prev) => ({
      ...prev,
      [idx]: !prev[idx],
    }));
  };

  const handleEnviar = async (textoParaEnviar) => {
    const preguntaFinal = (textoParaEnviar || inputPregunta).trim();
    if (!preguntaFinal || cargando) return;

    if (preguntaFinal.length > 500) {
      alert('La pregunta no puede superar los 500 caracteres.');
      return;
    }

    const nuevoMensajeUsuario = {
      tipo: 'usuario',
      texto: preguntaFinal,
      fecha: new Date(),
    };

    setMensajes((prev) => [...prev, nuevoMensajeUsuario]);
    setInputPregunta('');
    setCargando(true);

    try {
      const data = await enviarPregunta(preguntaFinal);
      const nuevoMensajeAsistente = {
        tipo: 'asistente',
        texto: data.respuesta,
        tools_usadas: data.tools_usadas || [],
        resumen_resultados: data.resumen_resultados || [],
        fecha: new Date(),
      };
      setMensajes((prev) => [...prev, nuevoMensajeAsistente]);
    } catch (err) {
      const nuevoMensajeError = {
        tipo: 'error',
        texto: traducirErrorIA(err),
        fecha: new Date(),
      };
      setMensajes((prev) => [...prev, nuevoMensajeError]);
    } finally {
      setCargando(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleEnviar();
    }
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto flex flex-col h-[calc(100vh-8rem)]">
      {/* Encabezado */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 shrink-0">
        <div>
          <div className="flex items-center gap-2">
            <Bot className="w-6 h-6 text-emerald-600" />
            <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
              Asistente de Datos
            </h1>
          </div>
          <p className="text-sm text-slate-500 mt-0.5">
            Respuestas basadas en los datos del sistema
          </p>
        </div>
      </div>

      {/* Tarjeta de Chat */}
      <div className="bg-white rounded-2xl shadow-sm border border-slate-200/80 flex-1 flex flex-col overflow-hidden">
        {/* Área de mensajes con scroll */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {mensajes.length === 0 && (
            <div className="h-full flex flex-col items-center justify-center text-center p-6 space-y-5">
              <div className="w-16 h-16 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center shadow-inner">
                <Sparkles className="w-8 h-8" />
              </div>
              <div className="max-w-md">
                <h3 className="text-base font-bold text-slate-900">
                  ¿En qué puedo ayudarte hoy?
                </h3>
                <p className="text-xs text-slate-500 mt-1">
                  Consulta información de ventas, inventario, clientes y productos del ERP directamente en lenguaje natural.
                </p>
              </div>

              {/* Tres sugerencias de preguntas antes de la primera pregunta */}
              <div className="w-full max-w-lg space-y-2 pt-2">
                <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block mb-2">
                  Preguntas sugeridas
                </span>
                <div className="flex flex-col gap-2">
                  {PREGUNTAS_SUGERIDAS.map((sug, i) => (
                    <button
                      key={i}
                      onClick={() => handleEnviar(sug)}
                      className="text-left text-xs bg-slate-50 hover:bg-emerald-50 hover:text-emerald-900 hover:border-emerald-200 border border-slate-200 rounded-xl px-4 py-2.5 transition-colors text-slate-700 flex items-center justify-between group"
                    >
                      <span>{sug}</span>
                      <Send className="w-3.5 h-3.5 text-slate-300 group-hover:text-emerald-600 transition-colors" />
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {mensajes.map((m, idx) => {
            if (m.tipo === 'usuario') {
              return (
                <div key={idx} className="flex justify-end">
                  <div className="max-w-[80%] bg-emerald-600 text-white rounded-2xl rounded-tr-sm px-4 py-3 shadow-sm text-xs whitespace-pre-line">
                    {m.texto}
                  </div>
                </div>
              );
            }

            if (m.tipo === 'error') {
              return (
                <div key={idx} className="flex justify-start">
                  <div className="max-w-[85%] bg-rose-50 border border-rose-200 text-rose-800 rounded-2xl rounded-tl-sm p-4 text-xs flex items-start gap-2.5 shadow-sm">
                    <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                    <div>
                      <p className="font-semibold text-rose-900">Aviso del Asistente</p>
                      <p className="mt-0.5">{m.texto}</p>
                    </div>
                  </div>
                </div>
              );
            }

            // Mensaje del Asistente
            return (
              <div key={idx} className="flex justify-start">
                <div className="max-w-[85%] bg-white border border-slate-200/90 rounded-2xl rounded-tl-sm p-4 text-xs shadow-sm space-y-3">
                  {/* Contenido con formato enriquecido */}
                  <div className="text-slate-800 text-xs">
                    {formatearTextoResumen(m.texto)}
                  </div>

                  {/* Metadatos y fuentes */}
                  <div className="pt-2 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2">
                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 text-amber-700 border border-amber-200/60">
                      Generado por IA
                    </span>

                    {m.tools_usadas && m.tools_usadas.length > 0 && (
                      <button
                        onClick={() => toggleFuentes(idx)}
                        className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-700 hover:text-emerald-800 transition-colors"
                      >
                        <Database className="w-3 h-3" />
                        <span>Ver fuentes ({m.tools_usadas.length})</span>
                        {fuentesAbiertas[idx] ? (
                          <ChevronUp className="w-3 h-3" />
                        ) : (
                          <ChevronDown className="w-3 h-3" />
                        )}
                      </button>
                    )}
                  </div>

                  {/* Panel desplegable de fuentes */}
                  {fuentesAbiertas[idx] && (
                    <div className="bg-slate-50 rounded-xl p-3 border border-slate-200/70 space-y-2 mt-2 text-[11px]">
                      <div>
                        <span className="font-semibold text-slate-700 block mb-1">
                          Herramientas consultadas:
                        </span>
                        <div className="flex flex-wrap gap-1">
                          {m.tools_usadas.map((t, ti) => (
                            <code
                              key={ti}
                              className="bg-slate-200 text-slate-800 px-1.5 py-0.5 rounded text-[10px] font-mono"
                            >
                              {t}
                            </code>
                          ))}
                        </div>
                      </div>

                      {m.resumen_resultados && m.resumen_resultados.length > 0 && (
                        <div className="pt-1.5 border-t border-slate-200">
                          <span className="font-semibold text-slate-700 block mb-1">
                            Resumen de resultados:
                          </span>
                          <ul className="list-disc list-inside text-slate-600 space-y-0.5">
                            {m.resumen_resultados.map((r, ri) => (
                              <li key={ri}>
                                <span className="font-medium text-slate-700">{r.tool}</span>: {r.sin_datos ? 'Sin datos' : `${r.total_items ?? 'OK'} registros procesados`}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            );
          })}

          {/* Animación "Consultando los datos..." */}
          {cargando && (
            <div className="flex justify-start">
              <div className="bg-white border border-slate-200 rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm text-xs flex items-center gap-2 text-slate-600">
                <div className="flex gap-1 items-center">
                  <span className="w-2 h-2 rounded-full bg-emerald-600 animate-bounce" style={{ animationDelay: '0ms' }} />
                  <span className="w-2 h-2 rounded-full bg-emerald-600 animate-bounce" style={{ animationDelay: '150ms' }} />
                  <span className="w-2 h-2 rounded-full bg-emerald-600 animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
                <span className="font-medium text-slate-700">Consultando los datos...</span>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input y botón enviar */}
        <div className="p-4 bg-slate-50 border-t border-slate-200">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleEnviar();
            }}
            className="flex items-center gap-2"
          >
            <div className="relative flex-1">
              <input
                type="text"
                maxLength={500}
                value={inputPregunta}
                onChange={(e) => setInputPregunta(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Escribe tu consulta sobre el negocio (máx. 500 caracteres)..."
                disabled={cargando}
                className="w-full bg-white border border-slate-300 rounded-xl pl-4 pr-14 py-2.5 text-xs text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-emerald-500 disabled:opacity-60"
              />
              <span className="absolute right-3 top-1/2 -translate-y-1/2 text-[10px] text-slate-400 pointer-events-none">
                {inputPregunta.length}/500
              </span>
            </div>

            <button
              type="submit"
              disabled={cargando || !inputPregunta.trim()}
              className="bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2.5 rounded-xl text-xs font-semibold shadow-sm transition-all disabled:opacity-40 flex items-center gap-1.5 shrink-0"
            >
              <span>Enviar</span>
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
