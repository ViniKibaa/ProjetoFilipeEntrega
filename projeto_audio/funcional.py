from functools import reduce
import time
import numpy as np
from scipy.io import wavfile


def compose(*funcoes):
    """Combina funções da esquerda para a direita: compose(f, g, h)(x) == h(g(f(x)))."""
    return reduce(lambda acc, fn: lambda x: fn(acc(x)), funcoes, lambda x: x)


def ler_audio_normalizado(caminho_arquivo):
    """Lê um WAV mono e devolve (sample_rate, sinal_float64_entre_-1_e_1)."""
    sr, dados = wavfile.read(caminho_arquivo)
    sinal_mono = dados[:, 0] if dados.ndim > 1 else dados
    max_int = float(np.iinfo(dados.dtype).max) if np.issubdtype(dados.dtype, np.integer) else 1.0
    sinal_float = sinal_mono.astype(np.float64) / max_int
    return sr, sinal_float


def guardar_audio_wav(caminho_arquivo, sr, sinal):
    """Converte sinal float64 (-1.0 a 1.0) para int16 e grava o ficheiro WAV."""
    sinal_limitado = np.clip(sinal, -1.0, 1.0)
    dados_int16 = (sinal_limitado * 32767.0).astype(np.int16)
    wavfile.write(caminho_arquivo, sr, dados_int16)


def encontrar_pico(sinal):
    """Usa reduce para encontrar o maior valor absoluto (pico) do sinal."""
    if len(sinal) == 0:
        return 0.0
    return float(reduce(lambda maior, amostra: max(maior, abs(float(amostra))), sinal, 0.0))


def normalizar_se_clipar(sinal, limite=0.99):
    """Evita distorção (clipping) escalando apenas se o pico ultrapassar o limite."""
    pico = encontrar_pico(sinal)
    if pico <= limite or pico == 0.0:
        return sinal
    fator = limite / pico
    return np.fromiter(map(lambda x: float(x) * fator, sinal), dtype=np.float64, count=len(sinal))


def criar_ganho(ganho_db):
    """Retorna uma função pura de ganho usando map."""
    fator = 10.0 ** (ganho_db / 20.0)

    def aplicar_ganho(sinal):
        transformadas = map(lambda amostra: float(amostra) * fator, sinal)
        return np.fromiter(transformadas, dtype=np.float64, count=len(sinal))

    return aplicar_ganho


def criar_fade(sr, duracao_ms=3000.0):
    """Retorna uma função pura de fade in e fade out sem mutar o sinal original."""
    amostras_fade = min(int(round((duracao_ms / 1000.0) * sr)), 0)
    amostras_fade = int(round((duracao_ms / 1000.0) * sr))

    def aplicar_fade(sinal):
        n = len(sinal)
        if n == 0 or amostras_fade <= 0:
            return np.array(sinal, dtype=np.float64, copy=True)

        tam = min(amostras_fade, n // 2)
        indices_e_amostras = enumerate(sinal)

        def ponderar(par):
            idx, amostra = par
            ganho_rampa = 1.0
            if tam > 0 and idx < tam:
                ganho_rampa = idx / float(tam)
            elif tam > 0 and idx >= n - tam:
                ganho_rampa = (n - 1 - idx) / float(tam)
            return float(amostra) * ganho_rampa

        return np.fromiter(map(ponderar, indices_e_amostras), dtype=np.float64, count=n)

    return aplicar_fade


def criar_delay(sr, atraso_ms=300.0, decaimento_db=-6.0, num_ecos=2):
    """Retorna uma função pura de delay com múltiplos ecos."""
    atraso_amostras = max(1, int(round((atraso_ms / 1000.0) * sr)))
    fator_eco = 10.0 ** (decaimento_db / 20.0)

    def aplicar_delay(sinal):
        n = len(sinal)
        total_amostras = n + atraso_amostras * num_ecos
        acumulador = np.zeros(total_amostras, dtype=np.float64)
        acumulador[:n] = sinal

        for eco in range(1, num_ecos + 1):
            deslocamento = eco * atraso_amostras
            atenuacao = fator_eco ** eco
            acumulador[deslocamento:deslocamento + n] += sinal * atenuacao

        return acumulador

    return aplicar_delay


def medir_efeito(nome, funcao_efeito, sinal_entrada, sr, ficheiro_saida):
    """Executa um efeito puro, mede o tempo em ms, normaliza e grava o WAV."""
    t0 = time.perf_counter()
    resultado = funcao_efeito(sinal_entrada)
    resultado_seguro = normalizar_se_clipar(resultado)
    tempo_ms = (time.perf_counter() - t0) * 1000.0
    guardar_audio_wav(ficheiro_saida, sr, resultado_seguro)
    return resultado_seguro, tempo_ms


def main():
    caminho_base = "Audio Projeto.wav"
    sr, sinal_base = ler_audio_normalizado(caminho_base)

    efeito_ganho = criar_ganho(ganho_db=3.0)
    efeito_fade = criar_fade(sr=sr, duracao_ms=3000.0)
    efeito_delay = criar_delay(sr=sr, atraso_ms=300.0, decaimento_db=-6.0, num_ecos=2)

    _, t_ganho = medir_efeito("Ganho", efeito_ganho, sinal_base, sr, "funcional_ganho.wav")
    _, t_fade = medir_efeito("Fade", efeito_fade, sinal_base, sr, "funcional_fade.wav")
    _, t_delay = medir_efeito("Delay", efeito_delay, sinal_base, sr, "funcional_delay.wav")

    cadeia_completa = compose(efeito_ganho, efeito_delay, efeito_fade)
    t0_cadeia = time.perf_counter()
    sinal_composto = normalizar_se_clipar(cadeia_completa(sinal_base))
    t_cadeia = (time.perf_counter() - t0_cadeia) * 1000.0
    guardar_audio_wav("funcional_cadeia_completa.wav", sr, sinal_composto)

    print(
        f"[Funcional] Ganho: {t_ganho:.2f} ms | Fade: {t_fade:.2f} ms | "
        f"Delay: {t_delay:.2f} ms | Cadeia (compose): {t_cadeia:.2f} ms"
    )


if __name__ == "__main__":
    main()