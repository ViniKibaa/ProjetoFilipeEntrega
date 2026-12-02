public class Delay extends Efeito {
    private final double atrasoMs;
    private final double decaimentoDb;
    private final int numEcos;

    public Delay(double atrasoMs, double decaimentoDb, int numEcos) {
        this.atrasoMs = atrasoMs;
        this.decaimentoDb = decaimentoDb;
        this.numEcos = numEcos;
    }

    @Override
    public double[] aplicar(double[] entrada, double sampleRate) {
        int n = entrada.length;
        int atrasoAmostras = Math.max(1, (int) Math.round((atrasoMs / 1000.0) * sampleRate));
        double fatorEco = Math.pow(10.0, decaimentoDb / 20.0);
        double[] saida = new double[n + atrasoAmostras * numEcos];

        System.arraycopy(entrada, 0, saida, 0, n);
        for (int eco = 1; eco <= numEcos; eco++) {
            int deslocamento = eco * atrasoAmostras;
            double atenuacao = Math.pow(fatorEco, eco);
            for (int i = 0; i < n; i++) {
                saida[deslocamento + i] += entrada[i] * atenuacao;
            }
        }
        return saida;
    }
}
