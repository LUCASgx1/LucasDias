/* ============================================================
   DIAS.DEV V6
   JavaScript puro, organizado por responsabilidade.
   ============================================================ */

document.addEventListener("DOMContentLoaded", () => {
    initGerenciadorTema();
    initSeletorPaleta();
    initTypewriter();
    initFiltros(".btn-filtro", ".card-projeto", "data-categorias", "todos", "filtro-vazio-projetos");
    initFiltros(".btn-aba", ".card-desenho", "data-art-cat", "todos", "filtro-vazio-arte");
    initBotaoTopo();
    initLightbox();
    initProjectGallery();
});

/* ============================================================
   TEMA CLARO / ESCURO
   ============================================================ */

function initGerenciadorTema() {
    const btnTema = document.getElementById("btn-tema");
    const chaveTema = "dias-portfolio-tema";

    if (!btnTema) return;

    let temaSalvo = null;

    try {
        temaSalvo = localStorage.getItem(chaveTema);
    } catch {
        // Se o armazenamento estiver indisponível, o site continua funcionando.
    }

    if (temaSalvo === "escuro") {
        document.documentElement.classList.add("tema-escuro");
    }

    atualizarBotaoTema(btnTema);

    btnTema.addEventListener("click", () => {
        const temaEscuro = document.documentElement.classList.toggle("tema-escuro");

        try {
            localStorage.setItem(chaveTema, temaEscuro ? "escuro" : "claro");
        } catch {
            // A preferência não será persistida, mas a troca visual continuará funcionando.
        }

        atualizarBotaoTema(btnTema);
    });
}

function atualizarBotaoTema(btnTema) {
    const temaEscuro = document.documentElement.classList.contains("tema-escuro");

    btnTema.setAttribute("aria-pressed", String(temaEscuro));
    btnTema.setAttribute(
        "aria-label",
        temaEscuro ? "Ativar tema claro" : "Ativar tema escuro"
    );
}


/* ============================================================
   PALETAS DE CORES
   ============================================================ */

function initSeletorPaleta() {
    const seletor = document.getElementById("seletor-paleta");
    if (!seletor) return;

    const chavePaleta = "dias-portfolio-paleta";
    const paletasValidas = ["johan", "ulquiorra", "kokushibo"];
    let paletaSalva = null;

    try {
        paletaSalva = localStorage.getItem(chavePaleta);
    } catch {
        // O seletor continua funcionando mesmo sem armazenamento.
    }

    const paletaInicial = paletasValidas.includes(paletaSalva)
        ? paletaSalva
        : document.body.dataset.paletaPadrao || "johan";

    aplicarPaleta(paletaInicial);
    seletor.value = paletaInicial;

    seletor.addEventListener("change", () => {
        aplicarPaleta(seletor.value);
        try {
            localStorage.setItem(chavePaleta, seletor.value);
        } catch {
            // A paleta muda nesta página, mas não será persistida.
        }
    });
}

function aplicarPaleta(paleta) {
    document.documentElement.classList.remove(
        "tema-johan", "tema-ulquiorra", "tema-kokushibo"
    );
    const paletasValidas = ["johan", "ulquiorra", "kokushibo"];
    document.documentElement.classList.add(
        `tema-${paletasValidas.includes(paleta) ? paleta : "johan"}`
    );
}

/* ============================================================
   EFEITO DE DIGITAÇÃO
   ============================================================ */

function initTypewriter() {
    const elemento = document.querySelector(".efeito-digitar");

    if (!elemento) return;

    const frases = [
        "programação.",
        "desenvolvimento web.",
        "Inteligência Artificial.",
        "criatividade.",
        "arte."
    ];

    const reduzirMovimento = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (reduzirMovimento) {
        elemento.textContent = frases[0];
        return;
    }

    let fraseAtual = 0;
    let caractereAtual = 0;
    let apagando = false;

    function escrever() {
        const frase = frases[fraseAtual];

        if (!apagando) {
            caractereAtual += 1;
            elemento.textContent = frase.slice(0, caractereAtual);

            if (caractereAtual === frase.length) {
                apagando = true;
                window.setTimeout(escrever, 1700);
                return;
            }
        } else {
            caractereAtual -= 1;
            elemento.textContent = frase.slice(0, caractereAtual);

            if (caractereAtual === 0) {
                apagando = false;
                fraseAtual = (fraseAtual + 1) % frases.length;
            }
        }

        window.setTimeout(escrever, apagando ? 45 : 85);
    }

    escrever();
}

/* ============================================================
   FILTROS REUTILIZÁVEIS
   ============================================================ */

function initFiltros(seletorBotoes, seletorItens, atributo, valorTodos, idMensagem) {
    const botoes = document.querySelectorAll(seletorBotoes);
    const itens = document.querySelectorAll(seletorItens);
    const mensagemVazia = document.getElementById(idMensagem);

    if (!botoes.length || !itens.length) return;

    const aplicarFiltro = (valor) => {
        let visiveis = 0;

        itens.forEach((item) => {
            const categorias = (item.getAttribute(atributo) || "")
                .split(/\s+/)
                .filter(Boolean);

            const mostrar = valor === valorTodos || categorias.includes(valor);

            item.hidden = !mostrar;

            if (mostrar) visiveis += 1;
        });

        if (mensagemVazia) {
            mensagemVazia.hidden = visiveis !== 0;
        }
    };

    botoes.forEach((botao) => {
        botao.addEventListener("click", () => {
            botoes.forEach((outroBotao) => {
                const ativo = outroBotao === botao;
                outroBotao.classList.toggle("ativo", ativo);
                outroBotao.setAttribute("aria-pressed", String(ativo));
            });

            aplicarFiltro(botao.dataset.alvo || botao.dataset.cat || valorTodos);
        });
    });

    aplicarFiltro(valorTodos);
}

