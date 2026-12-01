# 📖🔊 Leitor Inteligente para Deficientes Visuais

Projeto final da disciplina de **Processamento Digital de Sinais (PDS)**.

O usuário aponta a câmera para um livro ou uma placa, o sistema **processa a imagem**,
**extrai o texto** (OCR) e **lê em voz alta** (TTS), aplicando **filtros digitais** tanto
na imagem (sinal 2D) quanto no áudio (sinal 1D).

> **Custo: R$ 0,00.** Tudo roda no notebook/PC: webcam (ou celular via DroidCam),
> teclado como botões e o alto-falante do próprio computador. Todas as bibliotecas são
> gratuitas e funcionam **offline**.

---

## 1. Ideia central (o "porquê" de ser um projeto de PDS)

Uma imagem é um **sinal 2D discreto**: uma matriz `x[m, n]` de intensidades (0 a 255).
Um áudio é um **sinal 1D discreto**: uma sequência `x[n]` amostrada a `fs` amostras/s.

O projeto mostra os mesmos conceitos de PDS nos dois domínios:

| Conceito de PDS | Na imagem (2D) | No áudio (1D) |
|---|---|---|
| Amostragem e quantização | pixels, 8 bits por pixel | `fs` = 22 050 Hz, 16 bits |
| Convolução | máscara (kernel) deslizando sobre a imagem | resposta ao impulso `h[n]` |
| Filtro FIR | filtro de média e Gaussiano (passa-baixas) | passa-faixa por janelamento (`firwin`) |
| Filtro IIR | suavização recursiva linha a linha | Butterworth (`butter`) e equalização |
| Derivada / passa-altas | detecção de bordas (Sobel, Canny) | ênfase de agudos (pré-ênfase) |
| Não linearidade / limiar | binarização (Otsu, adaptativa) | normalização e limitação de amplitude |
| Domínio da frequência | FFT 2D da imagem | espectro e espectrograma da voz |

---

## 2. Arquitetura (pipeline)

```
 ┌──────────┐   ┌────────────────────────────────────────────┐   ┌───────┐   ┌──────────────────────────┐   ┌──────────┐
 │  Câmera  │──▶│        PRÉ-PROCESSAMENTO DA IMAGEM          │──▶│  OCR  │──▶│   SÍNTESE + FILTROS DE    │──▶│ Alto-    │
 │ (webcam/ │   │ 1. tons de cinza                            │   │(Tess- │   │         ÁUDIO             │   │ falante  │
 │ DroidCam)│   │ 2. redução de ruído (FIR / IIR)             │   │ eract)│   │ 1. TTS gera a onda x[n]   │   │          │
 └──────────┘   │ 3. detecção de bordas (Sobel/Canny) → ROI   │   └───────┘   │ 2. filtro passa-faixa FIR │   └──────────┘
      ▲         │ 4. binarização (Otsu / adaptativa)          │               │ 3. equalização IIR        │
      │         └────────────────────────────────────────────┘               │ 4. normalização           │
 ┌──────────┐                                                                 └──────────────────────────┘
 │ Teclado  │  1 = modo LIVRO · 2 = modo PLACA · ESPAÇO = capturar e ler · Q = sair
 └──────────┘
```

### Modos de operação (teclas 1 e 2)

| Tecla | Modo | Quando usar | O que muda no processamento |
|---|---|---|---|
| `1` | **LIVRO** | Página inteira, texto pequeno e denso | Binarização **adaptativa** (lida com sombra/iluminação desigual), leitura contínua |
| `2` | **PLACA** | Texto curto e grande (placas, avisos, rótulos) | **Detecção de bordas** para achar e recortar o retângulo da placa, binarização de **Otsu**, voz mais lenta e com mais ênfase |

> Os modos são uma proposta inicial: podemos ajustar antes de implementar.

---

## 3. Estrutura do repositório

