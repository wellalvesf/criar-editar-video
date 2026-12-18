"""Salva uma cena gerada que só tem defeito em parte dela.

uso: python conserto.py lenta cena.mp4 nova.mp4 --de-quadro 0 --ate-quadro 50 --duracao 3.8
       usa só os quadros bons [de, ate) e estica em câmera lenta até a duração pedida (mais de 2,3x fica artificial)
     python conserto.py aproximar cena.mp4 nova.mp4 --zoom 1.25 --x 0.5 --y 0.4
       corta para dentro, tirando da tela um defeito na borda (x e y: centro do novo quadro, de 0 a 1)
"""
import argparse, shutil
from pathlib import Path
from comum import ffmpeg, info, sair

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("acao", choices=["lenta", "aproximar"])
p.add_argument("entrada"); p.add_argument("saida"); p.add_argument("--de-quadro", type=int, default=0); p.add_argument("--ate-quadro", type=int)
p.add_argument("--duracao", type=float); p.add_argument("--zoom", type=float, default=1.2); p.add_argument("--x", type=float, default=.5); p.add_argument("--y", type=float, default=.5)
a = p.parse_args(); i = info(a.entrada); fps = i["fps"]
if Path(a.entrada).resolve() == Path(a.saida).resolve(): sair("use outro nome na saída: o original fica guardado")
if a.acao == "lenta":
    ate = min(a.ate_quadro or i["quadros"], i["quadros"]); bons = ate - a.de_quadro
    if bons < 12 or not a.duracao: sair("preciso de --duracao e de pelo menos 12 quadros bons")
    k = max(1.0, (a.duracao + 4 / fps) * fps / (bons - 1)); print(f"{bons} quadros bons · câmera lenta de {k:.2f}x" + ("  (ATENÇÃO: passou de 2,3x, prefira refazer a cena)" if k > 2.3 else ""))
    f = f"trim=start_frame={a.de_quadro}:end_frame={ate},setpts={k}*(PTS-STARTPTS),minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop_mode=clone:stop_duration=1,trim=duration={a.duracao + 2/fps}"
else:
    W, H = i["largura"], i["altura"]
    f = f"crop=iw/{a.zoom}:ih/{a.zoom}:(iw-ow)*{a.x}:(ih-oh)*{a.y},scale={W}:{H}:flags=lanczos,setsar=1"
ffmpeg("-i", a.entrada, "-an", "-vf", f, "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", a.saida)
m = Path(a.entrada).with_suffix(".json")
if m.exists(): shutil.copy(m, Path(a.saida).with_suffix(".json"))
print(Path(a.saida).resolve()); print(f"{info(a.saida)['duracao']:.2f}s")
