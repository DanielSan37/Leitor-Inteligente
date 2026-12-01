"""Etapa 6 - Síntese de fala: texto -> forma de onda x[n] (mesma lógica do notebook 06).

1ª opção: voz neural Piper (pt_BR-faber-medium), offline, a mesma usada no Colab.
Reserva:  pyttsx3 com a voz do Windows (SAPI5), ou eSpeak NG no Linux.
"""
import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from .filtros_audio import LIVRO, PLACA, filtrar_voz

VOZ_PIPER = "pt_BR-faber-medium"
PASTA_VOZES = Path(__file__).resolve().parents[2] / "vozes"      # <projeto>/vozes
MODELO_PIPER = PASTA_VOZES / f"{VOZ_PIPER}.onnx"
VELOCIDADE = {LIVRO: 170, PLACA: 120}                            # PLACA fala mais devagar

_voz_piper = None


def preparar_voz():
    """Baixa a voz Piper na primeira vez (precisa de internet só uma vez). Diz qual voz será usada."""
    try:
        import piper  # noqa: F401
    except ImportError:
        return "reserva (piper-tts não instalado)"
    if not MODELO_PIPER.exists():
        print("Baixando a voz neural Piper (só na primeira vez, ~60 MB)...")
        PASTA_VOZES.mkdir(exist_ok=True)
        subprocess.run([sys.executable, "-m", "piper.download_voices", VOZ_PIPER,
                        "--download-dir", str(PASTA_VOZES)], capture_output=True)
    return f"Piper {VOZ_PIPER}" if MODELO_PIPER.exists() else "reserva (não consegui baixar a voz Piper)"


def sintetizar(texto, velocidade=170):
    """Texto -> (x, fs): a voz como vetor de amostras entre -1 e 1, e a taxa de amostragem."""
    global _voz_piper
    arquivo = os.path.join(tempfile.gettempdir(), "leitor_fala.wav")
    usou_piper = False
    if MODELO_PIPER.exists():                                     # 1ª opção: voz neural Piper
        try:
            from piper import PiperVoice, SynthesisConfig
            if _voz_piper is None:                                # carrega o modelo uma vez só
                _voz_piper = PiperVoice.load(str(MODELO_PIPER))
            with wave.open(arquivo, "wb") as wav:
                _voz_piper.synthesize_wav(texto, wav, syn_config=SynthesisConfig(length_scale=170 / velocidade))
            usou_piper = True
        except Exception as erro:                                 # Piper com problema: usa a voz reserva
            print("Piper falhou, usando a voz reserva:", erro)
    if not usou_piper and sys.platform.startswith("win"):        # reserva no Windows: pyttsx3 (SAPI5)
        import pyttsx3
        motor = pyttsx3.init()
        for voz in motor.getProperty("voices"):
            if "portug" in voz.name.lower() or "maria" in voz.name.lower():
                motor.setProperty("voice", voz.id)
                break
        motor.setProperty("rate", velocidade)
        motor.save_to_file(texto, arquivo)
        motor.runAndWait()
    elif not usou_piper:                                          # reserva no Linux: eSpeak NG
        subprocess.run(["espeak-ng", "-v", "pt-br", "-s", str(velocidade), "-w", arquivo, texto], check=True)
    fs, x = wavfile.read(arquivo)
    if x.ndim > 1:                                                # se vier em estéreo, fica com um canal
        x = x[:, 0]
    x = x.astype(np.float64) / 32768
    return 0.7 * x / max(np.max(np.abs(x)), 1e-9), fs            # pico em 0,7: mesmo volume em qualquer voz


def falar(texto, modo):
    """Texto -> (áudio filtrado pronto para o alto-falante, fs). modo: 1 = LIVRO, 2 = PLACA."""
    x, fs = sintetizar(texto, VELOCIDADE[modo])
    return filtrar_voz(x, fs, modo), fs


def tocar(y, fs):
    """Manda o vetor de amostras para o alto-falante e espera terminar."""
    import sounddevice as sd
    sd.play(y.astype(np.float32), fs)
    sd.wait()