/* ============================================================
   BOTÃO VOLTAR AO TOPO
   ============================================================ */

function initBotaoTopo() {
    const btnTopo = document.getElementById("btn-topo");

    if (!btnTopo) return;

    const atualizar = () => {
        btnTopo.classList.toggle("visivel", window.scrollY > 500);
    };

    window.addEventListener("scroll", atualizar, { passive: true });

    btnTopo.addEventListener("click", () => {
        window.scrollTo({
            top: 0,
            behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches
                ? "auto"
                : "smooth"
        });
    });

    atualizar();
}

/* ============================================================
   LIGHTBOX DA GALERIA
   ============================================================ */

function initLightbox() {
    const modal = document.getElementById("lightbox-modal");

    if (!modal) return;

    const imagemModal = modal.querySelector(".modal-conteudo");
    const legenda = modal.querySelector(".modal-legenda");
    const btnFechar = modal.querySelector(".modal-fechar");
    const imagens = document.querySelectorAll(".capa-desenho img");

    if (!imagemModal || !legenda || !btnFechar || !imagens.length) return;

    let elementoAnterior = null;

    const abrirModal = (imagem) => {
        elementoAnterior = document.activeElement;

        imagemModal.src = imagem.currentSrc || imagem.src;
        imagemModal.alt = imagem.alt || "Imagem ampliada";
        legenda.textContent = imagem.dataset.legenda || imagem.alt || "Imagem da galeria";

        modal.classList.add("aberto");
        modal.setAttribute("aria-hidden", "false");
        document.body.classList.add("modal-aberto");

        btnFechar.focus();
    };

    const fecharModal = () => {
        modal.classList.remove("aberto");
        modal.setAttribute("aria-hidden", "true");
        imagemModal.removeAttribute("src");
        document.body.classList.remove("modal-aberto");

        if (elementoAnterior && typeof elementoAnterior.focus === "function") {
            elementoAnterior.focus();
        }
    };

    imagens.forEach((imagem) => {
        imagem.addEventListener("click", () => abrirModal(imagem));
    });

    btnFechar.addEventListener("click", fecharModal);

    modal.addEventListener("click", (evento) => {
        if (evento.target === modal) {
            fecharModal();
        }
    });

    document.addEventListener("keydown", (evento) => {
        if (evento.key === "Escape" && modal.classList.contains("aberto")) {
            fecharModal();
        }
    });
}


/* Apresentação dos projetos: galeria pronta para receber capturas reais. */
function initProjectGallery(){
 const dialog=document.getElementById("project-gallery-dialog");if(!dialog)return;
 const title=dialog.querySelector("#project-dialog-title"),description=dialog.querySelector(".project-dialog-description"),close=dialog.querySelector(".project-dialog-close"),image=dialog.querySelector(".project-dialog-image"),empty=dialog.querySelector(".project-dialog-empty"),prev=dialog.querySelector(".project-dialog-prev"),next=dialog.querySelector(".project-dialog-next"),counter=dialog.querySelector(".project-dialog-counter");
 let images=[],index=0,focusBefore=null;
 function show(i){if(!images.length){image.hidden=true;image.removeAttribute("src");empty.hidden=false;prev.disabled=true;next.disabled=true;counter.textContent="CAPTURAS PENDENTES";return;}index=(i+images.length)%images.length;const source=images[index];image.src=source.currentSrc||source.src;image.alt=source.alt||"Captura do projeto";image.hidden=false;empty.hidden=true;prev.disabled=images.length<2;next.disabled=images.length<2;counter.textContent=`${String(index+1).padStart(2,"0")} / ${String(images.length).padStart(2,"0")}`;}
 document.querySelectorAll("[data-project-open]").forEach(button=>button.addEventListener("click",()=>{const card=button.closest(".card-projeto");if(!card)return;focusBefore=button;title.textContent=card.querySelector("h3")?.textContent||"Apresentação do projeto";description.textContent=card.querySelector(".card-info > p")?.textContent||"";images=Array.from(card.querySelectorAll(".project-gallery-source img"));show(0);if(typeof dialog.showModal==="function"){dialog.showModal();close.focus();}}));
 prev.addEventListener("click",()=>show(index-1));next.addEventListener("click",()=>show(index+1));close.addEventListener("click",()=>dialog.close());dialog.addEventListener("click",e=>{if(e.target===dialog)dialog.close();});dialog.addEventListener("close",()=>{image.removeAttribute("src");images=[];if(focusBefore)focusBefore.focus();});
 image.addEventListener("click",()=>{if(!image.hidden)window.open(image.src,"_blank","noopener,noreferrer");});dialog.addEventListener("keydown",e=>{if(e.key==="ArrowLeft"&&images.length>1)show(index-1);if(e.key==="ArrowRight"&&images.length>1)show(index+1);});
}
