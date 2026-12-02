import time
import numpy as np
from scipy.io import wavfile

# 1. Leitura e normalização do áudio original (44.100 Hz, mono)
sr, dados = wavfile.read("Audio Projeto.wav")
sinal_base = dados.astype(np.float64) / 32768.0
num_amostras = len(sinal_base)

# --- EFEITO 1: Ganho (+3 dB) ---
t0 = time.perf_counter()
fator_ganho = 10 ** (3.0 / 20.0)
sinal_ganho = np.zeros(num_amostras, dtype=np.float64)
for i in range(num_amostras):
    amostra = sinal_base[i] * fator_ganho
    if amostra > 1.0:
        amostra = 1.0
    elif amostra < -1.0:
        amostra = -1.0
    sinal_ganho[i] = amostra
t_ganho = (time.perf_counter() - t0) * 1000
wavfile.write("imperativo_ganho.wav", sr, np.round(sinal_ganho * 32767.0).astype(np.int16))

# --- EFEITO 2: Fade In (3000 ms) e Fade Out (3000 ms) ---
t0 = time.perf_counter()
amostras_fade = int(3.0 * sr)  # 132.300 amostras
sinal_fade = sinal_base.copy()
for i in range(amostras_fade):
    fator_in = i / amostras_fade
    sinal_fade[i] *= fator_in
    fator_out = i / amostras_fade
    sinal_fade[num_amostras - 1 - i] *= fator_out
t_fade = (time.perf_counter() - t0) * 1000
wavfile.write("imperativo_fade.wav", sr, np.round(sinal_fade * 32767.0).astype(np.int16))

# --- EFEITO 3: Delay (300 ms, -6 dB, 2 ecos) ---
t0 = time.perf_counter()
atraso_amostras = int(0.3 * sr)  # 13.230 amostras
atenuacao = 10 ** (-6.0 / 20.0)
sinal_delay = np.zeros(num_amostras + 2 * atraso_amostras, dtype=np.float64)
for i in range(num_amostras):
    sinal_delay[i] += sinal_base[i]
    sinal_delay[i + atraso_amostras] += sinal_base[i] * atenuacao
    sinal_delay[i + 2 * atraso_amostras] += sinal_base[i] * (atenuacao ** 2)
sinal_delay = np.clip(sinal_delay, -1.0, 1.0)
t_delay = (time.perf_counter() - t0) * 1000
wavfile.write("imperativo_delay.wav", sr, np.round(sinal_delay * 32767.0).astype(np.int16))

print(f"[Imperativo] Ganho: {t_ganho:.2f} ms | Fade: {t_fade:.2f} ms | Delay: {t_delay:.2f} ms")