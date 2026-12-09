import customtkinter as tk
import os
import json
import sys
import subprocess
from PIL import Image, ImageTk
from janela1 import Janela1Frame
from janela2 import Janela2Frame
from janela3 import Janela3Frame

if os.path.exists("config.json"):
    with open("config.json", "r", encoding="utf-8") as arquivo:
        config = json.load(arquivo)
else:
    config = {
        "tema": "#050505",
        "texto": "#F5F5F5",
        "texto botoes": "#080808",
        "remove botoes": "#F5F5F5",
        "titulo": "#FFD21C",
        "widgets": "#E7C21C",
        "cor do texto": "#FFD21C",
        "cor menu": "#15151B",
        "fonte": "#F5F5F5",
        "fonte da anotacao": "lightblue"
    }

    with open("config.json", "w", encoding="utf-8") as arquivo:
        json.dump(config, arquivo, indent=4, ensure_ascii=False)
        
tk.set_appearance_mode("dark")

janela = tk.CTk()
janela.title("Bibliou")
janela.geometry("1000x650")
janela.minsize(1000, 650)
janela.configure(fg_color=config["tema"])

janela.after(200, lambda: janela.state("zoomed"))

FUNDO = config["tema"]
BRANCO = config["texto"]
DOURADO = config["titulo"]
DOURADO_FRACO = config["widgets"]
BOTAO = config["tema"]
BORDA = config["remove botoes"]
CINZA = config["fonte"]

fundo_original = None
fundo_ctk = None
fundo_path = "fundo_bibliou.jpg"

if os.path.exists(fundo_path):
    try:
        fundo_original = Image.open(fundo_path).convert("RGB")
    except Exception:
        fundo_original = None

fundo = tk.CTkLabel(janela, text="", fg_color=config["tema"])
fundo.place(relx=0, rely=0, relwidth=1, relheight=1)

