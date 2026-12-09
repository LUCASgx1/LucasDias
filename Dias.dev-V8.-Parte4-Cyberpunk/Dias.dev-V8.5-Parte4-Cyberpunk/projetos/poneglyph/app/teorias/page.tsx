'use client';

import { useState } from 'react';
import TheoryCard from '../components/TheoryCard';

const teoriasExemplo = [
  {
    _id: '1',
    title: 'Luffy é o Joy Boy',
    slug: 'luffy-joy-boy',
    excerpt: 'Teoria sobre Luffy ser o Joy Boy...',
    tags: ['Luffy', 'JoyBoy'],
    level: 'Viagem total',
    spoilerLevel: 'pesado',
    votes: 47,
    views: 320,
    readingTime: 5,
    createdAt: new Date().toISOString(),
    authorName: 'JoyBoyTeorico',
    authorAvatar: '/default-avatar.png'
  }
];

export default function TeoriasPage() {
  const [filtro, setFiltro] = useState('todas');

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">📖 Todas as Teorias</h1>
      
      <div className="flex gap-2 mb-6 flex-wrap">
        <button onClick={() => setFiltro('todas')} className="bg-purple-600 px-3 py-1 rounded-full text-sm">Todas</button>
        <button onClick={() => setFiltro('Pé no chão')} className="bg-green-600 px-3 py-1 rounded-full text-sm">Pé no chão</button>
        <button onClick={() => setFiltro('Viagem total')} className="bg-purple-600 px-3 py-1 rounded-full text-sm">Viagem total</button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {teoriasExemplo.map((teoria) => (
          <TheoryCard key={teoria._id} theory={teoria} />
        ))}
      </div>
    </div>
  );
}