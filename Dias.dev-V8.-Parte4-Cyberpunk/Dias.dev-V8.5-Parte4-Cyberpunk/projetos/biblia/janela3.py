import json
import os
import random
import re
import sys
import unicodedata
from datetime import datetime

import customtkinter as tk
from biblia import ordem_biblica, novo_testamento
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps


class Janela3Frame(tk.CTkFrame):
    def __init__(self, parent, config, controller):
        self.config = config
        self.controller = controller
        self.cores = self._obter_cores(config)
        super().__init__(parent, fg_color=self.cores["fundo"])

        self.imagem_atual = [None, None]
        self._img_tk_tela_cheia = None
        self.dados_recebidos = [None, None, None, None, None]
        self.versiculo_atual = None
        self.fonte_texto = "Arial"
        self.cor_texto_versiculo = "#FFD700"
        self.cor_sombra_versiculo = "#17120A"
        self.opacidade_sombra = 175
        self.desfoque_sombra = 5
        self.deslocamento_sombra = (3, 4)
        self._imagem_fundo_atual = None
        self._miniaturas = {}
        self._aviso_atual = None
        self.exibir_historico_lateral = False
        self.diretorio_base = self._obter_diretorio_base()
        self.pasta_fontes = os.path.join(self.diretorio_base, "assets", "fontes")
        os.makedirs(self.pasta_fontes, exist_ok=True)
        self._fontes_personalizadas = {}
        self._carregar_fontes_personalizadas()
        self.pasta_historico = os.path.join(self.diretorio_base, "historico_imagens")
        os.makedirs(self.pasta_historico, exist_ok=True)

        self._construir_interface()
        self.atualizar_historico()

    def _obter_cores(self, config):
        return {
            "fundo": config.get("tema", "black"),
            "cartao": "#15151B",
            "cartao_suave": "#202020",
            "borda": "#3A3A3A",
            "texto": config.get("fonte", config.get("texto", "white")),
            "secundario": config.get("fonte da anotacao", "lightblue"),
            "titulo": config.get("titulo", config.get("cor do texto", "yellow")),
            "referencia": config.get("cor do texto", config.get("titulo", "yellow")),
            "destaque": config.get("widgets", "#E7C21C"),
            "hover": config.get("cor menu", "green"),
            "texto_botao": config.get("texto botoes", "black"),
            "remover": config.get("remove botoes", "white"),
            "verde": config.get("cor menu", "green"),
        }

    def _obter_diretorio_base(self):
        if getattr(sys, "frozen", False):
            return os.path.dirname(os.path.abspath(sys.executable))
        return os.path.dirname(os.path.abspath(__file__))

    def _resolver_caminho(self, nome):
        if not nome:
            return None
        candidatos = [nome, os.path.join(self.diretorio_base, nome)]
        for caminho in candidatos:
            if os.path.isfile(caminho):
                return os.path.abspath(caminho)
        return None

    def _mapear_fontes_windows(self):
        return {
            "Arial": ("arial.ttf", "arialbd.ttf"),
            "Goudy Old Style": ("GOUDOS.TTF", "GOUDOSB.TTF"),
            "Ink Free": ("Inkfree.ttf", "Inkfree.ttf"),
            "Bahnschrift": ("bahnschrift.ttf", "bahnschrift.ttf"),
            "Bodoni MT": ("BOD_R.TTF", "BOD_B.TTF"),
            "Agency FB": ("AGENCYR.TTF", "AGENCYB.TTF"),
            "Forte": ("FORTE.TTF", "FORTE.TTF"),
            "Gabriola": ("Gabriola.ttf", "Gabriola.ttf"),
            "Segoe Script": ("segoesc.ttf", "segoescb.ttf"),
            "Segoe Print": ("segoepr.ttf", "segoeprb.ttf"),
            "MV Boli": ("mvboli.ttf", "mvboli.ttf"),
            "Constantia": ("constan.ttf", "constanb.ttf"),
            "Cambria": ("cambria.ttc", "cambriab.ttf"),
            "Georgia": ("georgia.ttf", "georgiab.ttf"),
            "Impact": ("impact.ttf", "impact.ttf"),
            "Franklin Gothic Medium": ("framd.ttf", "framd.ttf"),
            "Times New Roman": ("times.ttf", "timesbd.ttf"),
            "Verdana": ("verdana.ttf", "verdanab.ttf"),
            "Trebuchet MS": ("trebuc.ttf", "trebucbd.ttf"),
            "Segoe UI": ("segoeui.ttf", "segoeuib.ttf"),
        }

    def _carregar_fontes_personalizadas(self):
        """Registra arquivos TTF/OTF locais no CustomTkinter e no Pillow."""
        try:
            arquivos = os.listdir(self.pasta_fontes)
        except OSError:
            return

        for nome in arquivos:
            if not nome.lower().endswith((".ttf", ".otf")):
                continue

            caminho = os.path.join(self.pasta_fontes, nome)
            try:
                fonte_pil = ImageFont.truetype(caminho, 16)
                familia = fonte_pil.getname()[0]
                carregada = False
                if hasattr(tk, "FontManager"):
                    carregada = tk.FontManager.load_font(caminho)
                if carregada:
                    self._fontes_personalizadas.setdefault(familia, []).append(caminho)
            except Exception as erro:
                print(f"Não foi possível carregar a fonte {nome}: {erro}")

    def _caminho_fonte_windows(self, nome_arquivo):
        pasta = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
        caminho = os.path.join(pasta, nome_arquivo)
        if os.path.isfile(caminho):
            return caminho

        try:
            nome_procurado = nome_arquivo.casefold()
            for nome_existente in os.listdir(pasta):
                if nome_existente.casefold() == nome_procurado:
                    return os.path.join(pasta, nome_existente)
        except OSError:
            pass
        return None

    def _obter_fontes_disponiveis(self):
        fontes = []
        for familia, arquivos in self._mapear_fontes_windows().items():
            if any(self._caminho_fonte_windows(nome) for nome in arquivos):
                fontes.append(familia)

        for familia in self._fontes_personalizadas:
            if familia not in fontes:
                fontes.append(familia)

        if "Arial" not in fontes:
            fontes.insert(0, "Arial")
        return fontes

    def _carregar_fonte(self, tamanho, negrito=False):
        caminhos_personalizados = self._fontes_personalizadas.get(self.fonte_texto, [])
        if caminhos_personalizados:
            for caminho in caminhos_personalizados:
                try:
                    return ImageFont.truetype(caminho, tamanho)
                except OSError:
                    continue

        arquivos_fontes = self._mapear_fontes_windows()
        arquivos = arquivos_fontes.get(self.fonte_texto, arquivos_fontes["Arial"])
        nome = arquivos[1] if negrito else arquivos[0]
        caminho = self._caminho_fonte_windows(nome)

        if caminho:
            try:
                return ImageFont.truetype(caminho, tamanho)
            except OSError:
                pass

        caminho_arial = self._caminho_fonte_windows("arial.ttf")
        if caminho_arial:
            return ImageFont.truetype(caminho_arial, tamanho)
        return ImageFont.load_default()

    def _cor_com_alpha(self, cor, alpha):
        cor = cor.lstrip("#")
        if len(cor) == 3:
            cor = "".join(letra * 2 for letra in cor)
        try:
            return tuple(int(cor[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)
        except ValueError:
            return (0, 0, 0, alpha)

    def _preparar_dados_para_regenerar(self):
        dados = self.versiculo_atual
        if not dados:
            return False

        versiculos = dados.get("versiculos", [])
        if versiculos:
            numeros = [str(item["numero"]) for item in versiculos]
            textos = [str(item["texto"]) for item in versiculos]
        else:
            numeros = [str(dados.get("numero", "1"))]
            textos = [str(dados.get("texto", ""))]

        self.dados_recebidos = [
            dados.get("livro"),
            dados.get("capitulo"),
            numeros,
            textos,
            self._imagem_fundo_atual
        ]
        return True

    def atualizar_config(self, config):
        imagem_salva = self.imagem_atual[0]
        versiculo_salvo = self.versiculo_atual
        self.config = config
        self.cores = self._obter_cores(config)
        self.configure(fg_color=self.cores["fundo"])

        for widget in self.winfo_children():
            widget.destroy()

        self._miniaturas = {}
        self._aviso_atual = None
        self._construir_interface()

        if imagem_salva is not None:
            self._exibir_imagem(imagem_salva)
        self.versiculo_atual = versiculo_salvo
        self.atualizar_historico()

    def _construir_interface(self):
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR LATERAL ESQUERDA ---
        sidebar = tk.CTkFrame(
            self, 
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
            text="🎲", 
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
            text_color=self.config['cor do texto']
        ).pack(anchor="w")

        tk.CTkLabel(
            logo_text_frame, 
            text="Versículos aleatórios e gerados", 
            font=("Segoe UI", 11), 
            text_color=self.config['texto']
        ).pack(anchor="w")

        divisor = tk.CTkFrame(sidebar, height=1, fg_color=self.config['tema'])
        divisor.pack(fill="x", padx=18, pady=(0, 14))

        itens_menu = [
            ("🏠", "Início"),
            ("🔎", "Pesquisar"),
            ("🗒", "Minhas Anotações"),
            ("📁", "Histórico de Imagens")
        ]

        def menu_lateral(acao):
            if acao == "Início":
                self.destroy()
                self.controller("inicio")
            elif acao == "Minhas Anotações":
                self.destroy()
                self.controller("janela2")
            elif acao == "Pesquisar":
                self.controller("janela1")
            elif acao == "Histórico de Imagens":
                self.alternar_painel_historico()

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

        # --- ÁREA DE CONTEÚDO PRINCIPAL (Direita) ---
        conteudo_principal = tk.CTkFrame(self, fg_color="transparent")
        conteudo_principal.grid(row=0, column=1, sticky="nsew")
        conteudo_principal.grid_columnconfigure(0, weight=1)
        conteudo_principal.grid_rowconfigure(1, weight=1)

        cabecalho = tk.CTkFrame(conteudo_principal, fg_color="transparent")
        cabecalho.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 12))
        cabecalho.grid_columnconfigure(0, weight=1)

        titulo = tk.CTkLabel(
            cabecalho,
            text="🎲 Versículo Aleatório",
            font=("Arial", 25, "bold"),
            text_color=self.cores["texto"],
            anchor="w",
        )
        titulo.grid(row=0, column=0, sticky="w")

        btn_voltar = tk.CTkButton(
            cabecalho,
            text="←  Voltar ao início",
            command=lambda: self.controller("inicio"),
            width=160,
            height=38,
            corner_radius=11,
            fg_color=self.config["widgets"],
            hover_color='orange',
            text_color=self.config["tema"],
            font=("Arial", 13, "bold"),
        )
        btn_voltar.grid(row=0, column=1, rowspan=2, sticky="e", padx=(18, 0))

        self.corpo = tk.CTkFrame(conteudo_principal, fg_color="transparent")
        self.corpo.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 22))
        self.corpo.grid_rowconfigure(0, weight=1)
        
        self.corpo.grid_columnconfigure(0, weight=3, minsize=430)
        self.corpo.grid_columnconfigure(1, weight=1, minsize=300)

        self._construir_painel_previa(self.corpo)
        self._construir_painel_historico(self.corpo)

        # --- FRAME DE TELA CHEIA ABSOLUTA (Inicialmente oculto) ---
        self.frame_tela_cheia = tk.CTkFrame(self, fg_color=self.cores["fundo"], corner_radius=0)
        self.frame_tela_cheia.grid_rowconfigure(1, weight=1)
        self.frame_tela_cheia.grid_columnconfigure(0, weight=1)
        self.frame_tela_cheia.grid_remove()

        self.label_imagem_tela_cheia = tk.CTkLabel(
            self.frame_tela_cheia,
            text="",
            fg_color="transparent"
        )
        self.label_imagem_tela_cheia.grid(row=1, column=0, sticky="nsew", padx=25, pady=20)
        self.label_imagem_tela_cheia.bind("<Configure>", self._redimensionar_imagem_tela_cheia)

        topo_tela_cheia = tk.CTkFrame(self.frame_tela_cheia, fg_color="transparent")
        topo_tela_cheia.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 0))
        topo_tela_cheia.grid_columnconfigure(0, weight=1)

        tk.CTkLabel(
            topo_tela_cheia,
            text="Pré-visualização da imagem",
            font=("Arial", 16, "bold"),
            text_color=self.cores["texto"]
        ).grid(row=0, column=0, sticky="w")

        tk.CTkButton(
            topo_tela_cheia,
            text="✕  Fechar",
            width=110,
            height=36,
            corner_radius=10,
            fg_color=self.cores["destaque"],
            hover_color="orange",
            text_color=self.cores["texto_botao"],
            command=self.fechar_imagem_tela_cheia
        ).grid(row=0, column=1, sticky="e")

        self.frame_tela_cheia.bind("<Escape>", lambda evento: self.fechar_imagem_tela_cheia())

    def alternar_painel_historico(self):
        self.exibir_historico_lateral = not getattr(self, "exibir_historico_lateral", True)
        if hasattr(self, "painel_historico_frame"):
            if self.exibir_historico_lateral:
                self.painel_historico_frame.grid(row=0, column=1, sticky="nsew")
                self.corpo.grid_columnconfigure(1, weight=1, minsize=300)
            else:
                self.painel_historico_frame.grid_remove()
                self.corpo.grid_columnconfigure(1, weight=0, minsize=0)

    def _construir_painel_previa(self, parent):
        painel = tk.CTkFrame(
            parent,
            fg_color=self.config["tema"],
            corner_radius=18,
            border_width=1,
            border_color=self.config["texto"],
        )
        painel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.painel_previa = painel
        painel.grid_rowconfigure(1, weight=1)
        painel.grid_columnconfigure(0, weight=1)

        topo = tk.CTkFrame(painel, fg_color="transparent")
        topo.grid(row=0, column=0, sticky="ew", padx=20, pady=(17, 10))
        topo.grid_columnconfigure(0, weight=1)

        tk.CTkLabel(
            topo,
            text="Pré-visualização",
            font=("Arial", 17, "bold"),
            text_color=self.cores["titulo"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        tk.CTkLabel(
            topo,
            text="A imagem gerada aparecerá nesta área.",
            font=("Arial", 12),
            text_color=self.cores["secundario"],
            anchor="w",
        ).grid(row=1, column=0, sticky="w", pady=(3, 0))

        area_imagem = tk.CTkFrame(
            painel,
            fg_color=self.config["tema"],
            corner_radius=14,
            border_width=1,
            border_color=self.config["texto"],
        )
        area_imagem.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 14))
        area_imagem.grid_rowconfigure(0, weight=1)
        area_imagem.grid_columnconfigure(0, weight=1)

        self.label_imagem2 = tk.CTkLabel(
            area_imagem,
            text="Sua imagem aparecerá aqui\n\nClique em ‘Novo versículo’ para começar.",
            font=("Arial", 16),
            text_color=self.cores["secundario"],
            justify="center",
        )
        self.label_imagem2.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        botoes = tk.CTkFrame(painel, fg_color="transparent")
        botoes.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 18))
        botoes.grid_columnconfigure((0, 1, 2), weight=1, uniform="acoes")

        self.botao_salvar = tk.CTkButton(
            botoes,
            text="↓  Salvar imagem",
            height=44,
            corner_radius=12,
            fg_color=self.cores["destaque"],
            hover_color="orange",
            text_color=self.cores["texto_botao"],
            font=("Arial", 13, "bold"),
            command=self.salvar
        )
        self.botao_salvar.grid(row=0, column=0, sticky="ew", padx=(0, 5))

        self.botao_fonte = tk.CTkButton(
            botoes,
            text="Aa  Fonte",
            height=44,
            corner_radius=12,
            fg_color=self.cores["cartao_suave"],
            hover_color="orange",
            text_color=self.cores["texto"],
            border_width=1,
            border_color=self.cores["borda"],
            font=("Arial", 13, "bold"),
            command=self.abrir_seletor_fonte
        )
        self.botao_fonte.grid(row=0, column=1, sticky="ew", padx=5)

        self.botao_gerar = tk.CTkButton(
            botoes,
            text="↻  Novo versículo",
            command=self.gerar_outro_versiculo,
            height=44,
            corner_radius=12,
            fg_color=self.config["widgets"],
            hover_color="orange",
            text_color=self.cores["texto_botao"],
            font=("Arial", 13, "bold"),
        )
        self.botao_gerar.grid(row=0, column=2, sticky="ew", padx=(5, 0))

    def abrir_seletor_fonte(self):
        if not self.versiculo_atual or self.imagem_atual[0] is None:
            self.mostrar_mensagem("Gere um versículo antes de personalizar a imagem.")
            return

        if not self._imagem_fundo_atual:
            self.mostrar_mensagem("Essa imagem antiga não possui o fundo original registrado.")
            return

        if hasattr(self, "frame_seletor_fonte") and self.frame_seletor_fonte.winfo_exists():
            self.frame_seletor_fonte.place(relx=0.5, rely=0.5, anchor="center")
            self.frame_seletor_fonte.lift()
            return

        self.frame_seletor_fonte = tk.CTkFrame(
            self.painel_previa,
            width=430,
            height=520,
            corner_radius=20,
            fg_color=self.cores["fundo"],
            border_width=1,
            border_color=self.cores["borda"]
        )
        self.frame_seletor_fonte.place(relx=0.5, rely=0.5, anchor="center")
        self.frame_seletor_fonte.grid_columnconfigure((0, 1, 2), weight=1)
        self.frame_seletor_fonte.grid_rowconfigure(5, weight=1)
        self.frame_seletor_fonte.grid_propagate(False)

        topo_fonte = tk.CTkFrame(self.frame_seletor_fonte, fg_color="transparent")
        topo_fonte.grid(row=0, column=0, columnspan=3, sticky="ew", padx=18, pady=(14, 5))
        topo_fonte.grid_columnconfigure(0, weight=1)

        tk.CTkLabel(
            topo_fonte,
            text="Personalizar versículo",
            font=("Arial", 18, "bold"),
            text_color=self.cores["titulo"]
        ).grid(row=0, column=0, sticky="w")

        tk.CTkButton(
            topo_fonte,
            text="✕",
            width=30,
            height=30,
            corner_radius=8,
            fg_color="transparent",
            hover_color=self.cores["cartao_suave"],
            text_color=self.cores["texto"],
            command=self.frame_seletor_fonte.place_forget
        ).grid(row=0, column=1, sticky="e")

        tk.CTkLabel(
            self.frame_seletor_fonte,
            text="Cor da caligrafia",
            font=("Arial", 12, "bold"),
            text_color=self.cores["secundario"]
        ).grid(row=1, column=0, columnspan=3, padx=18, pady=(4, 7), sticky="w")

        opcoes_cores = [
            ("Amarelo", "#FFD700", "#201900"),
            ("Branco", "#FFFFFF", "#222222"),
            ("Preto", "#111111", "#FFFFFF")
        ]
        self._botoes_cores = []
        for coluna, (nome_cor, cor, cor_texto_botao) in enumerate(opcoes_cores):
            botao_cor = tk.CTkButton(
                self.frame_seletor_fonte,
                text=nome_cor,
                width=112,
                height=36,
                corner_radius=9,
                fg_color=cor,
                hover_color=cor,
                text_color=cor_texto_botao,
                border_width=2 if self.cor_texto_versiculo.upper() == cor.upper() else 1,
                border_color=self.cores["destaque"] if self.cor_texto_versiculo.upper() == cor.upper() else self.cores["borda"],
                font=("Arial", 12, "bold"),
                command=lambda c=cor: self.aplicar_cor_texto(c)
            )
            botao_cor.grid(row=2, column=coluna, padx=5, pady=(0, 12), sticky="ew")
            self._botoes_cores.append((botao_cor, cor))

        tk.CTkLabel(
            self.frame_seletor_fonte,
            text="Escolha a fonte",
            font=("Arial", 12, "bold"),
            text_color=self.cores["secundario"]
        ).grid(row=3, column=0, columnspan=3, padx=18, pady=(1, 5), sticky="w")

        tk.CTkLabel(
            self.frame_seletor_fonte,
            text="As fontes do Windows são verificadas automaticamente. Arquivos TTF/OTF em assets/fontes também aparecem aqui.",
            font=("Arial", 10),
            text_color=self.cores["secundario"],
            justify="left",
            wraplength=385
        ).grid(row=4, column=0, columnspan=3, padx=18, pady=(0, 7), sticky="w")

        lista_fontes = tk.CTkScrollableFrame(
            self.frame_seletor_fonte,
            fg_color="transparent",
            corner_radius=8
        )
        lista_fontes.grid(row=5, column=0, columnspan=3, sticky="nsew", padx=12, pady=(0, 12))
        lista_fontes.grid_columnconfigure((0, 1), weight=1)

        fontes_disponiveis = self._obter_fontes_disponiveis()
        self.fonte_escolhida = tk.StringVar(value=self.fonte_texto)

        for indice, familia in enumerate(fontes_disponiveis):
            linha = indice // 2
            coluna = indice % 2
            try:
                fonte_preview = (familia, 12)
            except Exception:
                fonte_preview = ("Arial", 12)

            tk.CTkButton(
                lista_fontes,
                text=familia,
                font=fonte_preview,
                fg_color=self.cores["cartao_suave"],
                text_color=self.cores["texto"],
                hover_color=self.cores["destaque"],
                width=175,
                height=40,
                border_width=1,
                border_color=self.cores["borda"],
                command=lambda fonte=familia: self.aplicar_fonte_escolhida(fonte)
            ).grid(row=linha, column=coluna, padx=5, pady=4, sticky="ew")

    def aplicar_cor_texto(self, cor):
        self.cor_texto_versiculo = cor
        if cor.upper() == "#111111":
            self.cor_sombra_versiculo = "#FFFFFF"
        else:
            self.cor_sombra_versiculo = "#17120A"

        for botao, cor_botao in getattr(self, "_botoes_cores", []):
            selecionada = cor_botao.upper() == cor.upper()
            botao.configure(
                border_width=2 if selecionada else 1,
                border_color=self.cores["destaque"] if selecionada else self.cores["borda"]
            )

        if self._preparar_dados_para_regenerar():
            self.gerar_versiculo()
            nome =  {"#FFFFFF": "branca","#FFD700": "amarela", "#111111": "preta"}.get(cor.upper(), cor)
            self.mostrar_mensagem(f"Caligrafia alterada para {nome}!")

    def aplicar_fonte_escolhida(self, fonte=None):
        if fonte is None:
            fonte = self.fonte_escolhida.get()

        self.fonte_escolhida.set(fonte)
        self.fonte_texto = fonte

        if self._preparar_dados_para_regenerar():
            self.frame_seletor_fonte.place_forget()
            self.gerar_versiculo()
            self.mostrar_mensagem(f"Fonte alterada para {fonte}!")

    def _construir_painel_historico(self, parent):
        self.painel_historico_frame = tk.CTkFrame(
            parent,
            fg_color=self.config["tema"],
            corner_radius=18,
            border_width=1,
            border_color=self.config["texto"],
            width=330,
        )
        self.painel_historico_frame.grid(row=0, column=1, sticky="nsew")
        self.painel_historico_frame.grid_propagate(False)
        self.painel_historico_frame.grid_rowconfigure(2, weight=1)
        self.painel_historico_frame.grid_columnconfigure(0, weight=1)
        
        self.painel_historico_frame.grid_remove()
        self.corpo.grid_columnconfigure(1, weight=0, minsize=0)

        topo = tk.CTkFrame(self.painel_historico_frame, fg_color="transparent")
        topo.grid(row=0, column=0, sticky="ew", padx=15, pady=(17, 12))
        topo.grid_columnconfigure(0, weight=1)

        tk.CTkLabel(
            topo,
            text="Histórico de imagens",
            font=("Arial", 16, "bold"),
            text_color=self.cores["titulo"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.label_contador = tk.CTkLabel(
            topo,
            text="0",
            width=32,
            height=25,
            corner_radius=10,
            fg_color=self.cores["cartao_suave"],
            text_color=self.cores["destaque"],
            font=("Arial", 12, "bold"),
        )
        self.label_contador.grid(row=0, column=1, sticky="e", padx=(8, 0))

        busca = tk.CTkFrame(self.painel_historico_frame, fg_color="transparent")
        busca.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))
        busca.grid_columnconfigure(0, weight=1)

        self.entrada_busca = tk.CTkEntry(
            busca,
            placeholder_text="Buscar imagens salvas...",
            height=38,
            corner_radius=10,
            fg_color=self.cores["cartao"],
            border_color=self.cores["borda"],
            text_color=self.cores["texto"],
            placeholder_text_color=self.cores["secundario"],
            font=("Arial", 12),
        )
        self.entrada_busca.grid(row=0, column=0, sticky="ew")
        self.entrada_busca.bind("<KeyRelease>", self._filtrar_historico)

        self.lista_historico = tk.CTkScrollableFrame(
            self.painel_historico_frame,
            fg_color=self.config["tema"],
            corner_radius=10
        )
        self.lista_historico.grid(row=2, column=0, sticky="nsew", padx=9, pady=(0, 12))
        self.lista_historico.grid_columnconfigure(0, weight=1)

    def carregar_versiculo(
        self,
        nome_livro=None,
        capitulo=None,
        numero_versiculo=None,
        texto_versiculo=None,
        imagem_fundo=None,
    ):
        self.dados_recebidos = [
            nome_livro,
            capitulo,
            numero_versiculo,
            texto_versiculo,
            imagem_fundo,
        ]
        self.gerar_versiculo()

    def _normalizar_versiculos_recebidos(self, numero, texto):
        versiculos = []

        if isinstance(texto, (set, frozenset)):
            texto = sorted(
                texto,
                key=lambda item: int(re.match(r"^\s*(\d+)", str(item)).group(1))
                if re.match(r"^\s*(\d+)", str(item)) else str(item)
            )

        if isinstance(texto, dict):
            if "texto" in texto or "numero" in texto:
                versiculos.append({
                    "numero": str(texto.get("numero", numero or "")),
                    "texto": str(texto.get("texto", "")),
                })
            else:
                versiculos.extend(
                    {"numero": str(n), "texto": str(t)}
                    for n, t in texto.items()
                )

        elif isinstance(numero, (list, tuple)) and isinstance(texto, (list, tuple)):
            for numero_item, texto_item in zip(numero, texto):
                versiculos.append({
                    "numero": str(numero_item),
                    "texto": str(texto_item),
                })

        elif isinstance(texto, (list, tuple)):
            for indice, item in enumerate(texto):
                if isinstance(item, dict):
                    numero_item = item.get("numero", item.get("versiculo", indice + 1))
                    texto_item = item.get("texto", item.get("conteudo", ""))
                elif isinstance(item, (list, tuple)) and len(item) >= 2:
                    numero_item, texto_item = item[0], item[1]
                elif isinstance(item, str):
                    correspondencia = re.match(r"^\s*(\d+)\s*[.):-]\s*(.*)$", item, re.DOTALL)
                    if correspondencia:
                        numero_item, texto_item = correspondencia.groups()
                    else:
                        numero_item, texto_item = indice + 1, item
                else:
                    continue

                versiculos.append({
                    "numero": str(numero_item),
                    "texto": str(texto_item),
                })

        elif isinstance(numero, (list, tuple)):
            for numero_item in numero:
                versiculos.append({
                    "numero": str(numero_item),
                    "texto": str(texto),
                })

        elif texto is not None:
            versiculos.append({
                "numero": str(numero if numero is not None else "1"),
                "texto": str(texto),
            })

        return [v for v in versiculos if v["texto"].strip()]

    def gerar_versiculo(self):
        try:
            livro_recebido, capitulo_recebido, numero_recebido, texto_recebido, imagem_recebida = self.dados_recebidos

            recebidos_validos = (
                livro_recebido is not None
                and capitulo_recebido is not None
                and texto_recebido is not None
            )

            if recebidos_validos:
                livro = livro_recebido
                capitulo = capitulo_recebido
                imagem_fundo = imagem_recebida
                versiculos = self._normalizar_versiculos_recebidos(
                    numero_recebido,
                    texto_recebido
                )

                if not versiculos:
                    raise ValueError("Nenhum versículo válido foi recebido.")
            else:
                todos_os_livros = ordem_biblica + novo_testamento
                livro = random.choice(todos_os_livros)

                nome_normalizado = unicodedata.normalize("NFD", livro.lower())
                nome_arquivo = "".join(
                    letra for letra in nome_normalizado
                    if unicodedata.category(letra) != "Mn"
                )

                caminho_json = self._resolver_caminho(nome_arquivo + ".json")
                if caminho_json is None:
                    raise FileNotFoundError(
                        f"Arquivo bíblico não encontrado: {nome_arquivo}.json"
                    )

                with open(caminho_json, "r", encoding="utf-8") as arquivo:
                    dados = json.load(arquivo)

                indice_capitulo = random.randint(0, len(dados) - 1)
                capitulo_sorteado = list(dados[indice_capitulo].values())[0]
                numero_sorteado = random.choice(list(capitulo_sorteado.keys()))
                texto_sorteado = capitulo_sorteado[numero_sorteado]

                capitulo = indice_capitulo + 1
                imagem_fundo = None
                versiculos = [{
                    "numero": str(numero_sorteado),
                    "texto": str(texto_sorteado)
                }]

            versiculos = sorted(
                versiculos,
                key=lambda item: int(item["numero"])
                if str(item["numero"]).isdigit()
                else str(item["numero"])
            )

            numeros = [str(item["numero"]) for item in versiculos]
            textos = [str(item["texto"]) for item in versiculos]
            numero = "- ".join(numeros)
            texto_completo = " ".join(textos)

            multiplos = len(versiculos) > 1
            if multiplos:
                paragrafos = [
                    f'{item["numero"]}. {item["texto"]}'
                    for item in versiculos
                ]
            else:
                paragrafos = [versiculos[0]["texto"]]

            self.versiculo_atual = {
                "livro": str(livro),
                "capitulo": str(capitulo),
                "numero": numero,
                "texto": texto_completo,
                "versiculos": versiculos
            }

            imagens_janela3 = [
                
                "cruz.png", "montanha.png", "predio.png", "jesus.jpeg",
                "biblia_aberta.png", "cruz2.jpg", "coroa.png", "ovelha.png",
                "pastor2.png", "transfig.jpg", "jesus_orando.png",
                "jesus_deserto.jpg", "cruz3.png", "cavaleiro.jpg", "ajoelhado.png"


            ]

            imagens_validas = [
                caminho
                for caminho in (
                    self._resolver_caminho(img) for img in imagens_janela3
                )
                if caminho
            ]

            caminho_fundo = (
                self._resolver_caminho(imagem_fundo)
                if imagem_fundo else None
            )

            if caminho_fundo:
                self._imagem_fundo_atual = caminho_fundo
                imagem = Image.open(caminho_fundo).convert("RGBA")
            elif imagens_validas:
                self._imagem_fundo_atual = random.choice(imagens_validas)
                imagem = Image.open(self._imagem_fundo_atual).convert("RGBA")
            else:
                self.imagem_atual = [None, None]
                self.label_imagem2.configure(
                    image=None,
                    text="Nenhuma imagem de fundo foi encontrada.\\nVerifique os arquivos de imagem do projeto.",
                    cursor=""
                )
                return

            largura_imagem = 1080
            altura_imagem = 1080
            imagem = ImageOps.fit(
                imagem,
                (largura_imagem, altura_imagem),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5)
            )

            draw = ImageDraw.Draw(imagem)
            camada_sombra = Image.new("RGBA", imagem.size, (0, 0, 0, 0))
            draw_sombra = ImageDraw.Draw(camada_sombra)
            posicoes_texto = []

            largura_maxima = 900
            altura_disponivel = 790
            fonte = None
            blocos_linhas = []
            altura_linha = 0
            espacamento_paragrafo = 18

            for tamanho in (52, 48, 44, 40, 36, 32, 28, 24, 20, 18):
                fonte_teste = self._carregar_fonte(tamanho)
                blocos_teste = [
                    self._quebrar_texto(
                        draw,
                        paragrafo,
                        fonte_teste,
                        largura_maxima
                    )
                    for paragrafo in paragrafos
                ]

                altura_linha_teste = tamanho + 12
                quantidade_linhas = sum(len(bloco) for bloco in blocos_teste)
                altura_total_teste = (
                    quantidade_linhas * altura_linha_teste
                    + max(0, len(blocos_teste) - 1) * espacamento_paragrafo
                )

                fonte = fonte_teste
                blocos_linhas = blocos_teste
                altura_linha = altura_linha_teste

                if altura_total_teste <= altura_disponivel:
                    break

            fonte_referencia = self._carregar_fonte(30, negrito=True)
            altura_texto = (
                sum(len(bloco) for bloco in blocos_linhas) * altura_linha
                + max(0, len(blocos_linhas) - 1) * espacamento_paragrafo
            )
            altura_referencia = 44
            altura_total = altura_texto + altura_referencia + 24
            y = max(55, (altura_imagem - altura_total) // 2)

            for indice_bloco, bloco in enumerate(blocos_linhas):
                for linha in bloco:
                    caixa = draw.textbbox((0, 0), linha, font=fonte)
                    largura_texto = caixa[2] - caixa[0]
                    x = (largura_imagem - largura_texto) // 2

                    dx, dy = self.deslocamento_sombra
                    draw_sombra.text(
                        (x + dx, y + dy),
                        linha,
                        font=fonte,
                        fill=self._cor_com_alpha(self.cor_sombra_versiculo, self.opacidade_sombra)
                    )
                    posicoes_texto.append((x, y, linha, fonte))
                    y += altura_linha

                if indice_bloco < len(blocos_linhas) - 1:
                    y += espacamento_paragrafo

            referencia = f"- {livro} {capitulo}:{numero}"
            caixa = draw.textbbox((0, 0), referencia, font=fonte_referencia)
            largura_referencia = caixa[2] - caixa[0]
            x = (largura_imagem - largura_referencia) // 2

            dx, dy = self.deslocamento_sombra
            draw_sombra.text(
                (x + dx, y + dy),
                referencia,
                font=fonte_referencia,
                fill=self._cor_com_alpha(self.cor_sombra_versiculo, self.opacidade_sombra)
            )

            camada_sombra = camada_sombra.filter(
                ImageFilter.GaussianBlur(self.desfoque_sombra)
            )
            imagem = Image.alpha_composite(imagem.convert("RGBA"), camada_sombra)
            draw = ImageDraw.Draw(imagem)

            for x_linha, y_linha, linha, fonte_linha in posicoes_texto:
                draw.text(
                    (x_linha, y_linha),
                    linha,
                    font=fonte_linha,
                    fill=self.cor_texto_versiculo
                )

            draw.text(
                (x, y),
                referencia,
                font=fonte_referencia,
                fill=self.cor_texto_versiculo
            )

            caminho_logo = self._resolver_caminho("cordeiro.png")
            if caminho_logo:
                logo = Image.open(caminho_logo).convert("RGBA")
                nova_altura = 42
                nova_largura = int(logo.width * (nova_altura / logo.height))
                logo = logo.resize(
                    (nova_largura, nova_altura),
                    Image.Resampling.LANCZOS
                )

                fonte_marca = self._carregar_fonte(24, negrito=True)
                texto_marca = "Bibliou"
                caixa_marca = draw.textbbox(
                    (0, 0),
                    texto_marca,
                    font=fonte_marca
                )
                largura_marca = caixa_marca[2] - caixa_marca[0]
                espaco = 8
                largura_total = nova_largura + espaco + largura_marca
                margem_marca = 30
                x_inicio = largura_imagem - largura_total - margem_marca
                y_pos = altura_imagem - nova_altura - margem_marca

                imagem.paste(logo, (x_inicio, y_pos), logo)
                x_texto = x_inicio + nova_largura + espaco
                y_texto = y_pos + 6

                draw.text(
                    (x_texto + 2, y_texto + 2),
                    texto_marca,
                    font=fonte_marca,
                    fill="black"
                )
                draw.text(
                    (x_texto, y_texto),
                    texto_marca,
                    font=fonte_marca,
                    fill=self.cor_texto_versiculo
                )

            self.imagem_atual[0] = imagem.convert("RGB")
            self._exibir_imagem(self.imagem_atual[0])

        except Exception as erro:
            self.imagem_atual = [None, None]
            self.label_imagem2.configure(
                image=None,
                text="Não foi possível gerar o versículo.\\nConfira os arquivos e tente novamente.",
                cursor=""
            )
            print("Erro ao gerar versículo:", erro)

    def _quebrar_texto(self, draw, texto, fonte, largura_maxima):
        palavras = texto.split()
        linhas = []
        linha_atual = ""

        for palavra in palavras:
            teste = f"{linha_atual} {palavra}" if linha_atual else palavra
            largura = draw.textbbox((0, 0), teste, font=fonte)[2]
            if largura <= largura_maxima:
                linha_atual = teste
            else:
                if linha_atual:
                    linhas.append(linha_atual)
                linha_atual = palavra

        if linha_atual:
            linhas.append(linha_atual)
        return linhas

    def _exibir_imagem(self, imagem):
        imagem_rgb = imagem.convert("RGB")
        exibicao = imagem_rgb.copy()
        exibicao.thumbnail((550, 550 ), Image.Resampling.LANCZOS)
        imagem_tk = tk.CTkImage(
            light_image=exibicao,
            dark_image=exibicao,
            size=exibicao.size,
        )
        self.imagem_atual[0] = imagem_rgb
        self.imagem_atual[1] = imagem_tk
        self.label_imagem2.configure(image=imagem_tk, text="", cursor="hand2")
        self.label_imagem2.bind(
            "<Button-1>",
            lambda evento: self.abrir_imagem_tela_cheia()
        )

    def abrir_imagem_tela_cheia(self):
        if self.imagem_atual[0] is None:
            return

        self.frame_tela_cheia.place(
            relx=0,
            rely=0,
            relwidth=1,
            relheight=1
        )
        self.frame_tela_cheia.lift()
        self.frame_tela_cheia.focus_set()
        self._redimensionar_imagem_tela_cheia()

    def _redimensionar_imagem_tela_cheia(self, evento=None):
        if self.imagem_atual[0] is None:
            return

        largura = self.label_imagem_tela_cheia.winfo_width()
        altura = self.label_imagem_tela_cheia.winfo_height()

        if largura <= 1 or altura <= 1:
            return

        imagem = self.imagem_atual[0].copy()
        imagem.thumbnail((largura, altura), Image.Resampling.LANCZOS)

        self._img_tk_tela_cheia = tk.CTkImage(
            light_image=imagem,
            dark_image=imagem,
            size=imagem.size
        )
        self.label_imagem_tela_cheia.configure(image=self._img_tk_tela_cheia)

    def fechar_imagem_tela_cheia(self):
        self.frame_tela_cheia.place_forget()
        self._img_tk_tela_cheia = None

    def gerar_outro_versiculo(self):
        self.dados_recebidos = [None, None, None, None, None]
        self.gerar_versiculo()

    def salvar(self):
        if self.imagem_atual[0] is None:
            self.mostrar_mensagem("Gere um versículo antes de salvar.")
            return

        try:
            os.makedirs(self.pasta_historico, exist_ok=True)
            dados = self.versiculo_atual or {}
            if dados:
                livro = self._normalizar_nome_arquivo(dados.get("livro", "versiculo"))
                capitulo = self._normalizar_nome_arquivo(dados.get("capitulo", ""))
                numero = self._normalizar_nome_arquivo(dados.get("numero", ""))
                raiz = f"versiculo_{livro}_{capitulo}_{numero}".strip("_")
            else:
                raiz = "imagem_bibliou"

            nome_arquivo = f"{raiz}.jpg"
            contador = 2
            while os.path.exists(os.path.join(self.pasta_historico, nome_arquivo)):
                nome_arquivo = f"{raiz}_{contador}.jpg"
                contador += 1

            caminho = os.path.join(self.pasta_historico, nome_arquivo)
            imagem_exportacao = ImageOps.fit(
                self.imagem_atual[0].convert("RGB"),
                (1080, 1080),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5)
            )
            imagem_exportacao.save(caminho, "JPEG", quality=95, optimize=True)

            if dados:
                caminho_metadados = os.path.splitext(caminho)[0] + ".json"
                dados_salvos = dict(dados)
                dados_salvos["imagem_fundo"] = self._imagem_fundo_atual
                dados_salvos["fonte_texto"] = self.fonte_texto
                dados_salvos["cor_texto_versiculo"] = self.cor_texto_versiculo
                dados_salvos["cor_sombra_versiculo"] = self.cor_sombra_versiculo
                with open(caminho_metadados, "w", encoding="utf-8") as arquivo:
                    json.dump(dados_salvos, arquivo, ensure_ascii=False, indent=2)

            self.atualizar_historico()
            self.mostrar_mensagem("Imagem salva no histórico!")
        except Exception as erro:
            print("Erro ao salvar imagem:", erro)
            self.mostrar_mensagem("Não foi possível salvar a imagem.")
            
    def _normalizar_nome_arquivo(self, texto):
        texto = unicodedata.normalize("NFD", str(texto).lower())
        texto = "".join(letra for letra in texto if unicodedata.category(letra) != "Mn")
        texto = re.sub(r"[^a-z0-9]+", "_", texto).strip("_")
        return texto or "imagem"

    def _listar_arquivos_historico(self):
        encontrados = {}
        extensoes = {".jpg", ".jpeg", ".png", ".webp"}
        pastas = [self.pasta_historico, self.diretorio_base, os.getcwd()]

        for pasta in pastas:
            pasta = os.path.abspath(pasta)
            if not os.path.isdir(pasta):
                continue
            try:
                nomes = os.listdir(pasta)
            except OSError:
                continue

            for nome in nomes:
                caminho = os.path.abspath(os.path.join(pasta, nome))
                extensao = os.path.splitext(nome)[1].lower()
                if not os.path.isfile(caminho) or extensao not in extensoes:
                    continue

                esta_na_pasta_historico = pasta == os.path.abspath(self.pasta_historico)
                e_arquivo_antigo = nome.lower().startswith("versiculo_")
                if esta_na_pasta_historico or e_arquivo_antigo:
                    encontrados[caminho] = caminho

        return sorted(
            encontrados.values(),
            key=lambda caminho: os.path.getmtime(caminho),
            reverse=True,
        )

    def _filtrar_historico(self, evento=None):
        self.atualizar_historico()

    def atualizar_historico(self):
        if not hasattr(self, "lista_historico"):
            return

        for widget in self.lista_historico.winfo_children():
            widget.destroy()
        self._miniaturas = {}

        arquivos = self._listar_arquivos_historico()
        if hasattr(self, "label_contador"):
            self.label_contador.configure(text=str(len(arquivos)))

        consulta = ""
        if hasattr(self, "entrada_busca"):
            consulta = self._normalizar_busca(self.entrada_busca.get().strip())

        filtrados = []
        for caminho in arquivos:
            titulo = self._titulo_historico(caminho)
            data = datetime.fromtimestamp(os.path.getmtime(caminho)).strftime("%d/%m/%Y • %H:%M")
            texto_busca = self._normalizar_busca(f"{titulo} {os.path.basename(caminho)} {data}")
            if not consulta or consulta in texto_busca:
                filtrados.append((caminho, titulo, data))

        if not filtrados:
            mensagem = "Nenhuma imagem encontrada." if consulta else "Nenhuma imagem salva ainda.\nSuas imagens aparecerão aqui."
            tk.CTkLabel(
                self.lista_historico,
                text=mensagem,
                font=("Arial", 12),
                text_color=self.cores["secundario"],
                justify="center",
            ).grid(row=0, column=0, sticky="ew", padx=8, pady=25)
            return

        
        for indice, (caminho, titulo, data) in enumerate(filtrados):
            item = tk.CTkFrame(
                self.lista_historico,
                fg_color=self.cores["cartao_suave"],
                corner_radius=12,
                border_width=1,
                border_color=self.cores["borda"],
                height=100
            )
            item.grid(row=indice, column=0, sticky="ew", padx=2, pady=3)
            item.grid_propagate(False)

            item.grid_columnconfigure(1, weight=1)

            try:
                with Image.open(caminho) as origem:
                    miniatura = origem.convert("RGB")
                    miniatura.thumbnail((85, 70), Image.Resampling.LANCZOS)

                imagem_miniatura = tk.CTkImage(
                    light_image=miniatura,
                    dark_image=miniatura,
                    size=miniatura.size,
                )
                self._miniaturas[caminho] = imagem_miniatura

            except Exception:
                continue

            botao_miniatura = tk.CTkButton(
                item,
                text="",
                image=imagem_miniatura,
                command=lambda arquivo=caminho: self.abrir_imagem_historico(arquivo),
                width=85,
                height=70,
                corner_radius=8,
                fg_color="transparent",
                hover_color="orange",
            )
            botao_miniatura.grid(
                row=0, column=0, rowspan=2,
                padx=(8, 10), pady=8
            )

            tk.CTkLabel(
                item,
                text=titulo,
                font=("Arial", 11, "bold"),
                text_color=self.cores["texto"],
                anchor="w",
                justify="left",
                wraplength=180,
            ).grid(
                row=0, column=1,
                sticky="sew",
                padx=(0, 8), pady=(8, 0)
            )

            tk.CTkLabel(
                item,
                text=data,
                font=("Arial", 10),
                text_color=self.cores["secundario"],
                anchor="w",
            ).grid(
                row=1, column=1,
                sticky="new",
                padx=(0, 8), pady=(2, 8)
            )

            botoes = tk.CTkFrame(
                item,
                fg_color="transparent"
            )
            botoes.grid(
                row=0, column=2, rowspan=2,
                padx=(2, 8), pady=8
            )

            botoes.grid_columnconfigure(0, weight=1)

            tk.CTkButton(
                botoes,
                text="Abrir",
                command=lambda arquivo=caminho: self.abrir_imagem_historico(arquivo),
                width=65,
                height=30,
                corner_radius=8,
                fg_color=self.cores["destaque"],
                hover_color="orange",
                text_color=self.cores["texto_botao"],
                font=("Arial", 11, "bold"),
            ).grid(row=0, column=0, pady=(0, 5))

            def excluir(caminho):
                try:
                    if os.path.exists(caminho):
                        os.remove(caminho)

                    caminho_metadados = os.path.splitext(caminho)[0] + ".json"

                    if os.path.exists(caminho_metadados):
                        os.remove(caminho_metadados)

                    self.atualizar_historico()
                    self.mostrar_mensagem("Imagem excluída com sucesso!")

                except Exception as erro:
                    print("Erro ao excluir imagem:", erro)
                    self.mostrar_mensagem("Não foi possível excluir a imagem.")

            tk.CTkButton(
                botoes,
                text="🗑️",
                width=65,
                height=30,
                fg_color="transparent",
                hover_color="orange",
                text_color=self.config["texto"],
                font=("Arial", 16),
                corner_radius=6,
                command=lambda c=caminho: excluir(c)
            ).grid(row=1, column=0)
   

    def _normalizar_busca(self, texto):
        texto = unicodedata.normalize("NFD", str(texto).lower())
        return "".join(letra for letra in texto if unicodedata.category(letra) != "Mn")

    def _titulo_historico(self, caminho):
        caminho_metadados = os.path.splitext(caminho)[0] + ".json"
        if os.path.isfile(caminho_metadados):
            try:
                with open(caminho_metadados, "r", encoding="utf-8") as arquivo:
                    dados = json.load(arquivo)
                livro = dados.get("livro", "Versículo")
                capitulo = dados.get("capitulo", "")
                numero = dados.get("numero", "")
                if capitulo and numero:
                    return f"{livro} {capitulo}:{numero}"
                return str(livro)
            except (OSError, json.JSONDecodeError):
                pass

        nome = os.path.splitext(os.path.basename(caminho))[0]
        nome = re.sub(r"^versiculo_", "", nome, flags=re.IGNORECASE)
        nome = nome.replace("_", " ").strip()
        return nome.title() if nome else "Imagem salva"

    def _ler_metadados(self, caminho):
        caminho_metadados = os.path.splitext(caminho)[0] + ".json"
        if not os.path.isfile(caminho_metadados):
            return None
        try:
            with open(caminho_metadados, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
            return dados if isinstance(dados, dict) else None
        except (OSError, json.JSONDecodeError):
            return None

    def abrir_imagem_historico(self, caminho):
        try:
            with Image.open(caminho) as imagem:
                imagem_carregada = imagem.convert("RGB")
            self.versiculo_atual = self._ler_metadados(caminho)
            if self.versiculo_atual:
                self._imagem_fundo_atual = self.versiculo_atual.get("imagem_fundo")
                self.fonte_texto = self.versiculo_atual.get("fonte_texto", "Arial")
                self.cor_texto_versiculo = self.versiculo_atual.get("cor_texto_versiculo", "#FFD700")
                self.cor_sombra_versiculo = self.versiculo_atual.get("cor_sombra_versiculo", "#17120A")
            else:
                self._imagem_fundo_atual = None
                self.fonte_texto = "Arial"
                self.cor_texto_versiculo = "#FFD700"
                self.cor_sombra_versiculo = "#17120A"
            self._exibir_imagem(imagem_carregada)
            self.mostrar_mensagem("Imagem aberta no painel de pré-visualização.")
        except Exception as erro:
            print("Erro ao abrir imagem do histórico:", erro)
            self.mostrar_mensagem("Não foi possível abrir essa imagem.")

    def mostrar_mensagem(self, texto):
        if self._aviso_atual is not None:
            try:
                self._aviso_atual.destroy()
            except tk.TclError:
                pass

        aviso = tk.CTkLabel(
            self,
            text=texto,
            font=("Arial", 13, "bold"),
            fg_color='#A8C58D',
            text_color=self.cores["texto_botao"],
            corner_radius=12,
            padx=22,
            pady=10,
        )
        aviso.place(relx=0.5, rely=0.96, anchor="s")
        self._aviso_atual = aviso
        aviso.after(2300, lambda: self._remover_aviso(aviso))

    def _remover_aviso(self, aviso):
        try:
            aviso.destroy()
        except tk.TclError:
            pass
        if self._aviso_atual is aviso:
            self._aviso_atual = None