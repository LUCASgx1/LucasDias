import customtkinter as tk
import json
import os
from datetime import datetime

class Janela2Frame(tk.CTkFrame):
    def __init__(self, parent, config, controller):
        super().__init__(parent, fg_color=config["tema"])
        self.config = config
        self.controller = controller

        # Estado do backend de anotações
        self.todas_as_anotacoes = []
        self.filtro_ativo = "Todas"

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._construir_interface()

    def atualizar_config(self, config):
        self.config = config
        self.configure(fg_color=config["tema"])

    def _construir_interface(self):
        tema = self.config["tema"]
        texto = self.config["texto"]
        titulo = self.config["titulo"]                  
        widgets = self.config["widgets"]
        texto_botoes = self.config["texto botoes"]
        fonte = self.config["fonte"]

        # --- MENU LATERAL (SIDEBAR) ---
        sidebar = tk.CTkFrame(
            self, 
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
            text="✎", 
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
            text="Minhas anotações", 
            font=("Segoe UI", 11), 
            text_color=self.config['texto']
        ).pack(anchor="w")

        # Divisor
        divisor = tk.CTkFrame(sidebar, height=1, fg_color=self.config['tema'])
        divisor.pack(fill="x", padx=18, pady=(0, 14))

        # Itens de navegação
        itens_menu = [
            ("🏠", "Início"),
            ("🔎", "Pesquisar"),
            ("★", "Favoritos"),
            ("🎲", "Versículo Aleatório")
        ]

        def menu_lateral(acao):
            if acao == "Início":
                self.controller("inicio")
            elif acao == "Pesquisar":
                self.controller("janela1")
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
                fg_color=self.config["tema"],
                hover_color='#211b15',
                text_color=self.config["titulo"],
                corner_radius=10,
                height=42,
                command=lambda x=texto_menu: menu_lateral(x)
            )
            botao_menu.pack(fill="x", pady=3)

        # Cartão de Versículo na Base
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
        
        # --- ÁREA PRINCIPAL DA JANELA 2 (MINHAS ANOTAÇÕES) ---
        self.area_principal = tk.CTkFrame(self, fg_color=tema, corner_radius=0)
        self.area_principal.grid(row=0, column=1, sticky="nsew")
        self.area_principal.grid_columnconfigure(0, weight=1)
        self.area_principal.grid_rowconfigure(3, weight=1)
        
        cabecalho = tk.CTkFrame(self.area_principal, fg_color="transparent")
        cabecalho.grid(row=0, column=0, sticky="ew", padx=25, pady=(20, 10))
        cabecalho.grid_columnconfigure(0, weight=1)

        titulo_frame = tk.CTkFrame(cabecalho, fg_color="transparent")
        titulo_frame.grid(row=0, column=0, sticky="w")

        tk.CTkLabel(titulo_frame, text="✎", font=("Arial", 36), text_color=titulo).pack(side="left", padx=(0, 10))

        titulo_textos = tk.CTkFrame(titulo_frame, fg_color="transparent")
        titulo_textos.pack(side="left")

        tk.CTkLabel(titulo_textos, text="Minhas anotações: ", font=("Arial", 26, "bold"), text_color=texto).pack(anchor="w")
        tk.CTkLabel(titulo_textos, text="Todas as suas anotações em um só lugar.", font=("Arial", 13), text_color=fonte).pack(anchor="w")

        self.contador = tk.CTkFrame(cabecalho, fg_color=widgets, corner_radius=10)
        self.contador.grid(row=0, column=1, sticky="e", padx=(10, 0))

        tk.CTkLabel(self.contador, text="✎", font=("Arial", 18), text_color=texto_botoes).pack(side="left", padx=(12, 3), pady=8)

        contador_texto = tk.CTkFrame(self.contador, fg_color="transparent")
        contador_texto.pack(side="left", padx=(0, 12), pady=6)

        self.lbl_qtd_anotacoes = tk.CTkLabel(contador_texto, text="0", font=("Arial", 14, "bold"), text_color=texto_botoes)
        self.lbl_qtd_anotacoes.pack(anchor="w")

        tk.CTkLabel(contador_texto, text="anotações", font=("Arial", 10), text_color=texto_botoes).pack(anchor="w")

        # --- BARRA DE PESQUISA ---
        pesquisa_frame = tk.CTkFrame(self.area_principal, fg_color=tema, border_color=fonte, corner_radius=8, height=45)
        pesquisa_frame.grid(row=1, column=0, sticky="ew", padx=25, pady=(5, 10))
        pesquisa_frame.grid_propagate(False)

        tk.CTkLabel(pesquisa_frame, text="⌕", font=("Arial", 20), text_color=fonte).pack(side="left", padx=(12, 5))

        self.pesquisa_entry = tk.CTkEntry(
            pesquisa_frame,
            placeholder_text="Pesquisar anotações...",
            placeholder_text_color=fonte,
            fg_color="transparent",
            text_color=fonte,
            border_width=0,
            font=("Arial", 14)
        )
        self.pesquisa_entry.pack(fill="both", expand=True, padx=5)
        self.pesquisa_entry.bind("<KeyRelease>", lambda e: self.filtrar_anotacoes())

        # --- FILTROS ---
        filtros = tk.CTkFrame(self.area_principal, fg_color="transparent")
        filtros.grid(row=2, column=0, sticky="ew", padx=25, pady=(0, 10))

        self.btn_todas = tk.CTkButton(
            filtros,
            text="Todas",
            width=90,
            height=32,
            corner_radius=15,
            fg_color=widgets,
            hover_color='orange',
            text_color=texto_botoes,
            border_width=0,
            font=("Arial", 12),
            command=lambda: self._selecionar_filtro("Todas")
        )
        self.btn_todas.pack(side="left", padx=(0, 6))

        self.btn_favoritas = tk.CTkButton(
            filtros,
            text="Favoritas",
            width=90,
            height=32,
            corner_radius=15,
            fg_color=tema,
            hover_color='orange',
            text_color=texto,
            border_width=1,
            border_color=widgets,
            font=("Arial", 12),
            command=lambda: self._selecionar_filtro("Favoritas")
        )
        self.btn_favoritas.pack(side="left", padx=4)

        self.combo_livros = tk.CTkOptionMenu(
            filtros,
            values=["Todos os livros"],
            width=140,
            height=32,
            fg_color=tema,
            button_color=widgets,
            button_hover_color='orange',
            text_color=texto,
            corner_radius=15,
            command=lambda val: self.filtrar_anotacoes()
        )
        self.combo_livros.pack(side="left", padx=4)

        # --- CONTAINER ROLÁVEL ---
        self.notes_scroll_frame = tk.CTkScrollableFrame(
            self.area_principal,
            fg_color="transparent",
            scrollbar_button_color=widgets,
            scrollbar_button_hover_color=self.config.get("cor menu", "orange")
        )
        self.notes_scroll_frame.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 15))
        self.notes_scroll_frame.grid_columnconfigure(0, weight=1)

        self.carregar_anotacoes()

    def _selecionar_filtro(self, tipo):
        self.filtro_ativo = tipo
        widgets = self.config["widgets"]
        tema = self.config["tema"]
        texto_botoes = self.config["texto botoes"]
        texto = self.config["texto"]

        if tipo == "Todas":
            self.btn_todas.configure(fg_color=widgets, text_color=texto_botoes, border_width=0)
            self.btn_favoritas.configure(fg_color=tema, text_color=texto, border_width=1, border_color=widgets)
        else:
            self.btn_favoritas.configure(fg_color=widgets, text_color=texto_botoes, border_width=0)
            self.btn_todas.configure(fg_color=tema, text_color=texto, border_width=1, border_color=widgets)

        self.filtrar_anotacoes()

    def carregar_anotacoes(self):
        self.todas_as_anotacoes.clear()

        for filename in os.listdir("."):
            if filename.startswith("anotação_") and filename.endswith(".json"):
                try:
                    with open(filename, "r", encoding="utf-8") as f:
                        conteudo = json.load(f)

                    # Garante leitura tanto de listas quanto de dicionários
                    lista_anotacoes = conteudo if isinstance(conteudo, list) else [conteudo]

                    for idx, annotation_data in enumerate(lista_anotacoes):
                        book_name = annotation_data.get("Livro") or filename.replace("anotação_", "").replace(".json", "").capitalize()
                        annotation_text = annotation_data.get("anotação") or annotation_data.get("anotacao", "Nenhuma anotação encontrada.")
                        capitulo = annotation_data.get("Capitulo")
                        versiculo = annotation_data.get("Versiculo")

                        data_anotacao = annotation_data.get("data")
                        if not data_anotacao:
                            mtime = os.path.getmtime(filename)
                            data_anotacao = datetime.fromtimestamp(mtime).strftime("%d/%m/%Y %H:%M")

                        is_fav = bool(annotation_data.get("favorito", False))

                        self.todas_as_anotacoes.append({
                            "filename": filename,
                            "index": idx,
                            "livro": book_name,
                            "capitulo": capitulo,
                            "versiculo": versiculo,
                            "texto": annotation_text,
                            "data": data_anotacao,
                            "favorito": is_fav
                        })
                except Exception as e:
                    print(f"Erro ao carregar {filename}: {e}")

        livros_unicos = sorted(list(set(item["livro"] for item in self.todas_as_anotacoes)))
        self.combo_livros.configure(values=["Todos os livros"] + livros_unicos)

        self.filtrar_anotacoes()

    def filtrar_anotacoes(self, *args):
        for child in self.notes_scroll_frame.winfo_children():
            child.destroy()

        texto_busca = self.pesquisa_entry.get().lower().strip()
        livro_selecionado = self.combo_livros.get()

        quantidade = 0
        linha = 0

        for item in self.todas_as_anotacoes:
            book_name = item["livro"]
            annotation_text = item["texto"]
            data_anotacao = item["data"]
            is_fav = item["favorito"]
            capitulo = item.get("capitulo")

            # 1. Filtro de Aba (Todas / Favoritas)
            if self.filtro_ativo == "Favoritas" and not is_fav:
                continue

            # 2. Filtro por Livro selecionado
            if livro_selecionado != "Todos os livros" and book_name != livro_selecionado:
                continue

            # 3. Pesquisa por Texto
            if texto_busca:
                conteudo_busca = f"{book_name} {annotation_text}".lower()
                if texto_busca not in conteudo_busca:
                    continue

            quantidade += 1

            # Criação do Cartão com cursor indicando clique
            card = tk.CTkFrame(
                self.notes_scroll_frame,
                fg_color=self.config["tema"],
                border_width=1,
                border_color=self.config["widgets"],
                corner_radius=12,
                cursor="hand2"
            )
            card.grid(row=linha, column=0, sticky="ew", padx=5, pady=6)
            card.grid_columnconfigure(0, weight=1)

            topo = tk.CTkFrame(card, fg_color="transparent")
            topo.grid(row=0, column=0, sticky="ew", padx=15, pady=(12, 4))

            icone_topo = tk.CTkLabel(topo, text="✎", font=("Arial", 22), text_color=self.config["titulo"])
            icone_topo.pack(side="left", padx=(0, 8))
            
            lbl_titulo_card = book_name
            if capitulo:
                lbl_titulo_card += f" · Cap. {capitulo}"

            lbl_titulo = tk.CTkLabel(topo, text=lbl_titulo_card, font=("Arial", 16, "bold"), text_color=self.config["titulo"])
            lbl_titulo.pack(side="left")

            lbl_data = tk.CTkLabel(
                topo,
                text=f"📅 {data_anotacao}",
                font=("Arial", 11),
                text_color=self.config["fonte"]
            )
            lbl_data.pack(side="right", padx=8)

            lbl_texto = tk.CTkLabel(
                card,
                text=annotation_text,
                font=("Arial", 13),
                text_color=self.config.get("fonte da anotacao", self.config["texto"]),
                justify="left",
                anchor="w",
                wraplength=700
            )
            lbl_texto.grid(row=1, column=0, sticky="ew", padx=45, pady=(4, 10))

            botoes = tk.CTkFrame(card, fg_color="transparent")
            botoes.grid(row=2, column=0, sticky="w", padx=40, pady=(0, 10))

            # --- FUNÇÃO DE EDITAR ANOTAÇÃO ---
            def abrir_janela_edicao(item_atual=item):
                janela_edicao=tk.CTkFrame(self,fg_color=self.config['tema'])
                janela_edicao.place(relx=0.5, rely=0.5, anchor="center")

                tk.CTkLabel(
                    janela_edicao,
                    text="Editar Anotação",
                    font=("Arial", 18, "bold"),
                    text_color=self.config["titulo"]
                ).pack(pady=(20, 10), padx=20, anchor="w")

                txt_box = tk.CTkTextbox(
                    janela_edicao,
                    width=410,
                    height=180,
                    fg_color=self.config["widgets"],
                    text_color=self.config["texto botoes"],
                    font=("Arial", 13)
                )
                txt_box.pack(pady=10, padx=20)
                txt_box.insert("1.0", item_atual["texto"])

                botoes_edit = tk.CTkFrame(janela_edicao, fg_color="transparent")
                botoes_edit.pack(fill="x", padx=20, pady=10)
                
                
                def salvar_alteracao():
                    novo_texto = txt_box.get("1.0", "end-1c").strip()
                    fn = item_atual["filename"]
                    idx = item_atual["index"]
                    try:
                        if os.path.exists(fn):
                            with open(fn, "r", encoding="utf-8") as f:
                                conteudo = json.load(f)

                            if isinstance(conteudo, list) and 0 <= idx < len(conteudo):
                                if "anotação" in conteudo[idx]:
                                    conteudo[idx]["anotação"] = novo_texto
                                else:
                                    conteudo[idx]["anotacao"] = novo_texto
                            elif isinstance(conteudo, dict):
                                if "anotação" in conteudo:
                                    conteudo["anotação"] = novo_texto
                                else:
                                    conteudo["anotacao"] = novo_texto

                            with open(fn, "w", encoding="utf-8") as f:
                                json.dump(conteudo, f, ensure_ascii=False, indent=4)
                    except Exception as e:
                        print(f"Erro ao salvar edição: {e}")

                    janela_edicao.destroy()
                    self.carregar_anotacoes()
                    self.mostrar_mensagem("Editado com sucesso!", "sucesso")
                    
                    

                tk.CTkButton(
                    botoes_edit,
                    text="Salvar",
                    fg_color=self.config["widgets"],
                    text_color=self.config["texto botoes"],
                    hover_color="orange",
                    command=salvar_alteracao
                ).pack(side="right", padx=5)
                
    
                
            

                
                

                tk.CTkButton(
                    botoes_edit,
                    text="Cancelar",
                    fg_color="transparent",
                    text_color=self.config["texto"],
                    border_width=1,
                    border_color=self.config["widgets"],
                    hover_color="orange",
                    command=janela_edicao.destroy
                ).pack(side="right", padx=5)
                
        
            # Vincula o clique em qualquer parte do cartão para abrir a edição
            def click_handler(event, item_atual=item):
                abrir_janela_edicao(item_atual)

            card.bind("<Button-1>", click_handler)
            topo.bind("<Button-1>", click_handler)
            icone_topo.bind("<Button-1>", click_handler)
            lbl_titulo.bind("<Button-1>", click_handler)
            lbl_data.bind("<Button-1>", click_handler)
            lbl_texto.bind("<Button-1>", click_handler)
            
            
        
            # Alternar Favorito no arquivo JSON
            def alternar_favorito(item_atual=item):
                novo_status = not item_atual["favorito"]
                fn = item_atual["filename"]
                idx = item_atual["index"]
                try:
                    if os.path.exists(fn):
                        with open(fn, "r", encoding="utf-8") as f:
                            conteudo = json.load(f)

                        if isinstance(conteudo, list) and 0 <= idx < len(conteudo):
                            conteudo[idx]["favorito"] = novo_status
                        elif isinstance(conteudo, dict):
                            conteudo["favorito"] = novo_status

                        with open(fn, "w", encoding="utf-8") as f:
                            json.dump(conteudo, f, ensure_ascii=False, indent=4)
                except Exception as e:
                    print(f"Erro ao favoritar anotação: {e}")
                self.carregar_anotacoes()

            tk.CTkButton(
                botoes,
                text="★" if is_fav else "☆",
                width=35,
                height=30,
                fg_color="transparent",
                hover_color='orange',
                text_color="orange" if is_fav else self.config["texto"],
                font=("Arial", 18),
                corner_radius=6,
                command=alternar_favorito
            ).pack(side="left", padx=(0, 4))

            # Excluir anotação individual de lista no JSON
            def excluir_anotacao(item_atual=item):
                fn = item_atual["filename"]
                idx = item_atual["index"]
                if os.path.exists(fn):
                    try:
                        with open(fn, "r", encoding="utf-8") as f:
                            conteudo = json.load(f)

                        if isinstance(conteudo, list):
                            if 0 <= idx < len(conteudo):
                                conteudo.pop(idx)
                            if conteudo:
                                with open(fn, "w", encoding="utf-8") as f:
                                    json.dump(conteudo, f, ensure_ascii=False, indent=4)
                            else:
                                os.remove(fn)
                        else:
                            os.remove(fn)
                    except Exception as e:
                        print(f"Erro ao remover item de {fn}: {e}")
                self.carregar_anotacoes()

            tk.CTkButton(
                botoes,
                text="🗑️",
                width=35,
                height=30,
                fg_color="transparent",
                hover_color='orange',
                text_color=self.config["texto"],
                font=("Arial", 18),
                corner_radius=6,
                command=excluir_anotacao
            ).pack(side="left", padx=2)

            linha += 1

        self.lbl_qtd_anotacoes.configure(text=str(quantidade))

        if quantidade == 0:
            tk.CTkLabel(
                self.notes_scroll_frame,
                text="✎",
                font=("Arial", 40),
                text_color=self.config.get("cor do texto", self.config["texto"])
            ).grid(row=0, column=0, pady=(60, 8))

            tk.CTkLabel(
                self.notes_scroll_frame,
                text="Nenhuma anotação encontrada.",
                font=("Arial", 16, "bold"),
                text_color=self.config["texto"]
            ).grid(row=1, column=0)
            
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
                        


    # --- TELA DE FAVORITOS (LAYOUT ADAPTADO DA JANELA 2) ---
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