```
Leitor-Inteligente/
├── README.md                 ← você está aqui
├── requirements.txt          ← bibliotecas Python (todas gratuitas/offline)
├── docs/
│   ├── instalacao.md         ← como instalar Python, Tesseract e rodar
│   └── teoria/               ← (criado etapa a etapa) teoria de PDS de cada módulo
├── notebooks/                ← um notebook do Google Colab por etapa (teoria + código + figuras)
│   ├── 01_imagem_como_sinal.ipynb
│   ├── 02_reducao_de_ruido.ipynb
│   ├── ...
│   └── 06_sintese_de_fala.ipynb
├── src/                      ← versão final para rodar no Windows com webcam e teclas (Etapa 7)
│   ├── main.py               ← laço principal: câmera + teclado + pipeline
│   └── leitor/
│       ├── camera.py         ← captura de quadros
│       ├── preprocessamento.py ← filtros FIR/IIR, bordas, binarização
│       ├── ocr.py            ← extração do texto (Tesseract)
│       ├── tts.py            ← texto → forma de onda
│       └── filtros_audio.py  ← filtros digitais no áudio
├── amostras/                 ← fotos de teste (livro_exemplo.jpg, placa_exemplo.jpg)
└── resultados/               ← imagens/gráficos gerados para a apresentação
```

---

## 4. Plano passo a passo

Cada etapa termina com: **código funcionando + explicação da teoria + figura para os slides**.

