'use client';

import { useState } from 'react';
import { useEditor, EditorContent } from '@tiptap/react';
import StarterKit from '@tiptap/starter-kit';
import Image from '@tiptap/extension-image';
import Link from '@tiptap/extension-link';

interface TheoryEditorProps {
  onSave: (data: any) => void;
}

export default function TheoryEditor({ onSave }: TheoryEditorProps) {
  const [title, setTitle] = useState('');
  const [tags, setTags] = useState('');
  const [level, setLevel] = useState('Pé no chão');
  const [spoilerLevel, setSpoilerLevel] = useState('nenhum');
  
  const editor = useEditor({
    extensions: [
      StarterKit,
      Image.configure({ inline: true }),
      Link.configure({ openOnClick: false })
    ],
    content: '<p>Escreva sua teoria aqui... 📜</p>',
    editorProps: {
      attributes: {
        class: 'prose prose-invert max-w-none min-h-[400px] focus:outline-none p-4 bg-gray-900/50 rounded-xl border border-purple-500/30'
      }
    }
  });
  
  const insertSpoiler = () => {
    editor?.chain().focus().toggleMark('spoiler').run();
  };
  
  const insertImage = () => {
    const url = prompt('Cole o URL da imagem do mangá:');
    if (url) editor?.chain().focus().setImage({ src: url }).run();
  };
  
  const handleSubmit = async () => {
    if (!title.trim()) {
      alert('Dê um título para sua teoria!');
      return;
    }
    
    const content = editor?.getHTML();
    const readingTime = Math.ceil((content?.length || 0) / 1500);
    
    const theoryData = {
      title,
      tags: tags.split(',').map(t => t.trim()).filter(t => t),
      level,
      spoilerLevel,
      content,
      readingTime
    };
    
    onSave(theoryData);
  };
  
  return (
    <div className="space-y-6">
      <input
        type="text"
        placeholder="🏴‍☠️ Título da sua teoria..."
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        className="w-full bg-gray-800 border border-purple-500 rounded-xl px-6 py-4 text-2xl font-bold focus:outline-none focus:border-yellow-500"
      />
      
      <div className="flex gap-4 flex-wrap">
        <input
          type="text"
          placeholder="Tags separadas por vírgula (ex: Luffy, JoyBoy, VoidCentury)"
          value={tags}
          onChange={(e) => setTags(e.target.value)}
          className="flex-1 bg-gray-800 border border-purple-500 rounded-xl px-4 py-2 focus:outline-none focus:border-yellow-500"
        />
        
        <select value={level} onChange={(e) => setLevel(e.target.value)} className="bg-gray-800 border border-purple-500 rounded-xl px-4 py-2 focus:outline-none">
          <option>Pé no chão</option>
          <option>Viagem parcial</option>
          <option>Viagem total</option>
          <option>Oda é Deus</option>
        </select>
        
        <select value={spoilerLevel} onChange={(e) => setSpoilerLevel(e.target.value)} className="bg-gray-800 border border-purple-500 rounded-xl px-4 py-2 focus:outline-none">
          <option value="nenhum">Sem spoilers</option>
          <option value="leve">⚠️ Spoiler leve</option>
          <option value="pesado">⚠️ Spoiler pesado</option>
          <option value="morte confirmada">💀 Morte confirmada</option>
        </select>
      </div>
      
      <div className="flex gap-2 bg-gray-800 p-2 rounded-xl border border-purple-500/50 flex-wrap">
        <button onClick={() => editor?.chain().focus().toggleBold().run()} className="px-3 py-1 rounded hover:bg-gray-700 font-bold">B</button>
        <button onClick={() => editor?.chain().focus().toggleItalic().run()} className="px-3 py-1 rounded hover:bg-gray-700 italic">I</button>
        <button onClick={() => editor?.chain().focus().toggleHeading({ level: 2 }).run()} className="px-3 py-1 rounded hover:bg-gray-700">H2</button>
        <button onClick={() => editor?.chain().focus().toggleHeading({ level: 3 }).run()} className="px-3 py-1 rounded hover:bg-gray-700">H3</button>
        <button onClick={insertImage} className="px-3 py-1 rounded hover:bg-gray-700">🖼️ Imagem</button>
        <button onClick={insertSpoiler} className="px-3 py-1 rounded hover:bg-gray-700 bg-red-900/50">⚠️ Spoiler</button>
        <button onClick={() => editor?.chain().focus().toggleBulletList().run()} className="px-3 py-1 rounded hover:bg-gray-700">• Lista</button>
        <button onClick={() => editor?.chain().focus().toggleOrderedList().run()} className="px-3 py-1 rounded hover:bg-gray-700">1. Lista</button>
      </div>
      
      <EditorContent editor={editor} />
      
      <div className="flex justify-end">
        <button
          onClick={handleSubmit}
          className="bg-gradient-to-r from-yellow-500 to-purple-600 px-8 py-3 rounded-full font-bold text-lg hover:scale-105 transition shadow-lg"
        >
          🏴‍☠️ Publicar Teoria (+50.000 Berries)
        </button>
      </div>
    </div>
  );
}