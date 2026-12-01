"""Etapas 2, 3 e 4 - Pré-processamento da imagem (mesma lógica dos notebooks 02, 03 e 04).

- Redução de ruído: filtro FIR Gaussiano 5x5, sigma = 1 (Etapa 2).
- Detecção de bordas: Canny 50/150 para achar e recortar a placa (Etapa 3).
- Binarização: limiar adaptativo (LIVRO) e limiar de Otsu (PLACA) (Etapa 4).

Saída sempre com letra PRETA em fundo BRANCO, que é o que o Tesseract prefere.
"""
import cv2
import numpy as np

LIVRO, PLACA = 1, 2


# ---------------- Etapa 2: redução de ruído ----------------
def reduzir_ruido(cinza, tamanho=5, sigma=1.0):
    """Filtro FIR Gaussiano passa-baixas: tira o ruído de alta frequência espacial."""
    return cv2.GaussianBlur(cinza, (tamanho, tamanho), sigma)


# ---------------- Etapa 3: bordas e recorte da placa ----------------
def ordenar_cantos(pts):
    """Põe os 4 cantos na ordem: superior esquerdo, superior direito, inferior direito, inferior esquerdo."""
    pts = pts.reshape(4, 2).astype(np.float32)
    soma, dif = pts.sum(axis=1), pts[:, 1] - pts[:, 0]
    return np.array([pts[np.argmin(soma)], pts[np.argmin(dif)],
                     pts[np.argmax(soma)], pts[np.argmax(dif)]], dtype=np.float32)


def endireitar(img, cantos):
    """Transformação de perspectiva: a placa torta vira um retângulo de frente."""
    se, sd, id_, ie = cantos
    largura = int(max(np.linalg.norm(sd - se), np.linalg.norm(id_ - ie)))
    altura = int(max(np.linalg.norm(ie - se), np.linalg.norm(id_ - sd)))
    destino = np.array([[0, 0], [largura - 1, 0], [largura - 1, altura - 1], [0, altura - 1]], dtype=np.float32)
    return cv2.warpPerspective(img, cv2.getPerspectiveTransform(cantos, destino), (largura, altura))


def recortar_placa(cinza, baixo=50, alto=150, area_minima=0.05):
    """Gaussiano -> Canny -> maior contorno com 4 lados -> recorte. Devolve (imagem, achou?)."""
    bordas = cv2.Canny(reduzir_ruido(cinza), baixo, alto)
    contornos, _ = cv2.findContours(bordas, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    cascas = sorted((cv2.convexHull(c) for c in contornos), key=cv2.contourArea, reverse=True)
    for casca in cascas[:10]:
        area = cv2.contourArea(casca)
        if area < area_minima * cinza.size:
            break
        poligono = cv2.approxPolyDP(casca, 0.02 * cv2.arcLength(casca, True), True)
        if len(poligono) == 4:
            return endireitar(cinza, ordenar_cantos(poligono)), True
        (_, _), (larg, alt), _ = cv2.minAreaRect(casca)
        if area / (larg * alt) > 0.8:
            return endireitar(cinza, ordenar_cantos(cv2.boxPoints(cv2.minAreaRect(casca)))), True
    return cinza, False          # não achou a placa: segue com a imagem inteira


# ---------------- Etapa 4: binarização ----------------
def binarizar_livro(cinza, bloco=31, C=15):
    """Modo LIVRO: Gaussiano + limiar adaptativo pela média local (aguenta sombra)."""
    return cv2.adaptiveThreshold(reduzir_ruido(cinza), 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                 cv2.THRESH_BINARY, bloco, C)


def binarizar_placa(cinza):
    """Modo PLACA: recorte pelas bordas + Gaussiano + Otsu (um limiar só para a placa toda)."""
    recorte, _ = recortar_placa(cinza)
    _, binaria = cv2.threshold(reduzir_ruido(recorte), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binaria


def limpar_moldura(binaria, margem=0.03):
    """Apaga as manchas pretas que tocam a borda da imagem (moldura da placa, restos da parede)."""
    alt, larg = binaria.shape
    ma, ml = int(margem * alt), int(margem * larg)
    binaria = binaria[ma:alt - ma, ml:larg - ml]
    _, rotulos = cv2.connectedComponents((binaria == 0).astype(np.uint8))   # cada mancha preta ganha um número
    na_borda = np.unique(np.concatenate([rotulos[0], rotulos[-1], rotulos[:, 0], rotulos[:, -1]]))
    na_borda = na_borda[na_borda > 0]                                       # 0 = fundo branco
    limpa = binaria.copy()
    limpa[np.isin(rotulos, na_borda)] = 255
    return limpa


def preprocessar(cinza, modo):
    """Pipeline de imagem completo de cada modo: devolve a imagem binária pronta para o OCR."""
    binaria = binarizar_livro(cinza) if modo == LIVRO else binarizar_placa(cinza)
    return limpar_moldura(binaria)
