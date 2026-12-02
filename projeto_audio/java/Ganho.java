public class Ganho extends Efeito {
    private final double fatorLinear;

    public Ganho(double ganhoDb) {
        this.fatorLinear = Math.pow(10.0, ganhoDb / 20.0);
    }

    @Override
    public double[] aplicar(double[] entrada, double sampleRate) {
        double[] saida = new double[entrada.length];
        for (int i = 0; i < entrada.length; i++) {
            saida[i] = entrada[i] * fatorLinear;
        }
        return saida;
    }
}
