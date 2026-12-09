'use client';

import Link from 'next/link';
import { formatDistanceToNow } from 'date-fns';
import { ptBR } from 'date-fns/locale';

interface TheoryCardProps {
  theory: {
    _id: string;
    title: string;
    slug: string;
    excerpt: string;
    tags: string[];
    level: string;
    spoilerLevel: string;
    votes: number;
    views: number;
    readingTime: number;
    createdAt: string;
    authorName: string;
    authorAvatar: string;
  };
}

const levelColors: Record<string, string> = {
  'Pé no chão': 'bg-green-500/20 text-green-400 border-green-500',
  'Viagem parcial': 'bg-blue-500/20 text-blue-400 border-blue-500',
  'Viagem total': 'bg-purple-500/20 text-purple-400 border-purple-500',
  'Oda é Deus': 'bg-red-500/20 text-red-400 border-red-500 animate-pulse'
};

export default function TheoryCard({ theory }: TheoryCardProps) {
  return (
    <div className="bg-gray-800/50 backdrop-blur-sm rounded-2xl border border-purple-500/30 p-5 hover:border-yellow-500 transition-all hover:transform hover:-translate-y-1">
      
      <div className="flex justify-between items-start mb-3 flex-wrap gap-2">
        <div className="flex gap-2 flex-wrap">
          {theory.tags.slice(0, 3).map(tag => (
            <span key={tag} className="text-xs bg-purple-900/50 px-2 py-1 rounded-full text-purple-300">
              #{tag}
            </span>
          ))}
        </div>
        <span className={`text-xs px-3 py-1 rounded-full border ${levelColors[theory.level]} font-bold`}>
          {theory.level}
        </span>
      </div>
      
      <Link href={`/teoria/${theory.slug}`}>
        <h3 className="text-xl font-bold text-yellow-400 hover:text-yellow-300 transition mb-2 line-clamp-1">
          {theory.title}
        </h3>
      </Link>
      
      <p className="text-gray-300 text-sm mb-4 line-clamp-2">
        {theory.excerpt}
      </p>
      
      <div className="flex justify-between items-center text-sm text-gray-400 flex-wrap gap-2">
        <div className="flex items-center gap-2">
          <img src={theory.authorAvatar} className="w-5 h-5 rounded-full" />
          <span>{theory.authorName}</span>
          <span>•</span>
          <span>{new Date(theory.createdAt).toLocaleDateString('pt-BR')}</span>
        </div>
        <div className="flex gap-3">
          <span>👍 {theory.votes}</span>
          <span>👁️ {theory.views}</span>
          <span>⏱️ {theory.readingTime} min</span>
        </div>
      </div>
      
      {theory.spoilerLevel !== 'nenhum' && (
        <div className="mt-3 text-xs bg-red-900/50 text-red-300 px-2 py-1 rounded-full inline-block">
          ⚠️ Spoiler do mangá ({theory.spoilerLevel})
        </div>
      )}
    </div>
  );
}