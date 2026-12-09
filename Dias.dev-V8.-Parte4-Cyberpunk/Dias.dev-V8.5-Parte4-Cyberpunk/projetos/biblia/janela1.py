import customtkinter as tk
from biblia import ordem_biblica, novo_testamento, conjunto
import json
import unicodedata 
import os
import sys
import subprocess
from PIL import Image
from datetime import datetime

class Janela1Frame(tk.CTkFrame):
    def __init__(self, parent, config, controller):
        super().__init__(parent, fg_color=config["tema"])
        self.config = config
        self.fonte_atual = self.carregar_fonte()
        self.controller = controller

        self.current_clicked_verse = ""
        self.nome_livro_atual = ""
        self.nome_arquivo_atual = ""
        self.dados_livro_atual = []
        self.indice_capitulo = [0]
        self.modo_selecao_versiculos = False
        self.versiculos_selecionados = {}

        # Sub-frames para alternar entre Seleção de Livro e Leitor
        self.frame_selecao = tk.CTkFrame(self, fg_color=config["tema"])
        self.frame_leitor = tk.CTkFrame(self, fg_color=config["tema"])

        self._construir_selecao()
        self._construir_leitor()

        self.mostrar_selecao()

    def atualizar_config(self, config):
        self.config = config
        self.configure(fg_color=config["tema"])
        self.frame_selecao.configure(fg_color=config["tema"])
        self.frame_leitor.configure(fg_color=config["tema"])

    def mostrar_selecao(self):
        self.frame_leitor.pack_forget()
        self.frame_selecao.pack(fill="both", expand=True)

    def _construir_selecao(self):
        remove = tk.CTkButton(
            self.frame_selecao,
            text='Voltar ao Início',
            fg_color=self.config['widgets'],
            hover_color='orange',
            text_color=self.config['texto botoes'],
            command=lambda: self.controller("inicio")
        )
        remove.configure(width=100, height=30, corner_radius=8)
        remove.pack(anchor='ne', pady=5, padx=10)

        label = tk.CTkLabel(
            self.frame_selecao, 
            text='Bíblia NVI - Antigo Testamento',
            text_color=self.config['texto'],
            font=('Arial', 32, 'bold')
        )
        label.pack(pady=10)

        menu = tk.CTkScrollableFrame( 
            self.frame_selecao, 
            fg_color=self.config['tema'], 
            width=700,
            height=800
        )
        
        campo_pesquisa = tk.CTkFrame(menu, fg_color=self.config['tema'])
        campo_pesquisa.pack(pady=10)

        container_entrada = tk.CTkFrame(campo_pesquisa, fg_color=self.config['tema'])
        container_entrada.pack(side="left", padx=(0, 10))

        pesquisar = tk.CTkEntry(
            container_entrada,
            placeholder_text="Digite o nome do livro...",
            font=('Arial', 18),
            placeholder_text_color=self.config['remove botoes'],
            fg_color=self.config["tema"],
            text_color=self.config['remove botoes'],
            border_width=1,
            border_color=self.config['remove botoes'],
            width=600,
            height=45
        )
        pesquisar.pack(side="top")

        frame_sugestoes = tk.CTkFrame(container_entrada, fg_color=self.config['tema'], width=600)

        botao_pesquisa = tk.CTkButton(
            campo_pesquisa,
            text='🔍',
            width=50,
            height=45,
            font=('Arial', 18),
            fg_color=self.config["tema"],
            text_color=self.config["texto"],
            hover_color='orange',
            command=lambda: pesquisa()
        )
        botao_pesquisa.pack(side='left', anchor="n")

        sugestoes_botoes = []
        indice_sugestao_foco = [-1]
        botoes_livros = []
        indice_livro_foco = [-1]

        def atualizar_destaque_livros():
            for idx, (btn, _) in enumerate(botoes_livros):
                if idx == indice_livro_foco[0]:
                    btn.configure(fg_color="orange", text_color="white")
                else:
                    btn.configure(fg_color=self.config['widgets'], text_color=self.config['tema'])

        def navegar_livros(event):
            if not botoes_livros:
                return "break"
            foco = self.focus_get()
            if foco is not None and foco == pesquisar._entry:
                return
            if event.keysym == "Right":
                indice_livro_foco[0] = (indice_livro_foco[0] + 1) % len(botoes_livros)
            elif event.keysym == "Left":
                indice_livro_foco[0] = (indice_livro_foco[0] - 1) % len(botoes_livros)
            elif event.keysym == "Return":
                if indice_livro_foco[0] >= 0:
                    botoes_livros[indice_livro_foco[0]][0].invoke()
                else:
                    pesquisa()
            else:
                return
            atualizar_destaque_livros()
            return "break"
        
        def normalizar_texto(texto):
            texto = unicodedata.normalize("NFD", texto.casefold())
            return "".join(
                caractere
                for caractere in texto
                if unicodedata.category(caractere) != "Mn"
            )
            
        def atualizar_sugestoes(event=None):
            if event and event.keysym in ("Up", "Down", "Return"):
                return

            for widget in frame_sugestoes.winfo_children():
                widget.destroy()

            sugestoes_botoes.clear()
            indice_sugestao_foco[0] = -1

            texto = normalizar_texto(pesquisar.get().strip())

            if not texto:
                frame_sugestoes.pack_forget()
                return

            sugestoes = [
                livro
                for livro in conjunto
                if texto in normalizar_texto(livro)
            ]

            if sugestoes:
                frame_sugestoes.pack(side="top", fill="x", pady=(5, 0))

                for livro in sugestoes[:5]:
                    btn_sugestao = tk.CTkButton(
                        frame_sugestoes,
                        text=livro,
                        anchor="w",
                        height=35,
                        fg_color="transparent",
                        text_color=self.config["texto"],
                        border_color=self.config["texto"],
                        border_width=1,
                        hover_color="orange",
                        command=lambda l=livro: selecionar_sugestao(l)
                    )
                    btn_sugestao.pack(fill="x", padx=5, pady=2)
                    sugestoes_botoes.append((btn_sugestao, livro))
            else:
                frame_sugestoes.pack_forget()

        
        def selecionar_sugestao(livro_nome):
            pesquisar.delete(0, 'end')
            pesquisar.insert(0, livro_nome)
            frame_sugestoes.pack_forget()
            self.abrir_livro(livro_nome)

        def pesquisa():
            pesquisa_livro = normalizar_texto(pesquisar.get().strip())

            frame_sugestoes.pack_forget()

            if not pesquisa_livro:
                return

            for livro in conjunto:
                if pesquisa_livro in normalizar_texto(livro):
                    self.abrir_livro(livro)
                    break
                
        pesquisar.bind("<KeyRelease>", atualizar_sugestoes)
        pesquisar.bind("<Down>", navegar_livros)
        pesquisar.bind("<Up>", navegar_livros)
        pesquisar.bind("<Return>", navegar_livros)

        antig = tk.CTkFrame(menu)
        antig.configure(fg_color=self.config['tema'])
        antig.pack(pady=10, fill='x')
            
        for indice, livro in enumerate(ordem_biblica):
            pesq = tk.CTkButton(antig, text=livro, fg_color=self.config['widgets'], corner_radius=30, hover_color='orange', text_color=self.config['tema'], command=lambda nome=livro: self.abrir_livro(nome))
            pesq.configure(font=('Arial', 20))
            pesq.grid(row=indice // 7, column=indice % 7, padx=10, pady=10)

        def novo_testa():
            nov.destroy()
            novo = tk.CTkFrame(menu, fg_color=self.config['tema'])
            
            titulo_novo = tk.CTkLabel(
                novo,
                text="Bíblia NVI - Novo Testamento",
                text_color_disabled=self.config['cor do texto'],
                font=("Arial", 35, 'bold'),
                text_color=self.config['texto']
            )
            titulo_novo.grid(row=0, column=0, columnspan=7, pady=15)

            for indice, livro2 in enumerate(novo_testamento):
                pesq2 = tk.CTkButton(
                    novo,
                    text=livro2,
                    corner_radius=30,
                    fg_color=self.config['widgets'],
                    text_color=self.config['tema'],
                    hover_color='orange',
                    command=lambda nome_arquivo=livro2: self.abrir_livro(nome_arquivo)
                )
                pesq2.configure(font=("Arial", 20))
                pesq2.grid(row=(indice // 7) + 1, column=indice % 7, padx=10, pady=10)
            
            novo.pack(pady=10)
            
        nov = tk.CTkButton(
            antig,
            text='Ir para o Novo testamento',
            corner_radius=25,
            fg_color=self.config["tema"],
            font=('Arial', 20),
            hover_color='orange',
            text_color=self.config["texto"],
            command=novo_testa
        )
        
        nov.grid(
            row=(len(ordem_biblica) // 7) + 1,
            column=0,
            columnspan=7,
            pady=15
        )
        
        menu.pack(fill="both", expand=True, padx=20, pady=20)
    def _construir_leitor(self):
        self.frame_leitor.grid_rowconfigure(0, weight=1)
        self.frame_leitor.grid_columnconfigure(1, weight=1)

        # --- MENU LATERAL (SIDEBAR) MODERNIZADO ---
        sidebar = tk.CTkFrame(
            self.frame_leitor, 
            width=270, 
            corner_radius=0, 
            fg_color=self.config['tema']
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        # Cabeçalho / Logótipo
        logo_frame = tk.CTkFrame(sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=18, pady=(22, 16))

        logo_icon = tk.CTkLabel(
            logo_frame, 
            text="📖", 
            font=("Segoe UI", 26), 
            text_color=self.config['texto']
        )
        logo_icon.pack(side="left", padx=(0, 10))

        logo_text_frame = tk.CTkFrame(logo_frame, fg_color="transparent")
        logo_text_frame.pack(side="left")

        tk.CTkLabel(
            logo_text_frame, 
            text="Bibliou", 
            font=("Segoe UI", 20, "bold"), 
            text_color=self.config['titulo']
        ).pack(anchor="w")

        tk.CTkLabel(
            logo_text_frame, 
            text="Leitor Bíblico", 
            font=("Segoe UI", 11), 
            text_color=self.config['texto']
        ).pack(anchor="w")

        # Divisor subtil de secção
        divisor = tk.CTkFrame(sidebar, height=1, fg_color=self.config['tema'])
        divisor.pack(fill="x", padx=18, pady=(0, 14))

        # Lista de itens de navegação
        itens_menu = [
            ("🏠", "Início"),
            ("🔎", "Pesquisar"),
            ("🗒", "Minhas Anotações"),
            ("★", "Favoritos"),
            ("🎲", "Versículo Aleatório")
        ]

        def menu_lateral(acao):
            if acao == "Início":
                self.controller("inicio")
            elif acao == "Minhas Anotações":
                self.controller("janela2")
            elif acao == "Pesquisar":
                self.mostrar_selecao()
            elif acao == "Favoritos":
                self.favoritos()
            elif acao == "Versículo Aleatório":
                self.controller("janela3")

        nav_container = tk.CTkFrame(sidebar, fg_color="transparent")
        nav_container.pack(fill="x", padx=12)

        for icone, texto_menu in itens_menu:
            botao_menu = tk.CTkButton(
                nav_container,
                text=f"  {icone}   {texto_menu}",
                anchor="w",
                font=("Segoe UI", 14),
                fg_color=self.config['tema'],
                hover_color='#211b15',
                text_color=self.config['titulo'],
                corner_radius=10,
                height=42,
                command=lambda x=texto_menu: menu_lateral(x)
            )
            botao_menu.pack(fill="x", pady=3)

        # Cartão do Versículo em Destaque na Base
        frase_card = tk.CTkFrame(
            sidebar, 
            fg_color=self.config['tema'], 
            corner_radius=12,
            border_width=1,
            border_color="orange"
        )
        frase_card.pack(side="bottom", fill="x", padx=16, pady=20)

        tk.CTkLabel(
            frase_card,
            text="“Toda palavra de Deus é pura;\nele é escudo para os que nele confiam”",
            font=("Segoe UI", 15, "italic"),
            text_color=self.config['texto'],
            justify="left",
            wraplength=210
        ).pack(anchor="w", padx=12, pady=(12, 4))

        tk.CTkLabel(
            frase_card,
            text="Provérbios 30:5",
            font=("Segoe UI", 11, "bold"),
            text_color=self.config['titulo']
        ).pack(anchor="w", padx=12, pady=(0, 12))

        area = tk.CTkFrame(self.frame_leitor, fg_color=self.config['tema'], corner_radius=0)
        area.grid(row=0, column=1, sticky="nsew")
        area.grid_rowconfigure(1, weight=1)
        area.grid_columnconfigure(0, weight=1)

        header = tk.CTkFrame(area, fg_color=self.config['tema'], height=80, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(10, 0))
        header.grid_columnconfigure(1, weight=1)

        btn_voltar = tk.CTkButton(
            header,
            text="‹",
            width=40,
            height=40,
            font=("Arial", 28),
            fg_color=self.config['tema'],
            hover_color='orange',
            text_color=self.config["texto"],
            command=self.mostrar_selecao
        )
        btn_voltar.grid(row=0, column=0, rowspan=2, padx=(0, 10))

        livro_header = tk.CTkFrame(header, fg_color=self.config['tema'])
        livro_header.grid(row=0, column=1, sticky="w")

        tk.CTkLabel(livro_header, text="📖", font=("Arial", 26), text_color=self.config['cor do texto']).pack(side="left", padx=(0, 10))

        dados_livro = tk.CTkFrame(livro_header, fg_color=self.config['tema'])
        dados_livro.pack(side="left")

        self.txt_livro = tk.CTkLabel(dados_livro, text="", font=("Arial", 24, "bold"), text_color=self.config["texto"])
        self.txt_livro.pack(anchor="w")

        self.subtitulo_livro = tk.CTkLabel(
            dados_livro,
            text="",
            font=("Arial", 12),
            text_color=self.config['cor do texto']
        )
        self.subtitulo_livro.pack(anchor="w")

        self.combo_capitulo = tk.CTkComboBox(
            header,
            values=[],
            width=200,
            height=40,
            corner_radius=12,
            border_width=1,
            border_color=self.config['texto'],
            fg_color=self.config['tema'],
            button_color='orange',
            button_hover_color='orange',
            text_color=self.config["texto"],
            dropdown_fg_color=self.config['tema'],
            dropdown_hover_color='orange',
            command=self.selecionar_capitulo_combo
        )
        self.combo_capitulo.grid(row=0, column=2, rowspan=2, padx=(15, 5))

        botao_config = tk.CTkButton(
            header,
            text="📊",
            width=40,
            height=40,
            fg_color="transparent",
            hover_color="orange",
            text_color=self.config["texto"],
            font=("Arial", 29),
            command=self.abrir_menu_config
        )
        botao_config.grid(row=0, column=3, rowspan=2, padx=(5, 0))

        card = tk.CTkFrame(area, fg_color=self.config['tema'], corner_radius=15, border_width=1, border_color=self.config['texto'])
        card.grid(row=1, column=0, sticky="nsew", padx=20, pady=(10, 10))
        card.grid_rowconfigure(2, weight=1)
        card.grid_columnconfigure(0, weight=1)

        info_capitulo = tk.CTkFrame(card, fg_color=self.config['tema'])
        info_capitulo.grid(row=0, column=0, sticky="ew", padx=20, pady=(15, 5))

        textos_info = tk.CTkFrame(info_capitulo, fg_color="transparent")
        textos_info.pack(side="left", fill="x", expand=True)

        self.titulo_capitulo = tk.CTkLabel(
            textos_info,
            text="",
            font=("Arial", 24, "bold"),
            text_color=self.config["titulo"]
        )
        self.titulo_capitulo.pack(anchor="w")

        descricao_capitulo = tk.CTkLabel(
            textos_info,
            text="A Palavra de Deus",
            font=("Arial", 15),
            text_color=self.config['texto']
        )
        descricao_capitulo.pack(anchor="w", pady=(2, 0))

        self.btn_modo_selecao = tk.CTkButton(
            info_capitulo,
            text="☑ Selecionar versículos",
            width=190,
            height=36,
            corner_radius=10,
            fg_color=self.config["widgets"],
            hover_color="orange",
            text_color=self.config["texto botoes"],
            font=("Arial", 13, "bold"),
            command=self.ativar_selecao_versiculos
        )
        self.btn_modo_selecao.pack(side="right", padx=(10, 0))

        self.barra_selecao = tk.CTkFrame(
            card,
            fg_color=self.config["tema"],
            corner_radius=10,
            border_width=1,
            border_color=self.config["widgets"]
        )
        self.barra_selecao.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 5))
        self.barra_selecao.grid_columnconfigure(0, weight=1)

        self.lbl_contador_selecao = tk.CTkLabel(
            self.barra_selecao,
            text="0 versículos selecionados",
            font=("Arial", 13, "bold"),
            text_color=self.config["texto"]
        )
        self.lbl_contador_selecao.pack(side="left", padx=12, pady=8)

        self.btn_copiar_selecionados = tk.CTkButton(
            self.barra_selecao,
            text="Copiar",
            width=85,
            height=32,
            fg_color=self.config["widgets"],
            hover_color="orange",
            text_color=self.config["texto botoes"],
            command=self.copiar_versiculos_selecionados,
            state="disabled"
        )
        self.btn_copiar_selecionados.pack(side="right", padx=5, pady=6)

        self.btn_favoritar_selecionados = tk.CTkButton(
            self.barra_selecao,
            text="Favoritar",
            width=95,
            height=32,
            fg_color=self.config["widgets"],
            hover_color="orange",
            text_color=self.config["texto botoes"],
            command=self.favoritar_versiculos_selecionados,
            state="disabled"
        )
        self.btn_favoritar_selecionados.pack(side="right", padx=5, pady=6)

        self.btn_limpar_selecao = tk.CTkButton(
            self.barra_selecao,
            text="Limpar",
            width=75,
            height=32,
            fg_color=self.config["tema"],
            hover_color="orange",
            text_color=self.config["texto"],
            border_width=1,
            border_color=self.config["texto"],
            command=self.limpar_selecao_versiculos,
            state="disabled"
        )
        self.btn_limpar_selecao.pack(side="right", padx=5, pady=6)
        
        
        self.btn_gerar = tk.CTkButton(
            self.barra_selecao,
            text="Gerar imagem",
            width=75,
            height=32,
            fg_color=self.config["tema"],
            hover_color="orange",
            text_color=self.config["texto"],
            border_width=1,
            border_color=self.config["texto"],
            command=self.escolher_imagem,
            state="normal"
        )
        self.btn_gerar.pack(side="right", padx=6, pady=7)
        self.barra_selecao.grid_remove()

        self.textobox = tk.CTkTextbox(
            card,
            fg_color=self.config['tema'],
            text_color=self.config["texto"],
            width=100,
            height=100,
            font=(self.fonte_atual[0], self.fonte_atual[1]),
            wrap="word",
            border_width=0
        )
        self.textobox.grid(row=2, column=0, sticky="nsew", padx=18, pady=10)
        self.textobox.tag_config(
            "versiculo",
            spacing1=1,
            spacing2=2,
            spacing3=6
        )
        
        linha_atual = None

        def on_enter(event):
            nonlocal linha_atual
            indice = self.textobox.index(f"@{event.x},{event.y}")
            linha = indice.split(".")[0]

            if linha == linha_atual:
                return

            self.textobox.tag_remove("hover_versiculo", "1.0", "end")
            linha_atual = linha

            texto = self.textobox.get(f"{linha}.0", f"{linha}.end").strip()

            if not texto:
                linha_atual = None
                self.textobox.configure(cursor="arrow")
                return

            self.textobox.tag_add("hover_versiculo", f"{linha}.0", f"{linha}.end")
            self.textobox.tag_config("hover_versiculo", foreground=self.config["fonte da anotacao"])
            self.textobox.configure(cursor="hand2")

        def on_leave(event):
            nonlocal linha_atual
            self.textobox.tag_remove("hover_versiculo", "1.0", "end")
            linha_atual = None
            self.textobox.configure(cursor="arrow")

        self.textobox.bind("<Motion>", on_enter)
        self.textobox.bind("<Leave>", on_leave)
        self.textobox.bind("<Button-1>")
        self.textobox.grid(row=2, column=0, sticky="nsew", padx=15, pady=10)
        self.textobox.tag_config("versiculo", justify="left", spacing1=4, spacing3=12)
        self.textobox.tag_config(
            "selecao_multipla",
            background="#FFF3BF",
            foreground="#3D3520"
        )

        self.textobox.bind("<Button-1>", self.clicar_texto)

        navigation_frame = tk.CTkFrame(
            card,
            fg_color=self.config['tema'],
            corner_radius=12,
            border_width=1,
            border_color=self.config['texto']
        )
        navigation_frame.grid(row=3, column=0, sticky="ew", padx=15, pady=(0, 15))
        navigation_frame.grid_columnconfigure(1, weight=1)

        btn_anterior = tk.CTkButton(
            navigation_frame,
            text="‹  Capítulo anterior",
            font=("Arial", 16),
            fg_color=self.config['tema'],
            hover_color='orange',
            text_color=self.config['texto'],
            command=self.voltar_capitulo
        )
        btn_anterior.grid(row=0, column=0, padx=12, pady=10)

        titulo_nav = tk.CTkLabel(
            navigation_frame,
            width=160,
            height=35,
            text='Jesus Cristo é o Senhor!',
            corner_radius=18,
            font=('Arial', 16),
            fg_color=self.config['tema'],
            text_color=self.config["fonte da anotacao"]
        )
        titulo_nav.grid(row=0, column=1, padx=15, pady=6)

        btn_proximo = tk.CTkButton(
            navigation_frame,
            text="Próximo capítulo  ›",
            font=("Arial", 16),
            fg_color=self.config['tema'],
            hover_color='orange',
            text_color=self.config['texto'],
            command=self.proximo_capitulo
        )
        btn_proximo.grid(row=0, column=2, padx=12, pady=10)

    def abrir_livro(self, nome_livro):
        if self.nome_livro_atual and self.nome_livro_atual != nome_livro:
            self.cancelar_selecao_versiculos()

        self.nome_livro_atual = nome_livro
        li = nome_livro.lower()
        normalizado = unicodedata.normalize("NFD", li)
        self.nome_arquivo_atual = "".join(letra for letra in normalizado if unicodedata.category(letra) != "Mn")

        try:
            with open(self.nome_arquivo_atual + ".json", "r", encoding="utf-8") as arquivo:
                self.dados_livro_atual = json.load(arquivo)
        except Exception as e:
            print(f"Erro ao abrir arquivo do livro: {e}")
            return

        self.txt_livro.configure(text=nome_livro)
        self.subtitulo_livro.configure(
            text=("Novo Testamento" if nome_livro in novo_testamento else "Antigo Testamento") + f"   ·   {len(self.dados_livro_atual)} capítulos"
        )
        self.combo_capitulo.configure(values=[f"Capítulo {i + 1}" for i in range(len(self.dados_livro_atual))])

        self.abrir_progresso()
        self.atualizar_capitulo()

        self.frame_selecao.pack_forget()
        self.frame_leitor.pack(fill="both", expand=True)

    def atualizar_capitulo(self):
        if self.indice_capitulo[0] >= len(self.dados_livro_atual):
            self.indice_capitulo[0] = len(self.dados_livro_atual) - 1
        if self.indice_capitulo[0] < 0:
            self.indice_capitulo[0] = 0

        capitulo = list(self.dados_livro_atual[self.indice_capitulo[0]].values())[0]

        self.textobox.configure(state="normal")
        self.textobox.delete("1.0", "end")
        

        for numero, versiculo in capitulo.items():
            self.textobox.insert("end", f"{numero}. {versiculo}\n\n", "versiculo")

        self.textobox.configure(state="disabled")
        self.abrir_versiculo_marcado()
        self.aplicar_selecao_versiculos_visual()
        self.textobox.yview_moveto(0)

        numero_capitulo = self.indice_capitulo[0] + 1
        self.titulo_capitulo.configure(text=f"{self.nome_livro_atual} {numero_capitulo}")
        self.combo_capitulo.set(f"Capítulo {numero_capitulo}")

    def proximo_capitulo(self):
        if self.indice_capitulo[0] < len(self.dados_livro_atual) - 1:
            self.indice_capitulo[0] += 1
            self.atualizar_capitulo()
            self.salvar_progresso()

    def voltar_capitulo(self):
        if self.indice_capitulo[0] > 0:
            self.indice_capitulo[0] -= 1
            self.atualizar_capitulo()
            self.salvar_progresso()

    def selecionar_capitulo_combo(self, valor):
        try:
            numero = int(valor.replace("Capítulo ", ""))
            self.indice_capitulo[0] = numero - 1
            self.atualizar_capitulo()
        except ValueError:
            pass

    def ativar_selecao_versiculos(self):
        self.modo_selecao_versiculos = True
        self.barra_selecao.grid()
        self.btn_modo_selecao.configure(
            text="Cancelar seleção",
            command=self.cancelar_selecao_versiculos
        )
        self.atualizar_contador_selecao()

    def cancelar_selecao_versiculos(self):
        self.modo_selecao_versiculos = False
        self.versiculos_selecionados.clear()
        if hasattr(self, "textobox"):
            self.textobox.tag_remove("selecao_multipla", "1.0", "end")
        if hasattr(self, "barra_selecao"):
            self.barra_selecao.grid_remove()
        if hasattr(self, "btn_modo_selecao"):
            self.btn_modo_selecao.configure(
                text="☑ Selecionar vários versículos",
                command=self.ativar_selecao_versiculos
            )
        self.atualizar_contador_selecao()

    def limpar_selecao_versiculos(self):
        self.versiculos_selecionados.clear()
        self.aplicar_selecao_versiculos_visual()
        self.atualizar_contador_selecao()

    def atualizar_contador_selecao(self):
        if not hasattr(self, "lbl_contador_selecao"):
            return

        quantidade = len(self.versiculos_selecionados)
        palavra = "versículo" if quantidade == 1 else "versículos"
        self.lbl_contador_selecao.configure(
            text=f"{quantidade} {palavra} selecionado" + ("" if quantidade == 1 else "s")
        )

        estado = "normal" if quantidade else "disabled"
        self.btn_copiar_selecionados.configure(state=estado)
        self.btn_favoritar_selecionados.configure(state=estado)
        self.btn_limpar_selecao.configure(state=estado)
        self.btn_gerar.configure(state=estado)

    def aplicar_selecao_versiculos_visual(self):
        if not hasattr(self, "textobox"):
            return

        self.textobox.tag_remove("selecao_multipla", "1.0", "end")
        capitulo_atual = self.indice_capitulo[0] + 1
        conteudo = self.textobox.get("1.0", "end-1c")

        for numero_linha, linha in enumerate(conteudo.splitlines(), start=1):
            linha = linha.strip()
            if not linha or "." not in linha:
                continue

            numero_texto = linha.split(".", 1)[0].strip()
            if not numero_texto.isdigit():
                continue

            chave = (self.nome_livro_atual, capitulo_atual, int(numero_texto))
            if chave in self.versiculos_selecionados:
                self.textobox.tag_add(
                    "selecao_multipla",
                    f"{numero_linha}.0",
                    f"{numero_linha}.end"
                )

        self.textobox.tag_raise("selecao_multipla")

    def copiar_versiculos_selecionados(self):
        if not self.versiculos_selecionados:
            self.mostrar_mensagem("Selecione pelo menos um versículo.", "aviso")
            return

        selecionados = sorted(
            self.versiculos_selecionados.values(),
            key=lambda item: (item["Capitulo"], item["Numero"])
        )
        texto_copiado = "\n".join(
            f'{item["Livro"]} {item["Capitulo"]}:{item["Numero"]} — {item["Texto"]}'
            for item in selecionados
        )

        try:
            self.clipboard_clear()
            self.clipboard_append(texto_copiado)
            self.update()
            self.mostrar_mensagem(
                f"{len(selecionados)} versículo(s) copiado(s)!",
                "sucesso"
            )
        except Exception as erro:
            print(f"Erro ao copiar versículos: {erro}")
            self.mostrar_mensagem("Não foi possível copiar os versículos.", "erro")
    
    def obter_dados_versiculos_selecionados(self):
        selecionados = sorted(
            self.versiculos_selecionados.values(),
            key=lambda item: (
                item["Livro"],
                item["Capitulo"],
                item["Numero"]
            )
        )

        return [
            {
                "livro": item["Livro"],
                "capitulo": int(item["Capitulo"]),
                "numero": int(item["Numero"]),
                "texto": item["Texto"]
            }
            for item in selecionados
        ]

    def favoritar_versiculos_selecionados(self):
        if not self.versiculos_selecionados:
            self.mostrar_mensagem("Selecione pelo menos um versículo.", "aviso")
            return

        arquivo_favoritos = f"favorito_{self.nome_arquivo_atual}.json"
        favoritos = []

        if os.path.exists(arquivo_favoritos):
            try:
                with open(arquivo_favoritos, "r", encoding="utf-8") as arquivo:
                    dados = json.load(arquivo)
                if isinstance(dados, list):
                    favoritos = dados
                elif isinstance(dados, dict):
                    favoritos = [dados]
            except (json.JSONDecodeError, OSError):
                favoritos = []

        adicionados = 0
        for item in self.versiculos_selecionados.values():
            versiculo_formatado = f'{item["Numero"]}. {item["Texto"]}'
            ja_existe = any(
                favorito.get("Livro") == item["Livro"]
                and str(favorito.get("Capitulo", "")) == str(item["Capitulo"])
                and favorito.get("Versiculo") == versiculo_formatado
                for favorito in favoritos
            )

            if ja_existe:
                continue

            favoritos.append({
                "Livro": item["Livro"],
                "Capitulo": item["Capitulo"],
                "Versiculo": versiculo_formatado,
                "data": datetime.now().strftime("%d/%m/%Y %H:%M")
            })
            adicionados += 1

        try:
            with open(arquivo_favoritos, "w", encoding="utf-8") as arquivo:
                json.dump(favoritos, arquivo, ensure_ascii=False, indent=4)

            if adicionados:
                self.mostrar_mensagem(
                    f"{adicionados} versículo(s) adicionado(s) aos favoritos!",
                    "sucesso"
                )
            else:
                self.mostrar_mensagem(
                    "Os versículos selecionados já estão nos favoritos.",
                    "aviso"
                )
        except OSError as erro:
            print(f"Erro ao salvar favoritos: {erro}")
            self.mostrar_mensagem("Não foi possível salvar os favoritos.", "erro")

    def clicar_texto(self, event):
        index = self.textobox.index(f"@{event.x},{event.y}")
        start_pos = f"{index} linestart"
        end_pos = f"{index} lineend"

        clicked_verse_line = self.textobox.get(start_pos, end_pos)
        self.current_clicked_verse = clicked_verse_line.strip()

        if not self.current_clicked_verse:
            return "break" if self.modo_selecao_versiculos else None

        if self.modo_selecao_versiculos:
            partes = self.current_clicked_verse.split(".", 1)
            if len(partes) != 2 or not partes[0].strip().isdigit():
                return "break"

            numero_versiculo = int(partes[0].strip())
            texto_versiculo = partes[1].strip()
            numero_capitulo = self.indice_capitulo[0] + 1
            chave = (self.nome_livro_atual, numero_capitulo, numero_versiculo)

            if chave in self.versiculos_selecionados:
                del self.versiculos_selecionados[chave]
            else:
                self.versiculos_selecionados[chave] = {
                    "Livro": self.nome_livro_atual,
                    "Capitulo": numero_capitulo,
                    "Numero": numero_versiculo,
                    "Texto": texto_versiculo
                }

            self.aplicar_selecao_versiculos_visual()
            self.atualizar_contador_selecao()
            return "break"

        # Cancela o temporizador anterior se o usuário clicar em outro versículo antes dos 3s
        if hasattr(self, "_timer_menu_versiculo") and self._timer_menu_versiculo:
            try:
                self.after_cancel(self._timer_menu_versiculo)
            except Exception:
                pass

        # 1. Aplica a cor verde temporária ao versículo clicado
        self.textobox.tag_config("versiculo_selecionado", foreground="green")
        self.textobox.tag_remove("versiculo_selecionado", "1.0", "end")
        self.textobox.tag_add("versiculo_selecionado", start_pos, end_pos)

        def fechar_menu_e_restaurar_cor(frame_versiculo):
            # 2. Remove a cor verde (o versículo volta à cor original) e destrói o menu
            self.textobox.tag_remove("versiculo_selecionado", "1.0", "end")
            frame_versiculo.destroy()

        frame_versiculo = tk.CTkFrame(
            self,
            fg_color=self.config['tema'],
            corner_radius=18,
            border_width=1,
            border_color=self.config['texto']
        )
        frame_versiculo.place(relx=0.5, rely=0.5, anchor="center")

        def funcoes(choice):
            fechar_menu_e_restaurar_cor(frame_versiculo)
            
            if choice == "Escrever":
                self.anotar()
            elif choice == 'Mudar a fonte de leitura':
                self.escolher_fonte()
            elif choice == "Capítulos":
                self.abrir_capitulos()
            elif choice == "Gerar imagem":
                self.escolher_imagem()
            elif choice == "Marcar versiculo":

                start_index = self.textobox.search(
                    self.current_clicked_verse,
                    "1.0",
                    "end",
                    exact=True
                )

                if start_index:
                    end_index = f"{start_index}+{len(self.current_clicked_verse)}c"

                    self.mudar_cor(
                        start_index,
                        end_index
                    )

            elif choice == "Favoritar versiculo":
                if self.favoritar():
                    self.mostrar_mensagem("Versículo favoritado com sucesso!",'sucesso')
                else:
                    self.mostrar_mensagem("Este versículo já está nos favoritos!",'aviso')
                
        botoes = [
            "Escrever",
            'Mudar a fonte de leitura',
            "Gerar imagem",
            "Marcar versiculo",
            "Favoritar versiculo",
            "Capítulos",
            "Sair"
        ]

        for texto_botao in botoes:
            tk.CTkButton(
                frame_versiculo,
                text=texto_botao,
                font=("Arial", 14, "bold"),
                fg_color=self.config["widgets"],
                text_color=self.config["tema"],
                hover_color="orange",
                width=200,
                height=36,
                command=lambda t=texto_botao: funcoes(t)
            ).pack(padx=18, pady=5)
    
    def favoritar(self):
        livro = self.nome_livro_atual
        capitulo = self.indice_capitulo[0] + 1
        versiculo = self.current_clicked_verse

        arquivo_favoritos = f"favorito_{self.nome_arquivo_atual}.json"
        favoritos_list = []

        if os.path.exists(arquivo_favoritos):
            try:
                with open(arquivo_favoritos, "r", encoding="utf-8") as b:
                    loaded_data = json.load(b)

                if isinstance(loaded_data, list):
                    favoritos_list = loaded_data
                elif isinstance(loaded_data, dict):
                    favoritos_list = [loaded_data]
            except (json.JSONDecodeError, Exception):
                favoritos_list = []

        # Verifica se já existe um favorito igual
        ja_favoritado = any(
            fav.get("Livro") == livro and 
            fav.get("Capitulo") == capitulo and 
            fav.get("Versiculo") == versiculo
            for fav in favoritos_list
        )

        if ja_favoritado:
            return False  # Retorna False para indicar que já existia

        versiculo_favorito = {
            "Livro": livro,
            "Capitulo": capitulo,
            "Versiculo": versiculo,
            "data": datetime.now().strftime("%d/%m/%Y %H:%M")
        }

        favoritos_list.append(versiculo_favorito)

        with open(arquivo_favoritos, "w", encoding="utf-8") as f:
            json.dump(favoritos_list, f, ensure_ascii=False, indent=4)

        return True  # Retorna True para indicar que foi adicionado com sucesso
    
    def mudar_fonte(self, fonte):
        self.fonte_atual = fonte

        with open("fonte_escolhida.json", "w", encoding="utf-8") as u:
            json.dump(fonte, u, ensure_ascii=False, indent=4)

        self.textobox.configure(
            font=(fonte[0], fonte[1])
        )
        
        self.mostrar_mensagem("Fonte alterada com sucesso!",'sucesso')
        
    def escolher_fonte(self):
            
            fonte = {
                           
                           'Arial (fonte padrão)':['Arial',23],
                            "Georgia": ['Georgia', 23],
                            "Palatino": ['Palatino Linotype', 23],
                            'Constantia': ['Constantia', 23],
                            'Cambria': ['Cambria',20],
                            'Segoe UI': ['Segoe UI', 20],
                            'Trebuchet MS': ['Trebuchet MS', 20],
                            'Segoe Print': ['Segoe Print', 20]
                            
                    }
                
            with open(f"fonte.json", "w", encoding="utf-8") as u:
                            json.dump(fonte, u, ensure_ascii=False, indent=4)
                            
            fonte2= tk.CTkFrame(self, fg_color=self.config['tema'],
                corner_radius=18,
                border_width=1,
                border_color=self.config['texto'])
                
            fonte2.place(relx=0.5, rely=0.5, anchor="center")
            
            remove_frame_fonte = tk.CTkButton(
                fonte2,
                text="sair",
                text_color="black",
                fg_color=self.config['widgets'],
                hover_color='orange',
                command=fonte2.destroy,
                width=5,
                height=5,
                corner_radius=5,)
            
            remove_frame_fonte.place(relx=1.0, x=-5, y=5, anchor="ne")

            for nome, dados in fonte.items():
                botao = tk.CTkButton(
                    fonte2,
                    text=nome,
                    font=(dados[0], dados[1]),
                    fg_color=self.config['tema'],
                    hover_color='orange',
                    text_color=self.config['texto'],
                    corner_radius=12,
                    height=45,
                    command=lambda f=dados: self.mudar_fonte(f)
                )

                botao.pack(
                    padx=30,
                    pady=5,
                    fill="x"
                )
                
    def carregar_fonte(self):
        if os.path.exists("fonte_escolhida.json"):
            with open("fonte_escolhida.json", "r", encoding="utf-8") as u:
                return json.load(u)

        return ["Palatino", 18]
    
    def escolher_imagem(self):
        imagens = [
            "cruz.png", "montanha.png", "predio.png", "jesus.jpeg",
            "biblia_aberta.png", "cruz2.jpg", "coroa.png", "ovelha.png",
            "pastor2.png", "transfig.jpg", "jesus_orando.png",
            "jesus_deserto.jpg", "cruz3.png", "cavaleiro.jpg", "ajoelhado.png"

        ]

        livro_atual = self.nome_livro_atual
        capitulo_atual = self.indice_capitulo[0] + 1

        if self.modo_selecao_versiculos and self.versiculos_selecionados:
            tipo_selecao = "multipla"
            dados_versiculos = self.obter_dados_versiculos_selecionados()
            if not dados_versiculos:
                self.mostrar_mensagem(
                    "Selecione pelo menos um versículo.",
                    "aviso"
                )
                return
            numero_versiculo = None
        else:
            tipo_selecao = "unica"
            versiculo = self.current_clicked_verse.strip()

            if not versiculo or "." not in versiculo:
                self.mostrar_mensagem(
                    "Clique em um versículo antes de gerar a imagem.",
                    "aviso"
                )
                return

            numero, separador, texto = versiculo.partition(".")
            if not separador or not numero.strip().isdigit():
                self.mostrar_mensagem(
                    "Não foi possível identificar o versículo selecionado.",
                    "aviso"
                )
                return

            numero_versiculo = int(numero.strip())
            dados_versiculos = texto.strip()

        frame_img = tk.CTkFrame(
            self,
            fg_color=self.config["tema"]
        )
        frame_img.place(relx=0.5, rely=0.5, anchor="center")

        titulo = tk.CTkLabel(
            frame_img,
            text="Escolha a imagem:",
            text_color=self.config["titulo"],
            font=("Arial", 18, "bold")
        )
        titulo.grid(row=0, column=0, columnspan=3, pady=(15, 20))

        remove_frame_escolha = tk.CTkButton(
            frame_img,
            text="sair",
            text_color="black",
            fg_color=self.config["widgets"],
            hover_color="orange",
            command=frame_img.destroy,
            width=5,
            height=5,
            corner_radius=5
        )
        remove_frame_escolha.place(
            relx=1.0, x=-5, y=5, anchor="ne"
        )

        for indice, caminho_imagem in enumerate(imagens):
            if not os.path.exists(caminho_imagem):
                continue

            linha = (indice // 3) + 1
            coluna = indice % 3

            imagem_original = Image.open(caminho_imagem).convert("RGBA")

            foto = tk.CTkImage(
                light_image=imagem_original,
                dark_image=imagem_original,
                size=(160, 100)
            )

            escolha = tk.CTkLabel(
                frame_img,
                text="",
                image=foto
            )
            escolha.image = foto
            escolha.grid(
                row=linha,
                column=coluna,
                padx=8,
                pady=8
            )

            escolha.bind(
                "<Button-1>",
                lambda event,
                img=caminho_imagem,
                dados=dados_versiculos,
                livro=livro_atual,
                capitulo=capitulo_atual,
                numero=numero_versiculo,
                tipo=tipo_selecao: (
                    frame_img.destroy(),
                    self.controller(
                        "janela3",
                        nome_livro=livro,
                        capitulo=capitulo,
                        numero_versiculo=numero,
                        texto_versiculo=dados,
                        imagem_fundo=img
                    )
                )
            )

    def mudar_cor(self, inicio, fim):
        cores_marcacao = {
            "Azul": "#8FBBD9",
            "Verde": "#A8C58D",
            "Roxo": "#B5A3D6",
            "Amarelo": "#FFE066",
            "Laranja": "#FFD8A8",
            "Rosa": "#FFDEEB"
        }
        
        cor2 = tk.CTkFrame(
            self, 
            fg_color=self.config['tema'],
            corner_radius=18,
            border_width=1,
            border_color=self.config['texto']
        )
        cor2.place(relx=0.5, rely=0.5, anchor="center")

        def selecionar_cor(cor_escolhida):
            cor2.destroy()
            self.salvar_marcacao(cor_escolhida, inicio, fim)
            self.mostrar_mensagem("Versículo marcado com sucesso!",'sucesso')
            
        for nome, cor in cores_marcacao.items():
            botao5 = tk.CTkButton(
                cor2,
                text=nome,
                fg_color=cor,
                text_color='black',
                hover_color=self.config['fonte da anotacao'],
                corner_radius=12,
                height=45,
                command=lambda c=cor: selecionar_cor(c)
            )
            botao5.pack(padx=30, pady=5, fill="x")
            
        remove_frame_fonte = tk.CTkButton(
            cor2,
            text="sair",
            text_color="black",
            fg_color=self.config['widgets'],
            hover_color='orange',
            command=cor2.destroy,
            width=5,
            height=5,
            corner_radius=5
        )
        remove_frame_fonte.place(relx=1.0, x=-5, y=5, anchor="ne")

    def salvar_marcacao(self, cor, inicio, fim):
        # Nome único da tag baseado na cor (evita que todas as marcações mudem para a mesma cor)
        tag_nome = f"marcado_{cor.replace('#', '')}"
        
        self.textobox.tag_config(tag_nome, foreground=cor)
        self.textobox.tag_add(tag_nome, inicio, fim)

        marc = f"marcação_{self.nome_arquivo_atual}.json"

        nova_marcacao = {
            "Livro": self.nome_livro_atual,
            "Capitulo": self.indice_capitulo[0] + 1,
            "Versiculo": self.current_clicked_verse,
            "Cor": cor
        }

        marcacoes = []

        if os.path.exists(marc):
            try:
                with open(marc, "r", encoding="utf-8") as arquivo:
                    marcacoes = json.load(arquivo)

                if not isinstance(marcacoes, list):
                    marcacoes = [marcacoes] if marcacoes else []

            except (json.JSONDecodeError, OSError):
                marcacoes = []

        # Atualiza a cor se o versículo já foi marcado anteriormente, senão adiciona
        atualizado = False
        for item in marcacoes:
            if (
                item.get("Livro") == nova_marcacao["Livro"] and
                item.get("Capitulo") == nova_marcacao["Capitulo"] and
                item.get("Versiculo") == nova_marcacao["Versiculo"]
            ):
                item["Cor"] = cor
                atualizado = True
                break

        if not atualizado:
            marcacoes.append(nova_marcacao)

        try:
            with open(marc, "w", encoding="utf-8") as arquivo:
                json.dump(marcacoes, arquivo, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Erro ao salvar marcação: {e}")

    def abrir_versiculo_marcado(self):
        # Remove todas as tags de marcação anteriores na caixa de texto
        for tag in self.textobox.tag_names():
            if tag.startswith("marcado_"):
                self.textobox.tag_remove(tag, "1.0", "end")

        arquivo_marcacao = f"marcação_{self.nome_arquivo_atual}.json"

        if not os.path.exists(arquivo_marcacao):
            return

        try:
            with open(arquivo_marcacao, "r", encoding="utf-8") as arquivo2:
                salvo3 = json.load(arquivo2)

            if not isinstance(salvo3, list):
                salvo3 = [salvo3] if salvo3 is not None else []

            current_chapter = self.indice_capitulo[0] + 1

            for marcacao in salvo3:
                if (
                    marcacao.get("Livro") == self.nome_livro_atual
                    and marcacao.get("Capitulo") == current_chapter
                ):
                    verse_text_to_find = str(marcacao.get("Versiculo", "")).strip()

                    if not verse_text_to_find:
                        continue

                    cor = marcacao.get("Cor", self.config.get("cor do texto", "#000000"))
                    tag_nome = f"marcado_{cor.replace('#', '')}"

                    self.textobox.tag_config(tag_nome, foreground=cor)

                    start_index = "1.0"
                    while True:
                        start_index = self.textobox.search(
                            verse_text_to_find,
                            start_index,
                            "end",
                            exact=True
                        )

                        if not start_index:
                            break

                        end_index = f"{start_index}+{len(verse_text_to_find)}c"
                        self.textobox.tag_add(tag_nome, start_index, end_index)
                        start_index = self.textobox.index(f"{end_index}+1c")

        except Exception as e:
            print(f"Erro ao carregar marcações: {e}")
            
    
    
    def favoritos(self):
        vers_fav = tk.CTkFrame(self)
        vers_fav.place(x=0, y=0, relwidth=1, relheight=1)
        vers_fav.lift()
        vers_fav.configure(fg_color=self.config["tema"])

        vers_fav.grid_rowconfigure(0, weight=1)
        vers_fav.grid_columnconfigure(0, weight=0)
        vers_fav.grid_columnconfigure(1, weight=1)

        # --- SIDEBAR DE FAVORITOS ---
        sidebar = tk.CTkFrame(
            vers_fav, 
            width=270, 
            corner_radius=0, 
            fg_color=self.config['tema']
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        logo_frame = tk.CTkFrame(sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=18, pady=(22, 16))

        logo_icon = tk.CTkLabel(
            logo_frame, 
            text="★", 
            font=("Segoe UI", 26), 
            text_color=self.config['texto']
        )
        logo_icon.pack(side="left", padx=(0, 10))

        logo_text_frame = tk.CTkFrame(logo_frame, fg_color="transparent")
        logo_text_frame.pack(side="left")

        tk.CTkLabel(
            logo_text_frame, 
            text="Bibliou", 
            font=("Segoe UI", 20, "bold"), 
            text_color=self.config.get('cor do texto', self.config['texto'])
        ).pack(anchor="w")

        tk.CTkLabel(
            logo_text_frame, 
            text="Versículos favoritos", 
            font=("Segoe UI", 11), 
            text_color=self.config['texto']
        ).pack(anchor="w")

        divisor = tk.CTkFrame(sidebar, height=1, fg_color=self.config['tema'])
        divisor.pack(fill="x", padx=18, pady=(0, 14))

        itens_menu = [
            ("🏠", "Início"),
            ("🔎", "Pesquisar"),
            ("🗒", "Minhas Anotações"),
            ("🎲", "Versículo Aleatório")
        ]

        def menu_lateral(acao):
            if acao == "Início":
                vers_fav.destroy()
                self.controller("inicio")
            elif acao == "Minhas Anotações":
                vers_fav.destroy()
                self.controller("janela2")
            elif acao == "Pesquisar":
                vers_fav.destroy()
                self.mostrar_selecao()
            elif acao == "Versículo Aleatório":
                vers_fav.destroy()
                self.controller("janela3")

        nav_container = tk.CTkFrame(sidebar, fg_color="transparent")
        nav_container.pack(fill="x", padx=12)

        for icone, texto_menu in itens_menu:
            is_active = (texto_menu == "Favoritos")
            botao_menu = tk.CTkButton(
                nav_container,
                text=f"  {icone}   {texto_menu}",
                anchor="w",
                font=("Segoe UI", 14),
                fg_color=self.config["tema"],
                hover_color='#211b15',
                text_color=self.config["titulo"],
                corner_radius=10,
                height=42,
                command=lambda x=texto_menu: menu_lateral(x)
            )
            botao_menu.pack(fill="x", pady=3)

        frase_card = tk.CTkFrame(
            sidebar, 
            fg_color=self.config['tema'], 
            corner_radius=12,
            border_width=1,
            border_color=self.config.get('widgets', 'orange')
        )
        frase_card.pack(side="bottom", fill="x", padx=16, pady=20)

        tk.CTkLabel(
            frase_card,
            text="“Toda palavra de Deus é pura;\nele é escudo para os que nele confiam”",
            font=("Segoe UI", 15, "italic"),
            text_color=self.config['texto'],
            justify="left",
            wraplength=210
        ).pack(anchor="w", padx=12, pady=(12, 4))

        tk.CTkLabel(
            frase_card,
            text="Provérbios 30:5",
            font=("Segoe UI", 11, "bold"),
            text_color=self.config['titulo']
        ).pack(anchor="w", padx=12, pady=(0, 12))

        # --- ÁREA PRINCIPAL DO CONTEÚDO DA JANELA DE FAVORITOS ---
        area_conteudo = tk.CTkFrame(vers_fav, fg_color=self.config['tema'], corner_radius=0)
        area_conteudo.grid(row=0, column=1, sticky="nsew")
        area_conteudo.grid_columnconfigure(0, weight=1)
        area_conteudo.grid_rowconfigure(3, weight=1)

        # 1. CABEÇALHO DA TELA DE FAVORITOS (ESTILO JANELA 2)
        cabecalho = tk.CTkFrame(area_conteudo, fg_color="transparent")
        cabecalho.grid(row=0, column=0, sticky="ew", padx=25, pady=(20, 10))
        cabecalho.grid_columnconfigure(0, weight=1)

        titulo_frame = tk.CTkFrame(cabecalho, fg_color="transparent")
        titulo_frame.grid(row=0, column=0, sticky="w")

        tk.CTkLabel(
            titulo_frame, 
            text="★", 
            font=("Arial", 36), 
            text_color=self.config["titulo"]
        ).pack(side="left", padx=(0, 10))

        titulo_textos = tk.CTkFrame(titulo_frame, fg_color="transparent")
        titulo_textos.pack(side="left")

        tk.CTkLabel(
            titulo_textos, 
            text="Versículos Favoritos", 
            font=("Arial", 26, "bold"), 
            text_color=self.config["texto"]
        ).pack(anchor="w")

        tk.CTkLabel(
            titulo_textos, 
            text="Todos os seus versículos favoritos em um só lugar.", 
            font=("Arial", 13), 
            text_color=self.config["fonte"]
        ).pack(anchor="w")

        # CONTADOR BADGE
        contador_frame = tk.CTkFrame(cabecalho, fg_color=self.config["widgets"], corner_radius=10)
        contador_frame.grid(row=0, column=1, sticky="e", padx=(10, 0))

        tk.CTkLabel(
            contador_frame, 
            text="★", 
            font=("Arial", 18), 
            text_color=self.config["texto botoes"]
        ).pack(side="left", padx=(12, 3), pady=8)

        contador_texto = tk.CTkFrame(contador_frame, fg_color="transparent")
        contador_texto.pack(side="left", padx=(0, 12), pady=6)

        lbl_qtd_favoritos = tk.CTkLabel(
            contador_texto, 
            text="0", 
            font=("Arial", 14, "bold"), 
            text_color=self.config["texto botoes"]
        )
        lbl_qtd_favoritos.pack(anchor="w")

        tk.CTkLabel(
            contador_texto, 
            text="favoritos", 
            font=("Arial", 10), 
            text_color=self.config["texto botoes"]
        ).pack(anchor="w")

        # 2. BARRA DE PESQUISA DE FAVORITOS (ESTILO JANELA 2)
        pesquisa_frame = tk.CTkFrame(
            area_conteudo, 
            fg_color=self.config["tema"], 
            border_color=self.config["fonte"], 
            corner_radius=8, 
            height=45
        )
        pesquisa_frame.grid(row=1, column=0, sticky="ew", padx=25, pady=(5, 10))
        pesquisa_frame.grid_propagate(False)

        tk.CTkLabel(
            pesquisa_frame, 
            text="⌕", 
            font=("Arial", 20), 
            text_color=self.config["fonte"]
        ).pack(side="left", padx=(12, 5))

        pesquisa_entry = tk.CTkEntry(
            pesquisa_frame,
            placeholder_text="Pesquisar versículos favoritos...",
            placeholder_text_color=self.config["fonte"],
            fg_color="transparent",
            text_color=self.config["fonte"],
            border_width=0,
            font=("Arial", 14)
        )
        pesquisa_entry.pack(fill="both", padx=5)

        # 3. FILTROS (ESTILO JANELA 2)
        filtros = tk.CTkFrame(area_conteudo, fg_color="transparent")
        filtros.grid(row=2, column=0, sticky="ew", padx=25, pady=(0, 10))

        btn_filtro_todos = tk.CTkButton(
            filtros,
            text="Todos",
            width=90,
            height=32,
            corner_radius=15,
            fg_color=self.config["widgets"],
            hover_color='orange',
            text_color=self.config["texto botoes"],
            border_width=0,
            font=("Arial", 12)
        )
        btn_filtro_todos.pack(side="left", padx=(0, 6))

        combo_livros = tk.CTkOptionMenu(
            filtros,
            values=["Todos os livros"],
            width=150,
            height=32,
            fg_color=self.config["tema"],
            button_color=self.config["widgets"],
            button_hover_color='orange',
            text_color=self.config["texto"],
            corner_radius=15,
            command=lambda val: filtrar_favoritos()
        )
        combo_livros.pack(side="left", padx=4)

        # 4. CONTAINER ROLÁVEL COM A LISTA DE CARTÕES
        fav_scroll_frame = tk.CTkScrollableFrame(
            area_conteudo,
            fg_color="transparent",
            scrollbar_button_color=self.config["widgets"],
            scrollbar_button_hover_color=self.config.get("cor menu", "orange")
        )
        fav_scroll_frame.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 15))
        fav_scroll_frame.grid_columnconfigure(0, weight=1)

        # Ação para abrir capítulo ao clicar no cartão
        def ir_para_capitulo(livro_nome, num_capitulo, texto_versiculo):
            vers_fav.destroy()
            if hasattr(self, "abrir_livro"):
                self.abrir_livro(livro_nome)
                self.indice_capitulo[0] = num_capitulo - 1
                self.atualizar_capitulo()
                if texto_versiculo and hasattr(self, "textobox"):
                    start_idx = self.textobox.search(texto_versiculo, "1.0", "end", exact=True)
                    if start_idx:
                        self.textobox.see(start_idx)
            else:
                self.controller("janela1")

        # Exclusão do item dos arquivos JSON
        def excluir_favorito(salvos_filename, fav_verse):
            if not os.path.exists(salvos_filename):
                return

            try:
                with open(salvos_filename, "r", encoding="utf-8") as fav_file:
                    all_favs = json.load(fav_file)

                if not isinstance(all_favs, list):
                    all_favs = [all_favs]

                # Cria uma cópia limpa removendo a chave temporária '_filename' para comparar corretamente
                fav_limpo = {k: v for k, v in fav_verse.items() if k != "_filename"}

                # Filtra a lista removendo o item correspondente com base nos dados do versículo
                novos_favs = [
                    f for f in all_favs 
                    if not (
                        f.get("Livro") == fav_limpo.get("Livro"),
                        str(f.get("Capitulo")) == str(fav_limpo.get("Capitulo")),
                        f.get("Versiculo") == fav_limpo.get("Versiculo")
                    )
                ]

                # Se o tamanho da lista for igual, significa que nada foi encontrado/removido
                if len(novos_favs) == len(all_favs):
                    return

                if novos_favs:
                    with open(salvos_filename, "w", encoding="utf-8") as fav_file:
                        json.dump(novos_favs, fav_file, ensure_ascii=False, indent=4)
                else:
                    os.remove(salvos_filename)

                if hasattr(self, "mostrar_mensagem"):
                    self.mostrar_mensagem("Favorito removido!", "sucesso")

                carregar_e_renderizar_favoritos()

            except Exception as e:
                print(f"Erro ao excluir favorito: {e}")
                
        todos_os_favoritos = []
        
        # Carregamento inicial de arquivos JSON
        def carregar_e_renderizar_favoritos():
            nonlocal todos_os_favoritos
            todos_os_favoritos.clear()

            for salvos_filename in os.listdir("."):
                if salvos_filename.startswith("favorito_") and salvos_filename.endswith(".json"):
                    try:
                        with open(salvos_filename, "r", encoding="utf-8") as fav_file:
                            all_favorites_from_file = json.load(fav_file)

                        if not isinstance(all_favorites_from_file, list):
                            all_favorites_from_file = [all_favorites_from_file]

                        for fav_verse in all_favorites_from_file:
                            fav_verse["_filename"] = salvos_filename
                            todos_os_favoritos.append(fav_verse)
                    except Exception as e:
                        print(f"Erro ao ler {salvos_filename}: {e}")

            livros_encontrados = sorted(list(set(f.get("Livro", "Desconhecido") for f in todos_os_favoritos)))
            combo_livros.configure(values=["Todos os livros"] + livros_encontrados)

            filtrar_favoritos()

        # Filtragem dinâmica por busca e menu suspenso
        def filtrar_favoritos(*args):
            for child in fav_scroll_frame.winfo_children():
                child.destroy()

            texto_busca = pesquisa_entry.get().lower().strip()
            livro_selecionado = combo_livros.get()

            quantidade = 0
            linha = 0

            for fav_verse in todos_os_favoritos:
                livro = fav_verse.get("Livro", "Desconhecido")
                capitulo = fav_verse.get("Capitulo", 1)
                versiculo = fav_verse.get("Versiculo", "Versículo não encontrado.")
                salvos_filename = fav_verse.get("_filename", "")

                data_fav = fav_verse.get("data")
                if not data_fav and salvos_filename and os.path.exists(salvos_filename):
                    mtime = os.path.getmtime(salvos_filename)
                    data_fav = datetime.fromtimestamp(mtime).strftime("%d/%m/%Y %H:%M")
                elif not data_fav:
                    data_fav = ""

                try:
                    capitulo_num = int(capitulo)
                except (ValueError, TypeError):
                    capitulo_num = 1

                # Aplica Filtros de Livro e Busca
                if livro_selecionado != "Todos os livros" and livro != livro_selecionado:
                    continue

                if texto_busca:
                    busca_comb = f"{livro} {capitulo_num} {versiculo}".lower()
                    if texto_busca not in busca_comb:
                        continue

                quantidade += 1

                # Cartão no Estilo Janela 2
                card = tk.CTkFrame(
                    fav_scroll_frame,
                    fg_color=self.config['tema'],
                    corner_radius=12,
                    border_width=1,
                    border_color=self.config['widgets'],
                    cursor="hand2"
                )
                card.grid(row=linha, column=0, sticky="ew", padx=5, pady=6)
                card.grid_columnconfigure(0, weight=1)

                topo = tk.CTkFrame(card, fg_color="transparent")
                topo.grid(row=0, column=0, sticky="ew", padx=15, pady=(12, 4))

                tk.CTkLabel(
                    topo, 
                    text="📖", 
                    font=("Arial", 22), 
                    text_color=self.config["titulo"]
                ).pack(side="left", padx=(0, 8))

                lbl_info = tk.CTkLabel(
                    topo, 
                    text=f"{livro} · Capítulo {capitulo_num}", 
                    font=("Arial", 16, "bold"), 
                    text_color=self.config["titulo"]
                )
                lbl_info.pack(side="left")

                if data_fav:
                    tk.CTkLabel(
                        topo,
                        text=f"📅 {data_fav}",
                        font=("Arial", 11),
                        text_color=self.config["fonte"]
                    ).pack(side="right", padx=8)

                # Texto do Versículo
                tk.CTkLabel(
                    card,
                    text=f"“{versiculo}”",
                    font=("Arial", 14, "italic"),
                    text_color=self.config.get("fonte da anotacao", self.config["texto"]),
                    justify="left",
                    anchor="w",
                    wraplength=700
                ).grid(row=1, column=0, sticky="ew", padx=45, pady=(4, 10))

                # Botões do Cartão
                botoes = tk.CTkFrame(card, fg_color="transparent")
                botoes.grid(row=2, column=0, sticky="w", padx=40, pady=(0, 10))

                btn_excluir = tk.CTkButton(
                    botoes,
                    text="🗑️",
                    width=35,
                    height=30,
                    fg_color="transparent",
                    hover_color='orange',
                    text_color=self.config["texto"],
                    font=("Arial", 18),
                    corner_radius=6,
                    command=lambda f_file=salvos_filename, f_item=fav_verse: excluir_favorito(f_file, f_item))
                
                btn_excluir.pack(side="left", padx=2)


                def make_click_handler(l_nome, c_num, v_txt):
                    return lambda event: ir_para_capitulo(l_nome, c_num, v_txt)

                handler = make_click_handler(livro, capitulo_num, versiculo)
                card.bind("<Button-1>", handler)
                topo.bind("<Button-1>", handler)
                lbl_info.bind("<Button-1>", handler)

                linha += 1

            lbl_qtd_favoritos.configure(text=str(quantidade))

            # Estado Vazio
            if quantidade == 0:
                tk.CTkLabel(
                    fav_scroll_frame,
                    text="★",
                    font=("Arial", 40),
                    text_color=self.config.get("cor do texto", self.config["texto"])
                ).grid(row=0, column=0, pady=(60, 8))

                tk.CTkLabel(
                    fav_scroll_frame,
                    text="Nenhum versículo favorito encontrado.",
                    font=("Arial", 16, "bold"),
                    text_color=self.config["texto"]
                ).grid(row=1, column=0)

        # Reação em tempo real ao digitar no campo de busca
        pesquisa_entry.bind("<KeyRelease>", lambda e: filtrar_favoritos())

        # Carregamento inicial
        carregar_e_renderizar_favoritos()
            
    def abrir_capitulos(self):
        janela_capitulos = tk.CTkFrame(self, fg_color=self.config["tema"])
        janela_capitulos.place(x=0, y=0, relwidth=1, relheight=1)
        janela_capitulos.lift()

        topo = tk.CTkFrame(janela_capitulos, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=15)

        btn_voltar = tk.CTkButton(
            topo,
            text="← Voltar ao leitor",
            fg_color=self.config["widgets"],
            hover_color="orange",
            text_color=self.config["tema"],
            font=("Arial", 14, "bold"),
            command=janela_capitulos.destroy
        )
        btn_voltar.pack(side="left")

        titulo = tk.CTkLabel(
            topo,
            text=f"Capítulos - {self.nome_livro_atual}",
            text_color=self.config["titulo"],
            font=("Arial", 24, "bold"),
            anchor='center'
        )
        titulo.place(relx=0.5, rely=0.5, anchor="center")

        frame_capitulos = tk.CTkScrollableFrame(janela_capitulos, fg_color=self.config["tema"])
        frame_capitulos.pack(fill="both", expand=True, padx=20, pady=15)

        for numero in range(1, len(self.dados_livro_atual) + 1):
            caps = tk.CTkButton(
                frame_capitulos,
                text=str(numero),
                fg_color=self.config["widgets"],
                text_color=self.config["tema"],
                hover_color="orange",
                font=("Arial", 18),
                width=75,
                height=50,
                corner_radius=12,
                command=lambda n=numero: (
                    setattr(self, 'indice_capitulo', [n - 1]),
                    janela_capitulos.destroy(),
                    self.atualizar_capitulo()
                )
            )
            caps.grid(row=(numero - 1) // 13, column=(numero - 1) % 13, padx=8, pady=8)
            
            
    def anotar(self):
        janela_de_anotacao = tk.CTkFrame(self, fg_color=self.config["tema"])
        janela_de_anotacao.place(x=0, y=0, relwidth=1, relheight=1)
        janela_de_anotacao.lift()

        topo = tk.CTkFrame(janela_de_anotacao, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=15)

        btn_voltar = tk.CTkButton(
            topo,
            text="← Voltar ao leitor",
            fg_color=self.config["widgets"],
            hover_color="orange",
            text_color=self.config["tema"],
            font=("Arial", 14, "bold"),
            command=janela_de_anotacao.destroy
        )
        btn_voltar.pack(side="left")

        tk.CTkLabel(
            topo,
            text=f"Anotação — {self.nome_livro_atual}",
            font=("Arial", 24, "bold"),
            text_color=self.config["titulo"]
        ).place(relx=0.5, rely=0.5, anchor="center")

        verso = tk.CTkLabel(
            janela_de_anotacao,
            text=self.current_clicked_verse,
            text_color=self.config["fonte da anotacao"],
            font=("Arial", 18),
            wraplength=650,
            justify="left"
        )
        verso.pack(padx=20, pady=(0, 10))

        caix = tk.CTkTextbox(
            janela_de_anotacao,
            border_width=1,
            border_color=self.config["remove botoes"],
            fg_color=self.config["tema"],
            text_color=self.config["fonte"],
            font=("Ubuntu", 15)
        )
        caix.pack(fill="both", expand=True, padx=20, pady=10)
        caix.insert("1.0", "Anote aqui...")

        # Função para limpar a caixa ao clicar/focar
        def ao_focar(event):
            if caix.get("1.0", "end-1c").strip() == "Anote aqui...":
                caix.delete("1.0", "end")

        # Função para restaurar o texto se o usuário clicar fora sem digitar nada
        def ao_desfocar(event):
            if not caix.get("1.0", "end-1c").strip():
                caix.insert("1.0", "Anote aqui...")

        # Associa os eventos de foco à caixa de texto
        caix.bind("<FocusIn>", ao_focar)
        caix.bind("<FocusOut>", ao_desfocar)

        def salvar_texto():
            texto_usuario = caix.get("1.0", "end-1c").strip()

            # Validação: impede salvar se estiver vazio ou com a frase padrão
            if not texto_usuario or texto_usuario == "Anote aqui...":
                self.mostrar_mensagem("A anotação não pode estar vazia!",'aviso')
                return

            texto = {
                "Livro": self.nome_livro_atual,
                "Capitulo": self.indice_capitulo[0] + 1,
                "Versiculo": self.current_clicked_verse,
                "anotação": texto_usuario
            }
            arquivo_anotacao = f"anotação_{self.nome_arquivo_atual}.json"

            anotacoes = []
            if os.path.exists(arquivo_anotacao):
                try:
                    with open(arquivo_anotacao, "r", encoding="utf-8") as arquivo:
                        conteudo = json.load(arquivo)
                        if isinstance(conteudo, list):
                            anotacoes = conteudo
                        elif isinstance(conteudo, dict):
                            anotacoes = [conteudo]
                except Exception:
                    anotacoes = []

            anotacoes.append(texto)

            with open(arquivo_anotacao, "w", encoding="utf-8") as arquivo:
                json.dump(anotacoes, arquivo, ensure_ascii=False, indent=4)

            janela_de_anotacao.destroy()
            self.mostrar_mensagem("Anotação salva com sucesso!",'sucesso')

        tk.CTkButton(
            janela_de_anotacao,
            text="Concluído!",
            font=("Arial", 15, "bold"),
            fg_color=self.config["widgets"],
            text_color=self.config["tema"],
            hover_color="orange",
            command=salvar_texto
        ).pack(pady=10)

    def salvar_progresso(self):
        prog = {
            "Livro": self.nome_livro_atual,
            "Capítulo": self.indice_capitulo[0]
        }
        progress_file = f"progresso_{self.nome_arquivo_atual}.json"

        progressos = []
        if os.path.exists(progress_file):
            try:
                with open(progress_file, "r", encoding="utf-8") as f:
                    conteudo = json.load(f)
                    if isinstance(conteudo, list):
                        progressos = conteudo
                    elif isinstance(conteudo, dict):
                        progressos = [conteudo]
            except Exception:
                progressos = []

        progressos.append(prog)

        with open(progress_file, "w", encoding="utf-8") as arquivo:
            json.dump(progressos, arquivo, ensure_ascii=False, indent=4)

        self.mostrar_mensagem("Progresso salvo!",'sucesso')


    def abrir_progresso(self):
        progress_file = f"progresso_{self.nome_arquivo_atual}.json"
        if os.path.exists(progress_file):
            try:
                with open(progress_file, "r", encoding="utf-8") as f:
                    prog = json.load(f)

                # Se for lista, pega o último registro salvo
                if isinstance(prog, list) and len(prog) > 0:
                    ultimo_prog = prog[-1]
                    if "Capítulo" in ultimo_prog:
                        self.indice_capitulo[0] = ultimo_prog["Capítulo"]
                elif isinstance(prog, dict) and "Capítulo" in prog:
                    self.indice_capitulo[0] = prog["Capítulo"]
            except Exception:
                pass

    def mostrar_mensagem(self, texto, tipo="sucesso"):
            estilos = {
                "sucesso": ("#69DB7C", "#102510"),
                "erro": ("#FF8787", "#3B1010"),
                "aviso": ("#FFE066", "#3D3000"),
                "info": ("#74C0FC", "#102A43")
            }

            fundo, cor_texto = estilos.get(
                tipo, estilos["info"]
            )

            if hasattr(self, "_aviso_atual"):
                try:
                    self._aviso_atual.destroy()
                except tk.TclError:
                    pass

            self._aviso_atual = tk.CTkLabel(
                self,
                text=texto,
                font=("Arial", 14, "bold"),
                fg_color=fundo,
                text_color=cor_texto,
                corner_radius=12,
                padx=22,
                pady=12
            )

            self._aviso_atual.place(
                relx=0.5,
                rely=0.92,
                anchor="center"
            )

            self._aviso_atual.lift()
            self._aviso_atual.after(
                2500,
                self._aviso_atual.destroy
            )
        
    def _caminho_arquivo_dados(self, nome_arquivo):
        pastas = []

        if getattr(sys, "frozen", False):
            pastas.append(os.path.dirname(sys.executable))

            pasta_interna = getattr(sys, "_MEIPASS", None)
            if pasta_interna:
                pastas.append(pasta_interna)

        pastas.append(os.path.dirname(os.path.abspath(__file__)))
        pastas.append(os.getcwd())

        for pasta in pastas:
            caminho = os.path.join(pasta, nome_arquivo)
            if os.path.isfile(caminho):
                return caminho

        return os.path.join(pastas[0], nome_arquivo)


    def obter_detalhes_livros(self, lista_livros):
        def obter_nome_arquivo(nome_livro):
            if not isinstance(nome_livro, str):
                return ""

            normalizado = unicodedata.normalize(
                "NFD", nome_livro.lower()
            )

            return "".join(
                letra
                for letra in normalizado
                if unicodedata.category(letra) != "Mn"
            )

        detalhes = []

        for livro in lista_livros:
            arq = obter_nome_arquivo(livro)

            total_caps = 0
            caminho_livro = self._caminho_arquivo_dados(
                f"{arq}.json"
            )

            try:
                with open(
                    caminho_livro, "r", encoding="utf-8"
                ) as f:
                    dados = json.load(f)

                if isinstance(dados, (dict, list)):
                    total_caps = len(dados)

            except (OSError, json.JSONDecodeError, TypeError):
                total_caps = 0

            caps_lidos = 0
            caminho_progresso = self._caminho_arquivo_dados(
                f"progresso_{arq}.json"
            )

            try:
                with open(
                    caminho_progresso, "r", encoding="utf-8"
                ) as f:
                    prog = json.load(f)

                if isinstance(prog, list) and total_caps > 0:
                    capitulos_lidos = set()

                    for item in prog:
                        if not isinstance(item, dict):
                            continue

                        nome_livro = obter_nome_arquivo(
                            item.get("Livro", "")
                        )

                        if nome_livro != arq:
                            continue

                        try:
                            capitulo = int(item.get("Capítulo"))
                        except (TypeError, ValueError):
                            continue

                        if 1 <= capitulo <= total_caps:
                            capitulos_lidos.add(capitulo)

                    caps_lidos = len(capitulos_lidos)

            except (OSError, json.JSONDecodeError, TypeError):
                pass

            porcentagem = (
                caps_lidos / total_caps * 100
                if total_caps > 0
                else 0.0
            )

            detalhes.append({
                "livro": livro,
                "caps_lidos": caps_lidos,
                "total_caps": total_caps,
                "porcentagem": porcentagem
            })

        return detalhes

    def calcular_progresso(self):
        detalhes_at = self.obter_detalhes_livros(ordem_biblica)
        detalhes_nt = self.obter_detalhes_livros(novo_testamento)

        total_at = sum(d["total_caps"] for d in detalhes_at)
        lidos_at = sum(d["caps_lidos"] for d in detalhes_at)

        total_nt = sum(d["total_caps"] for d in detalhes_nt)
        lidos_nt = sum(d["caps_lidos"] for d in detalhes_nt)

        porc_at = (lidos_at / total_at * 100) if total_at > 0 else 0.0
        porc_nt = (lidos_nt / total_nt * 100) if total_nt > 0 else 0.0

        total_biblia = total_at + total_nt
        lidos_total = lidos_at + lidos_nt
        porc_geral = (lidos_total / total_biblia * 100) if total_biblia > 0 else 0.0

        return porc_at, porc_nt, porc_geral

    def atualizar_texto_botao_progresso(self):
        if hasattr(self, 'botao_config'):
            _, _, porc_geral = self.calcular_progresso()
            self.botao_config.configure(text=f"📊 {porc_geral:.0f}%")

    def abrir_detalhes_testamento(self, titulo_testamento, lista_livros):
        """Abre uma janela secundária exibindo a porcentagem de leitura livro por livro."""
        detalhes = self.obter_detalhes_livros(lista_livros)

        janela_detalhes = tk.CTkFrame(
            self,
            fg_color=self.config['tema'],
            corner_radius=18,
            border_width=1,
            border_color=self.config['texto']
        )
        janela_detalhes.place(relx=0.5, rely=0.5, anchor="center")
        janela_detalhes.lift()

        topo = tk.CTkFrame(janela_detalhes, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=(15, 10))

        btn_voltar = tk.CTkButton(
            topo,
            text="← Voltar",
            width=80,
            height=30,
            fg_color=self.config["widgets"],
            hover_color="orange",
            text_color=self.config["tema"],
            font=("Arial", 12, "bold"),
            command=janela_detalhes.destroy
        )
        btn_voltar.pack(side="left")

        tk.CTkLabel(
            topo,
            text=f"📚 Livros — {titulo_testamento}",
            font=("Arial", 18, "bold"),
            text_color=self.config["titulo"]
        ).pack(side="left", padx=15)

        scroll_frame = tk.CTkScrollableFrame(
            janela_detalhes,
            width=360,
            height=380,
            fg_color="transparent"
        )
        scroll_frame.pack(padx=15, pady=10, fill="both", expand=True)

        # Filtra e exibe os livros (destacando os que têm leitura em andamento)
        for item in detalhes:
            livro = item["livro"]
            porc = item["porcentagem"]
            lidos = item["caps_lidos"]
            total = item["total_caps"]

            card_livro = tk.CTkFrame(
                scroll_frame,
                fg_color=self.config["widgets"] if lidos > 0 else "transparent",
                corner_radius=8,
                border_width=1 if lidos == 0 else 0,
                border_color=self.config["texto"]
            )
            card_livro.pack(fill="x", pady=4, padx=5)

            # Define cor do texto dependendo se o livro tem progresso ou não
            cor_texto = self.config["tema"] if lidos > 0 else self.config["texto"]

            info_frame = tk.CTkFrame(card_livro, fg_color="transparent")
            info_frame.pack(fill="x", padx=10, pady=(6, 2))
            tk.CTkLabel(
                info_frame,
                text=livro,
                font=("Arial", 14, "bold"),
                text_color=cor_texto
            ).pack(side="left")

            tk.CTkLabel(
                info_frame,
                text=f"{porc:.0f}% ({lidos}/{total} cap.)",
                font=("Arial", 12),
                text_color=cor_texto
            ).pack(side="right")

            barra = tk.CTkProgressBar(card_livro, height=6, width=320)
            barra.set(porc / 100)
            if lidos > 0:
                barra.configure(progress_color="orange")
            barra.pack(padx=10, pady=(0, 6))

    def abrir_menu_config(self):
        porc_at, porc_nt, porc_geral = self.calcular_progresso()
        self.atualizar_texto_botao_progresso()


        menu_progresso = tk.CTkFrame(
            self,
            fg_color=self.config['tema'],
            corner_radius=18,
            border_width=1,
            border_color=self.config['texto']
        )
        menu_progresso.place(relx=0.5, rely=0.5, anchor="center")
        menu_progresso.lift()

        topo = tk.CTkFrame(menu_progresso, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=(15, 10))

        tk.CTkLabel(
            topo,
            text="📊 Progresso de Leitura",
            font=("Arial", 20, "bold"),
            text_color=self.config["titulo"]
        ).pack(side="left", padx=(0, 20))

        btn_fechar = tk.CTkButton(
            topo,
            text="✕",
            width=30,
            height=30,
            fg_color="transparent",
            hover_color="orange",
            text_color=self.config["texto"],
            font=("Arial", 16, "bold"),
            command=menu_progresso.destroy
        )
        btn_fechar.pack(side="right")

        card = tk.CTkFrame(menu_progresso, fg_color="transparent")
        card.pack(padx=25, pady=15, fill="x")

        # Botão interativo para o Antigo Testamento
        btn_at = tk.CTkButton(
            card,
            text=f"📜 Antigo Testamento: {porc_at:.1f}%  ›",
            font=("Arial", 15, "bold"),
            fg_color=self.config["tema"],
            text_color=self.config["texto"],
            hover_color="#211b15",
            corner_radius=10,
            height=40,
            anchor="w",
            command=lambda: self.abrir_detalhes_testamento("Antigo Testamento", ordem_biblica)
        )
        btn_at.pack(fill="x", pady=(5, 2))

        bar_at = tk.CTkProgressBar(card, width=300, height=10)
        bar_at.set(porc_at / 100)
        bar_at.pack(pady=(0, 15))

        # Botão interativo para o Novo Testamento
        btn_nt = tk.CTkButton(
            card,
            text=f"✝️ Novo Testamento: {porc_nt:.1f}%  ›",
            font=("Arial", 15, "bold"),
            fg_color=self.config["tema"],
            text_color=self.config["texto"],
            hover_color="#211b15",
            corner_radius=10,
            height=40,
            anchor="w",
            command=lambda: self.abrir_detalhes_testamento("Novo Testamento", novo_testamento)
        )
        btn_nt.pack(fill="x", pady=(5, 2))

        bar_nt = tk.CTkProgressBar(card, width=300, height=10)
        bar_nt.set(porc_nt / 100)
        bar_nt.pack(pady=(0, 15))

        # Resumo do Progresso Total
        tk.CTkLabel(
            card,
            text=f"📖 Total da Bíblia Lido: {porc_geral:.1f}%",
            font=("Arial", 15, "bold"),
            text_color=self.config["titulo"],
            anchor="w"
        ).pack(fill="x", pady=(5, 2))

        bar_geral = tk.CTkProgressBar(card, width=300, height=12)
        bar_geral.set(porc_geral / 100)
        bar_geral.pack(pady=(0, 10))