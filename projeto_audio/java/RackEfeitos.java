import java.util.ArrayList;
import java.util.List;

public class RackEfeitos {
    private final List<Efeito> efeitos = new ArrayList<>();

    public void adicionarEfeito(Efeito efeito) {
        efeitos.add(efeito);
    }

    public double[] processarCadeia(double[] sinalBase, double sampleRate) {
        double[] atual = sinalBase.clone();
        for (Efeito efeito : efeitos) {
            atual = efeito.aplicar(atual, sampleRate);
        }
        return normalizarSeClipar(atual, 0.99);
    }

    public static double[] normalizarSeClipar(double[] sinal, double limite) {
        double pico = 0.0;
        for (double s : sinal) {
            double abs = Math.abs(s);
            if (abs > pico) {
                pico = abs;
            }
        }
        if (pico <= limite || pico == 0.0) {
            return sinal;
        }
        double fator = limite / pico;
        double[] normalizado = new double[sinal.length];
        for (int i = 0; i < sinal.length; i++) {
            normalizado[i] = sinal[i] * fator;
        }
        return normalizado;
    }
}
