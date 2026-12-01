"""Etapa 1 - Captura de imagem.

A câmera faz a AMOSTRAGEM ESPACIAL da cena (pixels) e a QUANTIZAÇÃO
(cada pixel vira um inteiro de 0 a 255). O resultado é um sinal 2D discreto.
"""
import sys

import cv2


def abrir_camera(indice=0):
    """Abre a webcam. Índice 0 = webcam do notebook, 1 = segunda câmera (ex.: DroidCam)."""
    # No Windows o DirectShow (CAP_DSHOW) abre a webcam mais rápido que o padrão.
    api = cv2.CAP_DSHOW if sys.platform.startswith("win") else cv2.CAP_ANY
    camera = cv2.VideoCapture(indice, api)
    if not camera.isOpened():
        raise RuntimeError(f"Não consegui abrir a câmera {indice}. Tente outro número com --camera 1")
    # Pede uma resolução boa para o OCR (a câmera usa a mais próxima que tiver).
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    return camera


def para_cinza(quadro):
    """Quadro colorido (B, G, R) -> tons de cinza: um único sinal 2D de 0 a 255."""
    return cv2.cvtColor(quadro, cv2.COLOR_BGR2GRAY)


def carregar_imagem(caminho):
    """Lê uma foto do disco já em tons de cinza (para testar sem webcam)."""
    cinza = cv2.imread(str(caminho), cv2.IMREAD_GRAYSCALE)
    if cinza is None:
        raise FileNotFoundError(f"Não consegui abrir a imagem {caminho}")
    return cinza
