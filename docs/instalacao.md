# Instalação e execução

## 1. Python

Instale o Python 3.10 ou mais novo: https://www.python.org/downloads/
(no Windows, marque **"Add Python to PATH"** durante a instalação).

## 2. Tesseract OCR (programa à parte)

O `pytesseract` é só uma "ponte": o reconhecimento é feito pelo programa **Tesseract**.

- **Windows:** baixe o instalador em https://github.com/UB-Mannheim/tesseract/wiki
  - Na instalação, em *Additional language data*, marque **Portuguese**.
  - Caminho padrão: `C:\Program Files\Tesseract-OCR\tesseract.exe`
- **Linux (Ubuntu/Debian):** `sudo apt install tesseract-ocr tesseract-ocr-por`
- **macOS:** `brew install tesseract tesseract-lang`

Teste no terminal: `tesseract --version` e `tesseract --list-langs` (deve aparecer `por`).

## 3. Voz em português (para o pyttsx3)

- **Windows:** Configurações → Hora e idioma → Fala → adicionar voz **Português (Brasil)**.
- **Linux:** `sudo apt install espeak-ng`
- **macOS:** já vem com a voz "Luciana".

## 4. Ambiente do projeto

```bash
git clone https://github.com/DanielSan37/Leitor-Inteligente.git
cd Leitor-Inteligente
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
```

## 5. Câmera do celular (opcional, DroidCam)

1. Instale o **DroidCam** no celular e o cliente no PC (https://www.dev47apps.com/).
2. Conecte por Wi-Fi ou USB. O celular aparece como mais uma webcam.
3. No programa, a webcam do notebook costuma ser o índice `0` e o DroidCam o `1`.

## 6. Rodar

```bash
python src/main.py
```
