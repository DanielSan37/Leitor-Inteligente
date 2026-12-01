"""Leitor Inteligente para Deficientes Visuais - programa principal (Etapa 7).

Teclas:  1 = modo LIVRO   2 = modo PLACA   ESPAÇO = capturar e ler   Q = sair

Pipeline a cada ESPAÇO:
  câmera (Etapa 1) -> Gaussiano (2) -> [bordas + recorte (3), só PLACA] -> binarização (4)
  -> OCR Tesseract (5) -> voz + FIR [+ IIR, só PLACA] (6) -> alto-falante

Uso:
  python src/main.py                    webcam 0
  python src/main.py --camera 1         outra câmera (ex.: DroidCam)
  python src/main.py --imagem foto.jpg  testa com uma foto, sem webcam
  python src/main.py --imagem foto.jpg --modo 2 --sem-som
"""
import argparse
import os
import sys

import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # para achar o pacote "leitor"

from leitor.camera import abrir_camera, carregar_imagem, para_cinza   # noqa: E402
from leitor.ocr import ler_texto                                      # noqa: E402
from leitor.preprocessamento import LIVRO, PLACA, preprocessar        # noqa: E402
from leitor.tts import falar, preparar_voz, tocar                     # noqa: E402

NOME_MODO = {LIVRO: "LIVRO", PLACA: "PLACA"}
SEM_TEXTO = "Nenhum texto encontrado. Tente aproximar ou iluminar melhor."


def ler_e_falar(cinza, modo, com_som=True):
    """Executa o pipeline inteiro numa imagem em tons de cinza. Devolve (binária, texto)."""
    binaria = preprocessar(cinza, modo)                 # Etapas 2, 3 e 4
    texto = ler_texto(binaria)                          # Etapa 5
    print(f"[{NOME_MODO[modo]}] Texto lido: {texto or '(vazio)'}")
    if com_som:
        y, fs = falar(texto or SEM_TEXTO, modo)         # Etapa 6
        tocar(y, fs)
    return binaria, texto


def escrever(quadro, linhas):
    """Escreve as instruções em cima da imagem da câmera (contorno preto para ler em qualquer fundo)."""
    for i, linha in enumerate(linhas):
        pos = (10, 30 + 30 * i)
        cv2.putText(quadro, linha, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(quadro, linha, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)


def mostrar_binaria(binaria):
    """Abre uma segunda janela com o que o Tesseract 'vê' (bom para a apresentação)."""
    alt, larg = binaria.shape
    escala = min(1.0, 900 / larg, 600 / alt)
    cv2.imshow("O que o OCR ve", cv2.resize(binaria, None, fx=escala, fy=escala))


def modo_webcam(indice, com_som):
    camera = abrir_camera(indice)
    modo = LIVRO
    print("Webcam aberta. Teclas: 1 = LIVRO, 2 = PLACA, ESPACO = ler, Q = sair")
    while True:
        ok, quadro = camera.read()
        if not ok:
            print("A câmera parou de mandar imagens.")
            break
        tela = quadro.copy()
        escrever(tela, [f"Modo: {NOME_MODO[modo]}", "1 livro | 2 placa | ESPACO ler | Q sair"])
        cv2.imshow("Leitor Inteligente", tela)

        tecla = cv2.waitKey(1) & 0xFF
        if tecla in (ord("q"), ord("Q"), 27):          # Q ou ESC
            break
        elif tecla == ord("1"):
            modo = LIVRO
            print("Modo LIVRO")
        elif tecla == ord("2"):
            modo = PLACA
            print("Modo PLACA")
        elif tecla == ord(" "):
            escrever(tela, ["", "", "Lendo..."])         # avisa na tela antes do processamento
            cv2.imshow("Leitor Inteligente", tela)
            cv2.waitKey(1)
            binaria, _ = ler_e_falar(para_cinza(quadro), modo, com_som)
            mostrar_binaria(binaria)
    camera.release()
    cv2.destroyAllWindows()


def modo_imagem(caminho, modo, com_som):
    binaria, texto = ler_e_falar(carregar_imagem(caminho), modo, com_som)
    return texto


def main():
    p = argparse.ArgumentParser(description="Leitor Inteligente para Deficientes Visuais")
    p.add_argument("--camera", type=int, default=0, help="número da câmera (0 = webcam do notebook)")
    p.add_argument("--imagem", help="lê uma foto em vez da webcam")
    p.add_argument("--modo", type=int, choices=[1, 2], default=1, help="só com --imagem: 1 = LIVRO, 2 = PLACA")
    p.add_argument("--sem-som", action="store_true", help="só mostra o texto, não fala")
    args = p.parse_args()

    if not args.sem_som:
        print("Voz:", preparar_voz())
    if args.imagem:
        modo_imagem(args.imagem, args.modo, not args.sem_som)
    else:
        modo_webcam(args.camera, not args.sem_som)


if __name__ == "__main__":
    main()
