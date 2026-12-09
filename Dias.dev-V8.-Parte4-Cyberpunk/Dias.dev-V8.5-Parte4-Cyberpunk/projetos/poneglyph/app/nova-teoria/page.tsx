'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

export default function NovaTeoriaPage() {
  const router = useRouter();
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [tags, setTags] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    alert(`Teoria "${title}" publicada! +50.000 Berries 🏴‍☠️`);
    router.push('/');
  };

  return (
    <div>
      <h1 className="text-3xl font-bold mb-2">✍️ Criar Nova Teoria</h1>
      <p className="text-gray-400 mb-6">Compartilhe suas ideias com a comunidade!</p>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-1">Título</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 focus:outline-none focus:border-yellow-500"
            required
          />
        </div>
        
        <div>
          <label className="block text-sm font-medium mb-1">Tags (separadas por vírgula)</label>
          <input
            type="text"
            value={tags}
            onChange={(e) => setTags(e.target.value)}
            placeholder="Luffy, JoyBoy, OnePiece"
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 focus:outline-none focus:border-yellow-500"
          />
        </div>
        
        <div>
          <label className="block text-sm font-medium mb-1">Conteúdo da Teoria</label>
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            rows={10}
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 focus:outline-none focus:border-yellow-500"
            required
          />
        </div>
        
        <button
          type="submit"
          className="bg-yellow-500 text-black px-6 py-2 rounded-lg font-bold hover:bg-yellow-400 transition"
        >
          🏴‍☠️ Publicar Teoria (+50.000 Berries)
        </button>
      </form>
    </div>
  );
}