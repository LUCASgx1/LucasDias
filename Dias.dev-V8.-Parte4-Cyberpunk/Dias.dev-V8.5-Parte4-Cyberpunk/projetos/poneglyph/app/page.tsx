'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import TheoryCard from './components/TheoryCard';

// Dados temporários para teste (depois substituímos pelo banco de dados)
const teoriasExemplo = [
  {
    _id: '1',
    title: 'Luffy é o Joy Boy - A prova final',
    slug: 'luffy-joy-boy',
    excerpt: 'Uma análise profunda sobre as evidências que ligam Luffy ao lendário Joy Boy...',
    tags: ['Luffy', 'JoyBoy', 'ReinoAntigo'],
    level: 'Viagem total',
    spoilerLevel: 'pesado',
    votes: 47,
    views: 320,
    readingTime: 8,
    createdAt: new Date().toISOString(),
    authorName: 'JoyBoyTeorico',
    authorAvatar: '/default-avatar.png'
  },
  {
    _id: '2',
    title: 'O verdadeiro poder da Akuma no Mi de Luffy',
    slug: 'poder-gomu-gomu',
    excerpt: 'A teoria sobre o verdadeiro nome da fruta do Luffy e seu poder real...',
    tags: ['Luffy', 'AkumaNoMi', 'Gear5'],
    level: 'Oda é Deus',
    spoilerLevel: 'pesado',
    votes: 128,
    views: 890,
    readingTime: 6,
    createdAt: new Date().toISOString(),
    authorName: 'RobinHistorica',
    authorAvatar: '/default-avatar.png'
  },
  {
    _id: '3',
    title: 'Shanks vai morrer em Elbaf?',
    slug: 'morte-shanks-elbaf',
    excerpt: 'Analisando os foreshadowings que indicam o destino trágico do Ruivo...',
    tags: ['Shanks', 'Elbaf', 'Teoria'],
    level: 'Viagem parcial',
    spoilerLevel: 'leve',
    votes: 23,
    views: 156,
    readingTime: 5,
    createdAt: new Date().toISOString(),
    authorName: 'ShanksFan',
    authorAvatar: '/default-avatar.png'
  }
];

export default function Home() {
  const [teorias, setTeorias] = useState(teoriasExemplo);
  const [loading, setLoading] = useState(false);

  return (
    <div>
      {/* SEÇÃO DE DESTAQUE (HERO) */}
      <div className="text-center mb-12">
        <h1 className="text-5xl md:text-7xl font-bold mb-4">
          <span className="bg-gradient-to-r from-yellow-400 to-purple-500 bg-clip-text text-transparent">
            Poneglyph
          </span>
          <br />
          Theories
        </h1>
        <p className="text-gray-300 text-lg max-w-2xl mx-auto">
          O arquivo definitivo de teorias sobre One Piece. 
          Desvende os mistérios do Século Vazio junto com a comunidade.
        </p>
        <Link href="/nova-teoria" className="inline-block mt-6 bg-yellow-500 text-black px-8 py-3 rounded-full font-bold hover:bg-yellow-400 transition">
          📜 Publicar Nova Teoria
        </Link>
      </div>

      {/* LISTA DE TEORIAS */}
      <div className="mb-8">
        <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
          <span>⚡</span> Últimas Teorias
        </h2>
        
        {loading ? (
          <div className="text-center py-12">
            <div className="animate-spin text-4xl">🏴‍☠️</div>
            <p className="mt-4 text-gray-400">Carregando teorias...</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {teorias.map((teoria) => (
              <TheoryCard key={teoria._id} theory={teoria} />
            ))}
          </div>
        )}
      </div>

      {/* CHAMADA PARA AÇÃO */}
      <div className="mt-16 bg-gradient-to-r from-purple-900/50 to-gray-900 rounded-2xl p-8 text-center border border-purple-500/30">
        <h3 className="text-2xl font-bold mb-2">Quer encontrar o One Piece?</h3>
        <p className="text-gray-300 mb-4">Junte-se à comunidade de teóricos mais loucos do mundo!</p>
        <Link href="/ranking" className="text-yellow-400 hover:text-yellow-300 font-bold">
          Ver Ranking de Teóricos →
        </Link>
      </div>
    </div>
  );
}