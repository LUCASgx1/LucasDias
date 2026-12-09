from config import PASTA_UPLOADS
from rag import extract_text


def menu():
    formato = input(
        "Qual formato deseja abrir? "
        "(pdf, docx, md, csv ou txt): "
    ).strip().lower()

    formatos = {
        "pdf": ".pdf",
        "docx": ".docx",
        "md": ".md",
        "csv": ".csv",
        "txt": ".txt"
    }

    if formato not in formatos:
        print("Opção inválida!")
        return

    nome_arquivo = input(
        "Digite o nome do arquivo: "
    ).strip()

    extensao = formatos[formato]

    if not nome_arquivo.lower().endswith(extensao):
        nome_arquivo += extensao

    caminho = PASTA_UPLOADS / nome_arquivo

    try:
        texto = extract_text(caminho)

        print("\nArquivo encontrado!")

        if texto.strip():
            print("\nConteúdo:")
            print(texto)
        else:
            print(
                "\nO arquivo foi encontrado, "
                "mas nenhum texto pôde ser extraído."
            )

    except FileNotFoundError:
        print("Arquivo não encontrado.")

    except ValueError as erro:
        print(erro)


if __name__ == "__main__":
    menu()