"""Som: separar voz, transcrever com o tempo de cada palavra e achar pausas.

uso: python audio.py separar musica.mp3 --saida audio/voz          → vocals.wav e no_vocals.wav
     python audio.py transcrever video.mp4 --idioma pt --saida palavras.json   (cria também o .srt)
     python audio.py pausas video.mp4 --min 0.4 --saida cortes.json  → trechos a manter, para o cortar.py
"""
import argparse, json, re, shutil, tempfile
from pathlib import Path
from comum import achar, base, ffanalisa, ffmpeg, info, nvidia, py_venv, rodar, sair

PY = py_venv(base() / "tools" / "audio-venv")
MODELO_CPP = base() / "models" / "whisper" / "ggml-large-v3.bin"

def py_audio():
    if PY.exists(): return PY
    sair("a parte de áudio não está instalada. Rode: python instalar.py instalar --com audio")

AVISO = "na primeira vez o modelo é baixado da internet ({}); parece parado, mas está baixando"

def separar(a):
    print("separando a voz · " + AVISO.format("uns 330 MB"), flush=True)
    out = Path(a.saida or "voz"); out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        wav = Path(t) / "som.wav"; ffmpeg("-i", a.arquivo, "-vn", "-ac", "2", "-ar", "44100", wav)
        aparelho = "cuda" if nvidia() and "True" in rodar([py_audio(), "-c", "import torch; print(torch.cuda.is_available())"]).stdout else "cpu"  # na placa do Mac o Demucs quebra
        rodar([py_audio(), "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs_ft", "-d", aparelho, "-o", t, wav])
        for n in ("vocals.wav", "no_vocals.wav"):
            shutil.move(str(Path(t) / "htdemucs_ft" / "som" / n), str(out / n)); print((out / n).resolve())

FASTER = r"""
import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[2], device="auto", compute_type="auto")
s, _ = m.transcribe(sys.argv[1], language=None if sys.argv[3] == "auto" else sys.argv[3], word_timestamps=True, vad_filter=True)
print(json.dumps([{"palavra": w.word.strip(), "inicio": round(w.start, 3), "fim": round(w.end, 3)} for g in s for w in g.words]))
"""

def transcrever(a):
    with tempfile.TemporaryDirectory() as t:
        wav = Path(t) / "som.wav"; ffmpeg("-i", a.arquivo, "-vn", "-ac", "1", "-ar", "16000", wav)
        if a.motor != "faster" and achar("whisper-cli") and MODELO_CPP.exists():
            rodar(["whisper-cli", "-m", MODELO_CPP, "-l", a.idioma, "-ml", "1", "-sow", "-oj", "-of", Path(t) / "r", "-f", wav])
            d = json.loads((Path(t) / "r.json").read_text(encoding="utf-8", errors="replace"))
            ps = [{"palavra": s["text"].strip(), "inicio": s["offsets"]["from"] / 1000, "fim": s["offsets"]["to"] / 1000} for s in d["transcription"]]
        else:
            print("transcrevendo · " + AVISO.format("large-v3: 3 GB, medium: 1,5 GB, small: 500 MB"), flush=True)
            ps = json.loads(rodar([py_audio(), "-c", FASTER, wav, a.modelo, a.idioma]).stdout.strip().splitlines()[-1])
    ps = [p for p in ps if p["palavra"] and not re.fullmatch(r"[\[(♪].*", p["palavra"])]
    if not ps: sair("nenhuma fala encontrada")
    out = Path(a.saida or Path(a.arquivo).with_suffix(".palavras.json")); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(ps, ensure_ascii=False, indent=0), encoding="utf-8")
    def h(s): ms = round(s * 1000); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
    blocos, b = [], []
    for p in ps:
        if b and (len(b) >= 7 or p["inicio"] - b[-1]["fim"] > 0.6 or b[-1]["palavra"][-1] in ".?!"): blocos.append(b); b = []
        b.append(p)
    blocos.append(b)
    out.with_suffix(".srt").write_text("\n".join(f"{k}\n{h(b[0]['inicio'])} --> {h(b[-1]['fim'])}\n{' '.join(p['palavra'] for p in b)}\n" for k, b in enumerate(blocos, 1)), encoding="utf-8")
    print(out.resolve())
    for b in blocos: print(f"{b[0]['inicio']:8.2f} {b[-1]['fim']:8.2f}  {' '.join(p['palavra'] for p in b)}")

def pausas(a):
    i = info(a.arquivo); d = min(i["duracao"], i["som_duracao"])  # o som pode acabar antes da imagem
    if not i["som"]: sair("esse vídeo não tem som")
    if a.limite is None:  # limiar entre o volume da fala e o ruído de fundo da própria gravação
        v = sorted(float(x) for x in re.findall(r"RMS_level=(-?\d+\.?\d*)", ffanalisa("-i", a.arquivo, "-vn", "-af",
              "aresample=48000,asetnsamples=2400,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level")))
        if not v: sair("não consegui medir o volume; passe --limite -35")
        ruido, fala = v[len(v) // 20], v[int(len(v) * .9)]
        a.limite = max(-60.0, ruido + (fala - ruido) * 0.35)
    e = ffanalisa("-i", a.arquivo, "-vn", "-af", f"silencedetect=n={a.limite:.1f}dB:d={a.min}")
    ini = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", e)]; fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)]
    if len(fim) < len(ini): fim.append(d)
    manter, t = [], 0.0
    for s, f in zip(ini, fim):
        s = max(0.0, s); ate = s + a.folga
        if s > 0.05 and ate - t > 0.1: manter.append([round(t, 3), round(min(ate, d), 3)])
        t = d if f >= d - 0.05 else max(0.0, f - a.folga)
    if d - t > a.folga + 0.1: manter.append([round(t, 3), round(d, 3)])
    out = Path(a.saida or Path(a.arquivo).with_suffix(".cortes.json")); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"fonte": str(Path(a.arquivo).resolve()), "manter": manter}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(out.resolve()); print(f"limite {a.limite:.1f} dB · {len(ini)} pausas · de {d:.1f}s para {sum(f - s for s, f in manter):.1f}s")

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True)
x = s.add_parser("separar"); x.add_argument("arquivo"); x.add_argument("--saida"); x.set_defaults(f=separar)
x = s.add_parser("transcrever"); x.add_argument("arquivo"); x.add_argument("--idioma", default="pt"); x.add_argument("--saida")
x.add_argument("--modelo", default="large-v3", help="só no faster-whisper: small, medium, large-v3"); x.add_argument("--motor", choices=["auto", "faster"], default="auto"); x.set_defaults(f=transcrever)
x = s.add_parser("pausas"); x.add_argument("arquivo"); x.add_argument("--min", type=float, default=0.4); x.add_argument("--folga", type=float, default=0.08)
x.add_argument("--limite", type=float, help="dB; sem isso, mede sozinho"); x.add_argument("--saida"); x.set_defaults(f=pausas)
a = p.parse_args()
if not Path(a.arquivo).exists(): sair(f"arquivo não encontrado: {a.arquivo}")
a.f(a)