def atualizar_fundo(event=None):
    global fundo_ctk
    largura = janela.winfo_width()
    altura = janela.winfo_height()

    if largura <= 1 or altura <= 1:
        return

    if fundo_original is None:
        fundo.configure(image=None, fg_color=config["tema"])
        return

    imagem = fundo_original.copy()
    proporcao = max(largura / imagem.width, altura / imagem.height)
    novo_tamanho = (max(1, int(imagem.width * proporcao)), max(1, int(imagem.height * proporcao)))
    imagem = imagem.resize(novo_tamanho, Image.Resampling.LANCZOS)

    esquerda = max(0, (imagem.width - largura) // 2)
    topo = max(0, (imagem.height - altura) // 2)
    imagem = imagem.crop((esquerda, topo, esquerda + largura, topo + altura))

    overlay = Image.new("RGBA", imagem.size, (0, 0, 0, 105))
    imagem = Image.alpha_composite(imagem.convert("RGBA"), overlay).convert("RGB")

    fundo_ctk = tk.CTkImage(light_image=imagem, dark_image=imagem, size=(largura, altura))
    fundo.configure(image=fundo_ctk, fg_color=config["tema"])

container = tk.CTkFrame(janela, fg_color="transparent")
container.place(relx=0, rely=0, relwidth=1, relheight=1)

frame_inicio = tk.CTkFrame(container, fg_color="transparent")

def mudar_layout():
    layout_branco = {
        "tema": "white",
        "texto": "black",
        "texto botoes": 'white',
        'remove botoes': 'black',
        "titulo": "black",
        "widgets": "black",
        "cor do texto": "red",
        'cor menu': 'black',
        'fonte': 'white',
        'fonte da anotacao': 'green'
    }
    with open('config.json', 'w', encoding='utf-8') as cfg:
        json.dump(layout_branco, cfg, ensure_ascii=False, indent=4)
    mostrar_mensagem('Aguarde..')

def voltar_modo_escuro():
    layout_preto = {
        'cor do texto': 'yellow',
        'tema': 'black',
        'texto': 'white',
        'titulo': 'yellow',
        'widgets': '#E7C21C',
        'texto botoes': 'black',
        'remove botoes': 'white',
        'cor menu': 'green',
        'fonte': 'white',
        'fonte da anotacao': 'lightblue',
    }
    with open('config.json', 'w', encoding='utf-8') as arquivo:
        json.dump(layout_preto, arquivo, ensure_ascii=False, indent=4)
    mostrar_mensagem('Aguarde...')

def mostrar_mensagem(texto):
    aviso = tk.CTkLabel(janela, font=('Arial', 20), text=texto, fg_color="#69DB7C", text_color='black', padx=40, corner_radius=30)
    aviso.place(relx=0.5, rely=0.9, anchor="center")
    aviso.after(2000, iniciar)

def iniciar():
    janela.destroy()
    subprocess.Popen([sys.executable] + sys.argv)

def botão_menu(choice):
    if choice == 'Mudar aparência':
        mudar_layout()
    elif choice == 'Voltar a cor padrão':
        voltar_modo_escuro()

def configura():
    botao_menu = tk.CTkFrame(janela, width=200, height=200, fg_color=config['tema'])
    botao_menu.place(x=28, y=22)

    palavras = ['Mudar aparência', 'Voltar a cor padrão']
    for buttons in palavras:
        botooes = tk.CTkButton(
            botao_menu,
            text=buttons,
            fg_color=config['widgets'],
            hover_color='orange',
            text_color=config['texto botoes'],
            command=lambda escolha=buttons: (botao_menu.destroy(), botão_menu(escolha))
        )
        botooes.pack(pady=10)

botao_config = tk.CTkButton(
    frame_inicio,
    text="⚙",
    fg_color="transparent",
    hover_color='orange',
    text_color=BRANCO,
    font=("Arial", 27),
    corner_radius=20,
    command=configura
)
botao_config.place(x=28, y=22)

cordeiro_original = None
cordeiro_ctk = None
cordeiro_path = "cordeiro.png"

if os.path.exists(cordeiro_path):
    try:
        cordeiro_original = Image.open(cordeiro_path).convert("RGBA")
    except Exception:
        cordeiro_original = None

conteudo = tk.CTkFrame(frame_inicio, fg_color="transparent")
conteudo.place(relx=0.5, rely=0.52, anchor="center")

frame_titulo = tk.CTkFrame(
    conteudo,
    width=570,
    height=190,
    fg_color=config["tema"],
    border_width=1,
    border_color=config["remove botoes"],
    corner_radius=20
)
frame_titulo.pack(pady=(0, 8))
frame_titulo.pack_propagate(False)

label_cordeiro = tk.CTkLabel(frame_titulo, text="", fg_color="transparent")
label_cordeiro.pack(side="left", padx=(20, 5), pady=15)

def apresentacao():
    apresentacao2 = tk.CTkScrollableFrame(janela, fg_color=config['tema'], width=800, height=600)
    bubu = tk.CTkButton(apresentacao2, text="Sair", command=apresentacao2.destroy)
    bubu.pack(side="top", pady=10)
    apresentacao2.place(relx=0.5, rely=0.5, anchor="center")

def atualizar_cordeiro():
    global cordeiro_ctk
    if cordeiro_original is None:
        label_cordeiro.configure(image=None)
        return

    tamanho = max(70, min(125, int(frame_titulo.winfo_width() * 0.22)))
    cordeiro_ctk = tk.CTkImage(light_image=cordeiro_original, dark_image=cordeiro_original, size=(tamanho, tamanho))
    label_cordeiro.configure(image=cordeiro_ctk)

frame_texto_titulo = tk.CTkFrame(frame_titulo, fg_color="transparent")
frame_texto_titulo.pack(side="left", fill="both", expand=True, padx=(0, 18))
frame_texto_titulo.bind("<Enter>", lambda e: frame_texto_titulo.configure(fg_color="orange"))
frame_texto_titulo.bind("<Leave>", lambda e: frame_texto_titulo.configure(fg_color=config['tema']))
frame_texto_titulo.bind("<Button-1>", lambda event: apresentacao())

icone_livro = tk.CTkLabel(frame_texto_titulo, text="✟", font=("Georgia", 20), text_color=DOURADO)
icone_livro.pack(pady=6, padx=3)

titulo = tk.CTkLabel(frame_texto_titulo, text="BIBLIOU", font=("Georgia", 48, "bold"), text_color=DOURADO)
titulo.pack()

versiculo = tk.CTkLabel(
    conteudo,
    text='Examinais as Escrituras, pois nelas cuidareis de ter a vida eterna, porque de mim elas testificam.',
    font=("Georgia", 18, "italic"),
    text_color=BRANCO,
    justify="center"
)
versiculo.pack()

referencia = tk.CTkLabel(conteudo, text="João 5:39", font=("Georgia", 15), text_color=CINZA)
referencia.pack(pady=(7, 20))

def ocultar_frame(frame):
    try:
        if frame.winfo_exists():
            frame.pack_forget()
    except tk.TclError:
        pass


def trocar_tela(nome_tela, **kwargs):
    global janela3_frame

    for frame in (frame_inicio, janela1_frame, janela2_frame, janela3_frame):
        ocultar_frame(frame)

    if nome_tela == "inicio":
        frame_inicio.pack(fill="both", expand=True)

    elif nome_tela == "janela1":
        janela1_frame.atualizar_config(config)
        janela1_frame.pack(fill="both", expand=True)

        if "livro" in kwargs:
            janela1_frame.abrir_livro(kwargs["livro"])
        else:
            janela1_frame.mostrar_selecao()

    elif nome_tela == "janela2":
        janela2_frame.atualizar_config(config)
        janela2_frame.carregar_anotacoes()
        janela2_frame.pack(fill="both", expand=True)

    elif nome_tela == "janela3":
        try:
            existe = janela3_frame.winfo_exists()
        except tk.TclError:
            existe = False

        if not existe:
            janela3_frame = Janela3Frame(
                container,
                config,
                lambda tela, **kw: trocar_tela(tela, **kw)
            )

        janela3_frame.atualizar_config(config)

        janela3_frame.carregar_versiculo(
            nome_livro=kwargs.get("nome_livro"),
            capitulo=kwargs.get("capitulo"),
            numero_versiculo=kwargs.get("numero_versiculo"),
            texto_versiculo=kwargs.get("texto_versiculo"),
            imagem_fundo=kwargs.get("imagem_fundo")
        )

        janela3_frame.pack(fill="both", expand=True)
janela1_frame = Janela1Frame(container, config, lambda tela, **kw: trocar_tela(tela, **kw))
janela2_frame = Janela2Frame(container, config, lambda tela, **kw: trocar_tela(tela, **kw))
janela3_frame = Janela3Frame(container, config, lambda tela, **kw: trocar_tela(tela, **kw))

def criar_botao(texto, icone, comando, destaque=True):
    largura = 500
    altura = 58

    frame_botao = tk.CTkFrame(
        conteudo,
        width=largura,
        height=altura,
        fg_color=DOURADO_FRACO if destaque else BOTAO,
        border_width=1,
        border_color=DOURADO_FRACO if destaque else BORDA,
        corner_radius=14
    )
    frame_botao.pack(pady=5)
    frame_botao.pack_propagate(False)

    cor_texto = config["tema"] if destaque else config["remove botoes"]
    cor_icone = config["tema"] if destaque else config["remove botoes"]

    label_icone = tk.CTkLabel(frame_botao, text=icone, width=55, font=("Arial", 25, 'bold'), text_color=cor_icone)
    label_icone.pack(side="left", padx=(12, 0))

    label_texto = tk.CTkLabel(frame_botao, text=texto, font=("Arial", 18, "bold" if destaque else "normal"), text_color=cor_texto, anchor="w")
    label_texto.pack(side="left", fill="x", expand=True)

    label_seta = tk.CTkLabel(frame_botao, text="›", width=35, font=("Arial", 30), text_color=cor_texto)
    label_seta.pack(side="right", padx=(0, 15))

    for widget in (frame_botao, label_icone, label_texto, label_seta):
        widget.bind("<Button-1>", lambda event: comando())
        widget.bind("<Enter>", lambda event: frame_botao.configure(fg_color=config["widgets"] if destaque else 'orange'))
        widget.bind("<Leave>", lambda event: frame_botao.configure(fg_color=DOURADO_FRACO if destaque else FUNDO))

    return frame_botao

btn_biblia = criar_botao("Bíblia Sagrada", "📖", lambda: trocar_tela("janela1"), destaque=True)
btn_anotacoes = criar_botao("Minhas anotações", "✎", lambda: trocar_tela("janela2"), destaque=False)
btn_versiculo = criar_botao("Versículo aleatório", "⚄", lambda: trocar_tela("janela3"), destaque=False)

elementos_navegaveis = [
    {"widget": botao_config, "acao": configura, "tipo": "ctk_button"},
    {"widget": btn_biblia, "acao": lambda: trocar_tela("janela1"), "tipo": "frame", "destaque": True},
    {"widget": btn_anotacoes, "acao": lambda: trocar_tela("janela2"), "tipo": "frame", "destaque": False},
    {"widget": btn_versiculo, "acao": lambda: trocar_tela("janela3"), "tipo": "frame", "destaque": False}
]

indice_foco = 1

def atualizar_destaque():
    for i, item in enumerate(elementos_navegaveis):
        widget = item["widget"]
        if i == indice_foco:
            widget.configure(fg_color="orange")
        else:
            if item["tipo"] == "frame":
                cor_padrao = DOURADO_FRACO if item["destaque"] else FUNDO
                widget.configure(fg_color=cor_padrao)
            else:
                widget.configure(fg_color="transparent")

def focar_proximo(event=None):
    global indice_foco
    indice_foco = (indice_foco + 1) % len(elementos_navegaveis)
    atualizar_destaque()
    return "break"

def focar_anterior(event=None):
    global indice_foco
    indice_foco = (indice_foco - 1) % len(elementos_navegaveis)
    atualizar_destaque()
    return "break"

def executar_selecionado(event=None):
    elementos_navegaveis[indice_foco]["acao"]()
    return "break"

janela.bind("<Right>", focar_proximo)
janela.bind("<Down>", focar_proximo)
janela.bind("<Left>", focar_anterior)
janela.bind("<Up>", focar_anterior)
janela.bind("<Return>", executar_selecionado)

atualizar_destaque()

resize_job = None

def atualizar_tamanho(event=None):
    global resize_job
    if resize_job is not None:
        janela.after_cancel(resize_job)
    resize_job = janela.after(30, aplicar_tamanho)

def aplicar_tamanho():
    global resize_job
    resize_job = None

    largura = janela.winfo_width()
    altura = janela.winfo_height()

    if largura <= 1 or altura <= 1:
        return

    fator = min(largura / 1366, altura / 768)
    titulo.configure(font=("Georgia", max(38, int(56 * fator)), "bold"))
    icone_livro.configure(font=("Georgia", max(45, int(65 * fator))))
    versiculo.configure(font=("Georgia", max(14, int(18 * fator)), "italic"))
    referencia.configure(font=("Georgia", max(12, int(15 * fator))))
    frame_titulo.configure(width=max(480, int(570 * fator)), height=max(165, int(190 * fator)))

    atualizar_cordeiro()

janela.bind("<Configure>", lambda event: (atualizar_fundo(event), atualizar_tamanho(event)))

trocar_tela("inicio")

janela.update_idletasks()
atualizar_fundo()
atualizar_cordeiro()
aplicar_tamanho()

janela.mainloop()