| # | Etapa | Conceitos de PDS | Entrega para a apresentação |
|---|---|---|---|
| 0 | ✅ Estrutura do repositório e ambiente | — | Diagrama da arquitetura |
| 1 | [A imagem como sinal](https://colab.research.google.com/github/DanielSan37/Leitor-Inteligente/blob/main/notebooks/01_imagem_como_sinal.ipynb) | Amostragem espacial, quantização, imagem como matriz, histograma | Zoom dos pixels, perfil de linha, histograma |
| 2 | [Redução de ruído](https://colab.research.google.com/github/DanielSan37/Leitor-Inteligente/blob/main/notebooks/02_reducao_de_ruido.ipynb) | Convolução 2D, FIR (média, Gaussiano), IIR recursivo, resposta ao impulso e em frequência | Antes/depois + comparação FIR × IIR |
| 3 | [Detecção de bordas](https://colab.research.google.com/github/DanielSan37/Leitor-Inteligente/blob/main/notebooks/03_deteccao_de_bordas.ipynb) | Derivada discreta, Sobel, Canny, passa-altas | Mapa de bordas e recorte da placa |
| 4 | [Binarização](https://colab.research.google.com/github/DanielSan37/Leitor-Inteligente/blob/main/notebooks/04_binarizacao.ipynb) | Histograma, limiar de Otsu, limiar adaptativo | Imagem binária pronta para o OCR |
| 5 | [OCR](https://colab.research.google.com/github/DanielSan37/Leitor-Inteligente/blob/main/notebooks/05_ocr_tesseract.ipynb) | (caixa-preta de IA) como o Tesseract usa a imagem binária | Texto reconhecido e taxa de acerto com/sem pré-processamento |
| 6 | [Síntese de fala + filtros de áudio](https://colab.research.google.com/github/DanielSan37/Leitor-Inteligente/blob/main/notebooks/06_sintese_de_fala.ipynb) | Sinal 1D, FFT, FIR por janelamento, Butterworth IIR, resposta em frequência | Forma de onda, espectro e espectrograma antes/depois |
| 7 | Integração no Windows: [`src/main.py`](src/main.py) | Sistema completo, latência | Demonstração ao vivo com webcam |
| 8 | Melhorias futuras: ESP32-CAM | Recursos limitados, ponto fixo, filtros leves | Slide de trabalhos futuros |

---

## 5. Como rodar (resumo)

**Estudo e desenvolvimento (Google Colab):** abra o notebook da etapa pelo link na tabela acima e rode as células com Shift + Enter. Nada para instalar.

**Demonstração final (Windows, webcam e teclas):**

Veja o passo a passo completo em [`docs/instalacao.md`](docs/instalacao.md).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

---

## 6. Melhorias futuras

### 6.1 ESP32-CAM

- Câmera OV2640 + alto-falante (via DAC/I2S) em um protótipo de baixo custo.
- O ESP32 não roda Tesseract com folga, então as opções são: (a) pré-processar na placa e
  enviar a imagem binária por Wi-Fi para um servidor OCR, ou (b) usar um OCR embarcado leve.
- Filtros otimizados: FIR com coeficientes em **ponto fixo**, IIR de ordem baixa
  (biquads), que gastam pouca memória e processamento.

### 6.2 Trocar etapas clássicas por modelos de rede neural (e comparar)

Ideia para depois da entrega: substituir duas etapas do pipeline clássico por modelos treinados
e **comparar as duas abordagens**.

- **Binarização (Etapa 4) por segmentação com rede neural:** um modelo do tipo U-Net
  (RONNEBERGER et al., 2015) recebe a foto e devolve, pixel a pixel, o que é texto e o que é fundo,
  no lugar do Otsu (modo PLACA) e do limiar adaptativo (modo LIVRO).
- **Detecção de bordas e recorte da placa (Etapa 3) por um modelo de detecção:** um detector de
  texto ou de objetos (por exemplo EAST, ZHOU et al., 2017, ou um detector da família YOLO) acha
  a região da placa diretamente, no lugar de Canny + contornos + perspectiva.

**Estudo comparativo planejado** (clássico × rede neural), nas mesmas fotos:

| Critério | Como medir |
|---|---|
| Assertividade | acerto do OCR (taxa de erro por caractere) e acerto do recorte da placa |
| Custo computacional | tempo por imagem, memória e tamanho do modelo; se cabe no ESP32 (item 6.1) |

A expectativa é que as redes acertem mais em fotos difíceis (sombra forte, fundo complicado), mas
custem muito mais processamento e precisem de dados de treino; o pipeline clássico é leve e cada
passo é explicável com PDS.

---

## Ferramentas (todas gratuitas)

Python · OpenCV · NumPy · SciPy · Matplotlib · Tesseract OCR (pytesseract) · pyttsx3 · sounddevice

---

## Referências

**Livros-texto**
- GONZALEZ, R. C.; WOODS, R. E. *Processamento Digital de Imagens*. Pearson. (suavização, derivadas, Sobel, limiarização)
- RABINER, L. R.; SCHAFER, R. W. *Digital Processing of Speech Signals*. Prentice Hall, 1978. (pré-ênfase, filtragem e espectrograma de voz)

**Artigos por etapa**
- Etapa 3: CANNY, J. A Computational Approach to Edge Detection. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, v. 8, n. 6, p. 679–698, 1986.
- Etapa 4 (modo PLACA): OTSU, N. A Threshold Selection Method from Gray-Level Histograms. *IEEE Transactions on Systems, Man, and Cybernetics*, v. 9, n. 1, p. 62–66, 1979.
- Etapa 4 (modo LIVRO): SAUVOLA, J.; PIETIKÄINEN, M. Adaptive document image binarization. *Pattern Recognition*, v. 33, n. 2, p. 225–236, 2000.
- Etapa 5: SMITH, R. An Overview of the Tesseract OCR Engine. In: *International Conference on Document Analysis and Recognition (ICDAR)*, 2007.

**Leitores de texto para deficientes visuais**
- CHEN, X.; YUILLE, A. L. Detecting and Reading Text in Natural Scenes. In: *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 2004.
- YI, C.; TIAN, Y. Portable Camera-Based Assistive Text and Product Label Reading From Hand-Held Objects for Blind Persons. *IEEE/ASME Transactions on Mechatronics*, 2014.

> Observação: sistemas comerciais atuais usam redes neurais para localizar o texto. Este projeto usa de propósito o pipeline clássico, em que cada etapa é um conceito de PDS que pode ser explicado e medido.
