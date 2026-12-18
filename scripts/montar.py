"""Monta o projeto de edição do HyperFrames (pasta <projeto>/edicao) a partir do projeto.json.

uso: python montar.py <projeto> [--final]
Cada cena usa, nesta ordem: o take "aprovado", o "video" (gravação pronta) ou a "imagem" com zoom lento.
--final amplia os takes gerados para o tamanho de entrega. Só o que está entre as marcas SKILL é reescrito:
o que for acrescentado à mão no index.html, fora delas, fica.
"""
import argparse, html, json, os, re, shutil
from pathlib import Path
from comum import HYPERFRAMES, ffmpeg, info, ler_projeto, sair

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("projeto"); p.add_argument("--final", action="store_true")
a = p.parse_args(); raiz, proj = ler_projeto(a.projeto); ed = raiz / "edicao"; W, H = proj.get("largura", 1920), proj.get("altura", 1080)
(ed / "assets").mkdir(parents=True, exist_ok=True); total = proj.get("duracao") or max(c["fim"] for c in proj["cenas"])

def por(origem, nome):
    """Coloca o arquivo em assets sem ocupar espaço de novo quando dá (hard link)."""
    origem = origem if origem.is_absolute() else raiz / origem
    if not origem.exists(): sair(f"arquivo não encontrado: {origem}")
    d = ed / "assets" / (nome + origem.suffix.lower()); d.unlink(missing_ok=True)
    try: os.link(origem, d)
    except OSError: shutil.copy2(origem, d)
    return f"assets/{d.name}"

def ampliar(src, meta):
    d = raiz / "takes_hd" / f"{src.stem}_{W}x{H}.mp4"; d.parent.mkdir(exist_ok=True)
    if not d.exists() or d.stat().st_mtime < src.stat().st_mtime:
        # o LTX do Mac grava em bt601 sem avisar; sem converter, a pele muda de cor
        cor = ":in_color_matrix=bt601:out_color_matrix=bt709" if meta.get("programa") == "apple" else ":out_color_matrix=bt709"
        t = d.with_suffix(".tmp.mp4")
        ffmpeg("-i", src, "-an", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos+accurate_rnd{cor},crop={W}:{H},cas=0.35", "-c:v", "libx264", "-crf", "11", "-g", "12",
               "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", t); t.replace(d)
    return d

corpo, anim, falta = [], [], []
def tempo(i, f): return f'data-start="{i:.3f}" data-duration="{f - i:.3f}"'
for c in proj["cenas"]:
    i, f, id_ = c["inicio"], c["fim"], c["id"]; foco = f'object-position:{html.escape(c["foco"])};' if c.get("foco") else ""
    if c.get("aprovado") or c.get("video"):
        if c.get("aprovado"):
            src = raiz / "takes" / c["aprovado"]
            if not src.exists(): sair(f"{id_}: take aprovado não existe: {src}")
            m = src.with_suffix(".json"); m = json.loads(m.read_text(encoding="utf-8")) if m.exists() else {}
            de = c.get("de", i - m["som_inicio"] if "som_inicio" in m else 0); nome, cls, som = id_, "cena gerada", False
            if a.final: src = ampliar(src, m)
        else:
            src = Path(c["video"]); src = src if src.is_absolute() else raiz / src; de, cls = c.get("de", 0), "cena"
            nome = "v-" + re.sub(r"[^A-Za-z0-9-]+", "-", src.stem); som = c.get("som", True) and src.exists() and info(src)["som"]
        sobra = info(src)["duracao"] - de - (f - i)
        if sobra < -0.06: sair(f"{id_}: faltam {-sobra:.2f}s de vídeo para cobrir a cena ({src.name})")
        corpo.append(f'<video id="{id_}" class="clip {cls}" src="{por(src, nome)}" {"" if som else "muted "}playsinline {"data-has-audio=" + chr(34) + "true" + chr(34) + " " if som else ""}{tempo(i, f)} data-media-start="{de:.3f}" data-track-index="1" style="z-index:1;{foco}"></video>')
    elif c.get("imagem"):
        z = c.get("zoom", 1.06)
        if c.get("prompt"): falta.append(id_)
        corpo.append(f'<div id="{id_}" class="clip" {tempo(i, f)} data-track-index="1" style="position:absolute;inset:0;overflow:hidden;z-index:1"><img id="{id_}-img" class="cena" src="{por(Path(c["imagem"]), id_)}" alt="" style="{foco}"></div>')
        anim.append(f'tl.fromTo("#{id_}-img", {{ scale: 1 }}, {{ scale: {z}, duration: {f - i:.3f}, ease: "none" }}, {i:.3f});')
    elif c.get("tipo") != "livre": sair(f"{id_}: sem take aprovado, video ou imagem (use \"tipo\": \"livre\" para uma cena feita à mão no HTML)")

u = min(W, H) / 1080  # escala dos textos
for k, t in enumerate(proj.get("textos", [])):
    pos = {"topo": f"top:{H*.09:.0f}px", "centro": "top:50%;transform:translateY(-50%)", "baixo": f"bottom:{H*.12:.0f}px"}.get(t.get("posicao", "centro")) or sair(f"texto {k+1}: posicao é topo, centro ou baixo")
    corpo.append(f'<div id="texto-{k}" class="clip texto" {tempo(t["inicio"], t["fim"])} data-track-index="4" style="z-index:4;{pos}"><div id="texto-{k}-in" style="font-size:{t.get("tamanho", 90)*u:.0f}px;color:{html.escape(t.get("cor", "#fff"))}">{html.escape(t["texto"]).replace(chr(10), "<br>")}</div></div>')
    e = min(.4, (t["fim"] - t["inicio"]) / 3)
    anim.append(f'tl.fromTo("#texto-{k}-in", {{ opacity: 0, y: {24*u:.0f} }}, {{ opacity: 1, y: 0, duration: {e:.2f}, ease: "power2.out" }}, {t["inicio"]:.3f});')
    anim.append(f'tl.to("#texto-{k}-in", {{ opacity: 0, duration: {e:.2f}, ease: "power1.in" }}, {t["fim"] - e:.3f});')

