import React from 'react';
import { Clock } from 'lucide-react';

export default function Proximamente({ modulo }) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-12 text-center max-w-lg mx-auto mt-12">
      <div className="w-14 h-14 bg-emerald-50 text-emerald-600 rounded-full flex items-center justify-center mx-auto mb-4">
        <Clock className="w-7 h-7" />
      </div>
      <h2 className="text-xl font-bold text-slate-800 mb-2">Módulo de {modulo}</h2>
      <p className="text-sm text-slate-500 mb-6">
        Esta sección se encuentra en desarrollo y estará disponible en las siguientes fases (4B y 4C).
      </p>
      <div className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-slate-100 text-slate-700">
        Próximamente
      </div>
    </div>
  );
}
