"""Generate Indonesian voice-over (edge-tts), fit each line to its scene slot,
duck the music under the voice, and mux the final video.

  python voice.py            -> out/VIDENTI_Promo_30s_narasi.mp4
  python voice.py Gadis      -> use the female voice instead
"""
import asyncio, os, subprocess, sys, wave
import numpy as np
import edge_tts, imageio_ffmpeg

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
VO = os.path.join(OUT, "vo"); os.makedirs(VO, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100
VOICE = f"id-ID-{sys.argv[1] if len(sys.argv) > 1 else 'Ardi'}Neural"

# (start sec, latest end sec, text) — synced to the scenes in index.html
LINES = [
    (0.25, 3.0, "Titip absen? Pakai foto teman?"),
    (3.05, 4.4, "Tidak di Videnti!"),
    (4.6, 10.0, "Dengan Face Anti-Spoofing, foto cetak, layar HP, sampai video rekaman, langsung ditolak."),
    (10.4, 16.6, "Wajah asli? Cukup ikuti instruksi gerak yang diacak, dan absensi langsung berhasil, lengkap dengan validasi lokasi."),
    (17.0, 22.4, "Satu aplikasi untuk bos dan karyawan. Absen wajah, slip gaji, izin, hingga bonus."),
    (22.9, 27.0, "Semuanya terpantau real-time, lewat dashboard web yang tersentralisasi."),
    (27.6, 32.2, "Videnti. Wajah asli, absensi pasti. Download sekarang!"),
]


def load(path):
    raw = subprocess.run([FF, "-loglevel", "error", "-i", path, "-f", "s16le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<i2").reshape(-1, 2).astype(np.float64) / 32768


def trim(x, thr=0.01):
    idx = np.where(np.abs(x).max(1) > thr)[0]
    return x[max(idx[0] - 200, 0): idx[-1] + 2000] if len(idx) else x


async def synth(text, rate, path):
    await edge_tts.Communicate(text, VOICE, rate=f"{rate:+d}%", pitch="+0Hz").save(path)


def make_line(i, text, budget):
    rate = 5
    for _ in range(8):
        p = os.path.join(VO, f"line{i}.mp3")
        asyncio.run(synth(text, rate, p))
        x = trim(load(p))
        dur = len(x) / SR
        if dur <= budget or rate >= 45:
            print(f"line {i}: {dur:.2f}s / {budget:.2f}s  rate {rate:+d}%")
            return x
        rate += max(5, int((dur / budget - 1) * 100) + 2)
    return x


def main():
    music = load(os.path.join(OUT, "soundtrack.wav"))
    n = len(music)
    voice = np.zeros_like(music)
    for i, (start, end, text) in enumerate(LINES):
        x = make_line(i, text, end - start)
        a = int(start * SR); b = min(n, a + len(x))
        voice[a:b] += x[: b - a]
    # ducking envelope: music down to 35% while the voice talks
    act = (np.abs(voice).max(1) > 0.01).astype(float)
    win = int(0.25 * SR)
    act = np.convolve(act, np.ones(win) / win, "same") > 0.001
    g = np.where(act, 0.35, 1.0)
    k = int(0.12 * SR); g = np.convolve(g, np.ones(k) / k, "same")
    voice *= 1.0 / max(1e-6, np.abs(voice).max()) * 0.95
    mix = music * g[:, None] * 0.9 + voice
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix *= 0.95 / np.abs(mix).max()
    wav = os.path.join(OUT, "soundtrack_narasi.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype("<i2").tobytes())
    final = os.path.join(OUT, "VIDENTI_Promo_30s_narasi.mp4")
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", os.path.join(OUT, "videnti_silent.mp4"), "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    print("wrote", final)


if __name__ == "__main__":
    main()
