"""Etapa 6 - Filtros digitais no áudio da voz (mesma lógica do notebook 06).

- FIR passa-faixa 300-3400 Hz (janelamento, Hamming, 101 coeficientes): nos dois modos.
- IIR Butterworth de presença 1,5-3 kHz com +6 dB (equalizador): só no modo PLACA.
"""
import numpy as np
from scipy import signal

LIVRO, PLACA = 1, 2

F1, F2 = 300, 3400        # faixa do FIR (Hz)
N_FIR = 101               # número de coeficientes (ímpar: filtro simétrico, fase linear)
P1, P2 = 1500, 3000       # região de presença do equalizador IIR (Hz)
GANHO_DB = 6              # reforço na presença (dB)


def projetar_fir(fs, n_coef=N_FIR, janela="hamming"):
    """Coeficientes h[n] do FIR passa-faixa pelo método do janelamento."""
    return signal.firwin(n_coef, [F1, F2], pass_zero=False, window=janela, fs=fs)


def projetar_presenca(fs, ordem=2):
    """Passa-faixa Butterworth (IIR) da região de presença: devolve os coeficientes b, a."""
    return signal.butter(ordem, [P1, P2], btype="bandpass", fs=fs)


def normalizar(y, pico=0.9):
    """Ajusta o volume: o maior valor do sinal vira 0,9 (sem estourar o alto-falante)."""
    maximo = np.max(np.abs(y))
    return pico * y / maximo if maximo > 0 else y


def filtrar_voz(x, fs, modo):
    """FIR passa-faixa nos dois modos; no modo PLACA também o equalizador IIR H = 1 + g·H_pf."""
    y = signal.lfilter(projetar_fir(fs), 1, x)
    if modo == PLACA:
        b, a = projetar_presenca(fs)
        g = 10 ** (GANHO_DB / 20) - 1                     # +6 dB -> g ≈ 1
        y = y + g * signal.lfilter(b, a, y)
    return normalizar(y)
