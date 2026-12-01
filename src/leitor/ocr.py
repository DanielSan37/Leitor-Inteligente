"""Etapa 5 - OCR: transforma a imagem binária em texto com o Tesseract (mesma lógica do notebook 05)."""
import os
import shutil
import sys

import pytesseract

# No Windows o instalador nem sempre põe o Tesseract no PATH: procura no caminho padrão.
CAMINHO_WINDOWS = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if sys.platform.startswith("win") and shutil.which("tesseract") is None and os.path.exists(CAMINHO_WINDOWS):
    pytesseract.pytesseract.tesseract_cmd = CAMINHO_WINDOWS


def limpar_texto(texto):
    """Junta as linhas e tira espaços repetidos: o texto fica pronto para ser falado."""
    return " ".join(texto.split())


def ler_texto(binaria):
    """Imagem binária (letra preta, fundo branco) -> texto em português."""
    return limpar_texto(pytesseract.image_to_string(binaria, lang="por"))
