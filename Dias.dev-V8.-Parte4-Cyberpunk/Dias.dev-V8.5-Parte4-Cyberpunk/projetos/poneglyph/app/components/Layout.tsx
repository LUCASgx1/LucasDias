'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useSession, signIn, signOut } from 'next-auth/react';

export default function Layout({ children }: { children: React.ReactNode }) {
  // Estado para controlar o modo escuro/claro
  const [darkMode, setDarkMode] = useState(true);
  const { data: session } = useSession();

  // Sempre que o darkMode mudar, aplica a classe 'dark' no HTML
  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [darkMode]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-purple-900/20 to-gray-900">
      
      {/* ========== BARRA DE NAVEGAÇÃO (MENU) ========== */}
      <nav className="border-b border-yellow-500/30 bg-black/80 backdrop-blur-lg sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 py-3 flex justify-between items-center flex-wrap gap-4">
          
          {/* Logo do site */}
          <Link href="/" className="flex items-center gap-2 group">
            <span className="text-3xl group-hover:rotate-12 transition">📜</span>
            <span className="font-bold text-xl bg-gradient-to-r from-yellow-400 to-purple-500 bg-clip-text text-transparent">
              Poneglyph Theories
            </span>
          </Link>
          
          {/* Links do menu */}
          <div className="flex gap-4 items-center flex-wrap">
            <Link href="/teorias" className="hover:text-yellow-400 transition font-medium">
              📖 Teorias
            </Link>
            <Link href="/ranking" className="hover:text-yellow-400 transition font-medium">
              🏆 Ranking
            </Link>
            
            {/* Se usuário está logado, mostra opções */}
            {session ? (
              <>
                <Link href="/nova-teoria" className="bg-yellow-500 text-black px-4 py-2 rounded-full font-bold hover:bg-yellow-400 transition text-sm">
                  ✍️ + Postar Teoria
                </Link>
                <Link href={`/perfil/${session.user?.email}`} className="flex items-center gap-2">
                  <img src={session.user?.image || '/default-avatar.png'} className="w-8 h-8 rounded-full border-2 border-yellow-500" />
                  <span className="text-sm hidden sm:inline">{session.user?.name}</span>
                </Link>
                <button onClick={() => signOut()} className="text-red-400 text-sm hover:text-red-300">
                  Sair
                </button>
              </>
            ) : (
              // Se NÃO está logado, mostra botão de login
              <button onClick={() => signIn('google')} className="bg-purple-600 px-4 py-2 rounded-full text-sm hover:bg-purple-500 transition">
                🚢 Entrar com Google
              </button>
            )}
            
            {/* Botão de modo escuro/claro */}
            <button onClick={() => setDarkMode(!darkMode)} className="text-2xl">
              {darkMode ? '☀️' : '🌙'}
            </button>
          </div>
        </div>
      </nav>
      
      {/* ========== CONTEÚDO PRINCIPAL ========== */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        {children}
      </main>
      
      {/* ========== RODAPÉ (FOOTER) ========== */}
      <footer className="border-t border-purple-500/30 py-6 text-center text-gray-400 text-sm">
        <p>⚓ Poneglyph Theories - O arquivo definitivo de teorias de One Piece</p>
        <p className="mt-2 text-xs">🏴‍☠️ Para os que buscam a verdade do Século Vazio</p>
      </footer>
    </div>
  );
}