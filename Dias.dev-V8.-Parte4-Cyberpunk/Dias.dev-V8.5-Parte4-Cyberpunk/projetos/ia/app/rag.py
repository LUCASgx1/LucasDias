import csv
from pathlib import Path
from docx import Document
from pypdf import PdfReader
from config import PASTA_UPLOADS

FORMATOS_SUPORTADOS = {".pdf", ".docx", ".txt", ".md", ".csv"}

def extract_text(caminho_arquivo):
    caminho = Path(caminho_arquivo)

    if not caminho.exists():
        raise FileNotFoundError("Arquivo não encontrado.")

    extensao = caminho.suffix.lower()

    if extensao not in FORMATOS_SUPORTADOS:
        raise ValueError("Formato de arquivo não suportado.")

    if extensao == ".txt":
        return caminho.read_text(encoding="utf-8")

    if extensao == ".md":
        return caminho.read_text(encoding="utf-8")

    if extensao == ".csv":
        with caminho.open("r", encoding="utf-8-sig", newline="") as arquivo:
            leitor = csv.reader(arquivo)
            linhas = []

            for linha in leitor:
                linhas.append(" | ".join(linha))

        return "\n".join(linhas)

    if extensao == ".docx":
        documento = Document(caminho)
        paragrafos = []

        for paragrafo in documento.paragraphs:
            if paragrafo.text.strip():
                paragrafos.append(paragrafo.text)

        return "\n".join(paragrafos)

    if extensao == ".pdf":
        leitor_pdf = PdfReader(caminho)
        textos_paginas = []

        for pagina in leitor_pdf.pages:
            texto_pagina = pagina.extract_text()

            if texto_pagina:
                textos_paginas.append(texto_pagina)

        return "\n".join(textos_paginas)


if __name__ == "__main__":
    arquivo_teste = PASTA_UPLOADS / "teste.pdf"
    texto = extract_text(arquivo_teste)
    print(texto)

    if texto.strip():
        print(texto)
    else:
        print("Nenhum texto foi extraído do arquivo.")