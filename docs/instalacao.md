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

## 3. Voz em português

O programa usa a **voz neural Piper** (`pt_BR-faber-medium`), a mesma do notebook 06.
Ela vem com o `pip install -r requirements.txt` e o arquivo da voz (~60 MB) é baixado
sozinho para a pasta `vozes/` na **primeira vez** que o programa roda (precisa de internet
só nessa vez; depois funciona offline).

Se o Piper não funcionar, o programa usa a **voz reserva** do sistema (pyttsx3). Para ela
falar em português:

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

Sempre com o ambiente ativado (`.venv\Scripts\activate`) e dentro da pasta do projeto.

**Passo 1: teste sem webcam** (confere Tesseract e voz com as fotos de exemplo):

```bash
python src/main.py --imagem amostras/livro_exemplo.jpg --modo 1
python src/main.py --imagem amostras/placa_exemplo.jpg --modo 2
```

Deve aparecer o texto no terminal e você deve ouvir a leitura (a placa mais devagar).

**Passo 2: com a webcam:**

```bash
python src/main.py               # webcam do notebook
python src/main.py --camera 1    # outra câmera (ex.: DroidCam)
```

| Tecla | O que faz |
|---|---|
| `1` | modo **LIVRO**: limiar adaptativo, fala normal, filtro FIR |
| `2` | modo **PLACA**: bordas + recorte + Otsu, fala mais lenta, FIR + equalizador IIR |
| `ESPAÇO` | tira a foto, lê o texto em voz alta e abre a janela "O que o OCR ve" |
| `Q` ou `ESC` | sai |

As teclas só funcionam com a **janela da câmera selecionada** (clique nela uma vez).
Opção `--sem-som` mostra só o texto, sem falar.

## 7. Problemas comuns

- **`TesseractNotFoundError`**: o Tesseract não foi instalado ou não está em
  `C:\Program Files\Tesseract-OCR\`. Reinstale pelo link do passo 2.
- **`Failed loading language 'por'`**: faltou marcar *Portuguese* na instalação do Tesseract.
- **"Não consegui abrir a câmera"**: feche outros programas que usam a webcam (Teams, Zoom)
  ou tente `--camera 1`.
- **Lê pouco ou nada**: aproxime o texto, ilumine bem e segure parado ao apertar ESPAÇO.
  No modo PLACA, deixe a placa inteira na imagem (o programa procura as 4 bordas dela).
