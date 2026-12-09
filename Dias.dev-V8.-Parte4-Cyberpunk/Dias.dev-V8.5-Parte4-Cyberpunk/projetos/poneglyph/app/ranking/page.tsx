'use client';

import { useState } from 'react';

const rankingExemplo = [
  { nome: 'JoyBoyTeorico', acertos: 5, berries: 150000 },
  { nome: 'RobinHistorica', acertos: 3, berries: 98000 },
  { nome: 'LuffyFan', acertos: 2, berries: 52000 },
];

export default function RankingPage() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-center mb-8">🏆 Ranking dos Teóricos 🏆</h1>
      
      <div className="max-w-2xl mx-auto space-y-3">
        {rankingExemplo.map((user, index) => (
          <div key={user.nome} className="bg-gray-800 rounded-xl p-4 flex items-center gap-4 border border-gray-700">
            <div className="text-2xl font-bold w-10 text-center">
              {index === 0 ? '👑' : index === 1 ? '🥈' : index === 2 ? '🥉' : `#${index+1}`}
            </div>
            <div className="flex-1">
              <div className="font-bold">{user.nome}</div>
              <div className="text-sm text-gray-400">🎯 {user.acertos} acertos</div>
            </div>
            <div className="text-right">
              <div className="text-yellow-400 font-bold">{user.berries.toLocaleString()} ₿</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}