L = proj.get("legenda")
if L:
    arq = raiz / L["palavras"]
    if not arq.exists(): sair(f"legenda: {arq} não existe (faça com audio.py transcrever)")
    ps = [x for x in json.loads(arq.read_text(encoding="utf-8")) if x["inicio"] < total]; g, b = [], []
    for x in ps:
        if b and (len(b) >= L.get("max_palavras", 4) or x["inicio"] - b[-1]["fim"] > .5 or b[-1]["palavra"][-1] in ".?!,"): g.append(b); b = []
        b.append(x)
    if b: g.append(b)
    for k, b in enumerate(g):
        prox = g[k+1][0]["inicio"] if k + 1 < len(g) else total
        ini = b[0]["inicio"]; fim = min(max(b[-1]["fim"] + .15, ini + .35), prox, total)
        if fim - ini < .05: continue
        corpo.append(f'<div id="leg-{k}" class="clip legenda" {tempo(ini, fim)} data-track-index="5" data-track-kind="captions" style="z-index:5"><span>{html.escape(" ".join(x["palavra"] for x in b))}</span></div>')

sons = list(proj.get("sons", []))
if proj.get("audio"): sons.insert(0, {"arquivo": proj["audio"], "inicio": 0, "volume": proj.get("audio_volume", 1)})
for k, s in enumerate(sons):
    src = raiz / s["arquivo"]; d = min(s.get("duracao") or info(src)["duracao"] - s.get("de", 0), total - s["inicio"])
    corpo.append(f'<audio id="som-{k}" src="{por(src, f"som-{k}")}" {tempo(s["inicio"], s["inicio"] + d)} data-media-start="{s.get("de", 0)}" data-track-index="{10 + k}" data-volume="{s.get("volume", 1)}"></audio>')

css = f"""* {{ margin:0; padding:0; box-sizing:border-box }} html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#000; font-family:"Inter", sans-serif }}
      .cena {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; object-fit:cover }}
      .texto {{ position:absolute; left:8%; right:8%; text-align:center; font-weight:600; line-height:1.1; text-shadow:0 2px {30*u:.0f}px rgba(0,0,0,.65) }}
      .legenda {{ position:absolute; left:10%; right:10%; bottom:{H*(.2 if H > W else .09):.0f}px; text-align:center; font-size:{(L or {}).get("tamanho", 84 if H > W else 58)*u:.0f}px; font-weight:800; line-height:1.15; color:{(L or {}).get("cor", "#fff")}; -webkit-text-stroke:{8*u:.0f}px #000; paint-order:stroke fill }}"""
idx = ed / "index.html"
if not idx.exists():
    idx.write_text(f"""<!DOCTYPE html>
<html lang="{proj.get("idioma", "pt-BR")}">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width={W}, height={H}">
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      /* SKILL-CSS:INICIO */ /* SKILL-CSS:FIM */
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="0" data-width="{W}" data-height="{H}">
      <!-- SKILL:INICIO --><!-- SKILL:FIM -->
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      /* SKILL-ANIM:INICIO */ /* SKILL-ANIM:FIM */
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""", encoding="utf-8")
    (ed / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}}, indent=2), encoding="utf-8")
    (ed / "package.json").write_text(json.dumps({"name": "edicao", "private": True, "scripts": {"dev": f"npx --yes hyperframes@{HYPERFRAMES} preview"}}, indent=2), encoding="utf-8")
s = idx.read_text(encoding="utf-8")
for ab, fe, novo in (("/* SKILL-CSS:INICIO */", "/* SKILL-CSS:FIM */", css), ("<!-- SKILL:INICIO -->", "<!-- SKILL:FIM -->", "\n      ".join(corpo)), ("/* SKILL-ANIM:INICIO */", "/* SKILL-ANIM:FIM */", "\n      ".join(anim))):
    if ab not in s or fe not in s: sair(f"a marca {ab} sumiu do index.html")
    x, r = s.split(ab, 1); _, y = r.split(fe, 1); s = f"{x}{ab}\n      {novo}\n      {fe}{y}"
s = re.sub(r'(data-composition-id="main"[^>]*?data-duration=")[^"]*(" data-width=")\d+(" data-height=")\d+', lambda m: f"{m[1]}{total:.3f}{m[2]}{W}{m[3]}{H}", s, count=1)
idx.write_text(s, encoding="utf-8")
cs = sorted(proj["cenas"], key=lambda c: c["inicio"])
for x, y in zip(cs, cs[1:]):
    if y["inicio"] - x["fim"] > .02: print(f"aviso: buraco preto de {x['fim']:.2f}s a {y['inicio']:.2f}s (entre {x['id']} e {y['id']})")
    if x["fim"] - y["inicio"] > .02: print(f"aviso: {x['id']} e {y['id']} se sobrepõem")
print(f"{ed} · {len(cs)} cenas · {total:.2f}s · {W}x{H}" + (f" · ainda só com a foto: {' '.join(falta)}" if falta else ""))
