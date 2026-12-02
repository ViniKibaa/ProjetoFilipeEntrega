import java.io.ByteArrayInputStream;
import java.io.File;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import javax.sound.sampled.AudioFileFormat;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioInputStream;
import javax.sound.sampled.AudioSystem;

public class Main {

    public static void main(String[] args) {
        try {
            File arquivoEntrada = new File("../Audio Projeto.wav");
            if (!arquivoEntrada.exists()) {
                arquivoEntrada = new File("../../Audio Projeto.wav");
            }
            AudioInputStream ais = AudioSystem.getAudioInputStream(arquivoEntrada);
            AudioFormat formato = ais.getFormat();

            double sampleRate = formato.getSampleRate();
            int canais = formato.getChannels();
            byte[] bytesBrutos = ais.readAllBytes();
            ais.close();

            double[] sinalBase = bytesParaNormalizado(bytesBrutos, formato, canais);

            Efeito ganho = new Ganho(3.0);
            Efeito fade = new Fade(3000.0);
            Efeito delay = new Delay(300.0, -6.0, 2);

            double tGanho = executarESalvar(ganho, sinalBase, sampleRate, "../oo_ganho.wav");
            double tFade = executarESalvar(fade, sinalBase, sampleRate, "../oo_fade.wav");
            double tDelay = executarESalvar(delay, sinalBase, sampleRate, "../oo_delay.wav");

            RackEfeitos rack = new RackEfeitos();
            rack.adicionarEfeito(ganho);
            rack.adicionarEfeito(delay);
            rack.adicionarEfeito(fade);

            long t0Cadeia = System.nanoTime();
            double[] sinalCadeia = rack.processarCadeia(sinalBase, sampleRate);
            double tCadeia = (System.nanoTime() - t0Cadeia) / 1_000_000.0;
            salvarWav("../oo_cadeia_completa.wav", sinalCadeia, (float) sampleRate);

            System.out.printf(
                "[OO Java] Ganho: %.2f ms | Fade: %.2f ms | Delay: %.2f ms | Cadeia: %.2f ms%n",
                tGanho, tFade, tDelay, tCadeia
            );
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private static double executarESalvar(Efeito efeito, double[] entrada, double sampleRate, String caminhoSaida)
            throws Exception {
        long t0 = System.nanoTime();
        double[] processado = efeito.aplicar(entrada, sampleRate);
        double[] seguro = RackEfeitos.normalizarSeClipar(processado, 0.99);
        double tempoMs = (System.nanoTime() - t0) / 1_000_000.0;
        salvarWav(caminhoSaida, seguro, (float) sampleRate);
        return tempoMs;
    }

    private static double[] bytesParaNormalizado(byte[] bytes, AudioFormat formato, int canais) {
        int bytesPorAmostra = formato.getSampleSizeInBits() / 8;
        int totalFrames = bytes.length / (bytesPorAmostra * canais);
        double[] saida = new double[totalFrames];

        ByteBuffer buffer = ByteBuffer.wrap(bytes);
        if (!formato.isBigEndian()) {
            buffer.order(ByteOrder.LITTLE_ENDIAN);
        }

        for (int frame = 0; frame < totalFrames; frame++) {
            double somaCanais = 0.0;
            for (int c = 0; c < canais; c++) {
                double amostraNorm = 0.0;
                if (bytesPorAmostra == 2) {
                    short val = buffer.getShort();
                    amostraNorm = val / 32768.0;
                } else if (bytesPorAmostra == 1) {
                    int val = buffer.get() & 0xFF;
                    amostraNorm = (val - 128) / 128.0;
                }
                somaCanais += amostraNorm;
            }
            saida[frame] = somaCanais / canais;
        }
        return saida;
    }

    private static void salvarWav(String caminhoSaida, double[] amostras, float sampleRate) throws Exception {
        byte[] pcmBytes = new byte[amostras.length * 2];
        ByteBuffer buffer = ByteBuffer.wrap(pcmBytes).order(ByteOrder.LITTLE_ENDIAN);

        for (double s : amostras) {
            double limitado = Math.max(-1.0, Math.min(1.0, s));
            short val = (short) Math.round(limitado * 32767.0);
            buffer.putShort(val);
        }

        AudioFormat formatoSaida = new AudioFormat(sampleRate, 16, 1, true, false);
        ByteArrayInputStream bais = new ByteArrayInputStream(pcmBytes);
        AudioInputStream aisSaida = new AudioInputStream(bais, formatoSaida, amostras.length);
        AudioSystem.write(aisSaida, AudioFileFormat.Type.WAVE, new File(caminhoSaida));
        aisSaida.close();
    }
}
