public class Fade extends Efeito {
    private final double duracaoMs;

    public Fade(double duracaoMs) {
        this.duracaoMs = duracaoMs;
    }

    @Override
    public double[] aplicar(double[] entrada, double sampleRate) {
        int n = entrada.length;
        double[] saida = new double[n];
        int amostrasFade = (int) Math.round((duracaoMs / 1000.0) * sampleRate);
        int tam = Math.min(amostrasFade, n / 2);

        for (int i = 0; i < n; i++) {
            double rampa = 1.0;
            if (tam > 0 && i < tam) {
                rampa = i / (double) tam;
            } else if (tam > 0 && i >= n - tam) {
                rampa = (n - 1 - i) / (double) tam;
            }
            saida[i] = entrada[i] * rampa;
        }
        return saida;
    }
}
