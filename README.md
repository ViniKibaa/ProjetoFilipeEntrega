# Processamento Digital de Sinais (PDS) — Efeitos em Áudio WAV

Projeto acadêmico de **Processamento Digital de Sinais (PDS)** (6º Período de Ciência da Computação — Uninassau Paulista) para processamento de arquivos de áudio `.wav` (`44.100 Hz`, mono, 16 bits) em **Python** (com validação visual frente ao **Audacity**) e implementação complementar em **Java**.

## Parâmetros dos Efeitos
* **Arquivo base:** `Audio Projeto.wav` (`44.100 Hz`, mono, 16-bit PCM)
* **Ganho:** `+3 dB` (fator linear $\approx 1,4125$, com saturação no intervalo $[-1,0; 1,0]$)
* **Fade In / Fade Out:** `3.000 ms` (`3 s` / `132.300` amostras no início e no fim)
* **Delay:** atraso de `300 ms` (`13.230` amostras), atenuação de `-6 dB` ($\approx 0,5012$) e `2` ecos

## Versões e Estrutura do Projeto
* **Python — Paradigma Imperativo (`imperativo.py`):** iteração explícita amostra a amostra com mutação de estado e geração das saídas individuais (`imperativo_ganho.wav`, `imperativo_fade.wav`, `imperativo_delay.wav`).
* **Python — Paradigma Funcional (`funcional.py`):** funções puras, operações vetorizadas com `numpy` e composição/cadeia de efeitos (`funcional_ganho.wav`, `funcional_fade.wav`, `funcional_delay.wav`, `funcional_cadeia_completa.wav`).
* **Java — Paradigma Orientado a Objetos (`java/`):** classes `Efeito.java`, `Ganho.java`, `Fade.java`, `Delay.java`, `RackEfeitos.java` e `Main.java` para execução individual e encadeada dos efeitos.

## Como Rodar

### Versões em Python
1. Acesse a pasta do projeto no terminal:
   ```bash
   cd projeto_audio
   ```
2. Instale as dependências necessárias (`numpy` e `scipy`):
   ```bash
   pip install numpy scipy
   ```
3. Execute os scripts:
   ```bash
   python imperativo.py
   python funcional.py
   ```

### Versão em Java (Orientada a Objetos)
1. Acesse a pasta dos arquivos Java:
   ```bash
   cd projeto_audio/java
   ```
2. Compile os arquivos-fonte:
   ```bash
   javac *.java
   ```
3. Execute a classe principal:
   ```bash
   java Main
   ```