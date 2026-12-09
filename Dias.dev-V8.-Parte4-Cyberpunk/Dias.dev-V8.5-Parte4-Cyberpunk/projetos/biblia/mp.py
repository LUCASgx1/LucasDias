import tkinter.font as tkfont

fontes_disponiveis = sorted(tkfont.families())

fontes_personalizadas = [
    fonte for fonte in [
        "Arial",
        "Goudy Old Style",
        "Ink Free",
        "Bahnschrift",
        "Bodoni MT",
        "Agency FB",
        "Forte",
        "Gabriola",
        "Georgia",
        "Segoe Script",
        "Segoe Print",
        "Palatino Linotype",
        "Book Antiqua",
        "Lucida Handwriting",
        "Monotype Corsiva"
    ]
    if fonte in fontes_disponiveis
]