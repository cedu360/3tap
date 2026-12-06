# Importa a fila de 14 dias do Muse (JSON com data, hora, tipo, gancho, legenda, cta...) para a fila.json do robô.
# O JSON do Muse só traz texto; este script desenha a arte de cada post (1080x1350, texto no visual do 3Tap, sem foto)
# e põe o item na fila com "data" e "turno": ele só sai naquele dia e naquele turno (o robô não guarda para depois).
# Item com campos entre colchetes ([nome], [número]...) ou que o plano manda publicar só com dado real (agenda, caso, procura)
# entra com "aprovado": false e "falta" dizendo o que falta. Reimportar troca a versão anterior dos itens muse-*.
# Uso: python3 instagram/muse.py <arquivo-ou-link-do-json> [--teste]
import json, os, re, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(AQUI, "kit")
LARANJA, AMARELO, BRANCO = (255, 106, 0), (255, 178, 31), (255, 255, 255)
FUNDOS = [((16, 20, 31), (40, 24, 12)), ((255, 106, 0), (200, 50, 0)), ((14, 60, 72), (8, 24, 40)), ((48, 22, 86), (16, 20, 31))]
SO_COM_DADO_REAL = ("só divulgar", "somente caso real", "procura real", "números reais", "confirmar disponibilidade", "atualizar a agenda")
CTA = {"Direct com a palavra TRABALHAR": "Mande TRABALHAR no direct"}
HASHTAGS = {"profissionais": "#Itabirito #3Tap #TrabalheNo3Tap", "clientes": "#Itabirito #3Tap #ServiçosPertoDeVocê", "ambos": "#Itabirito #3Tap"}

def fonte(peso, t): return ImageFont.truetype(os.path.join(KIT, f"Inter-{peso}.otf"), t)
def degrade(w, h, a, b):
    g = Image.new("RGB", (1, h))
    for y in range(h): g.putpixel((0, y), tuple(int(a[i] + (b[i] - a[i]) * y / h) for i in range(3)))
    return g.resize((w, h))
def quebrar(d, texto, f, maxw):
    linhas, l = [], ""
    for w in texto.split():
        t = (l + " " + w).strip()
        if d.textlength(t, font=f) > maxw and l: linhas.append(l); l = w
        else: l = t
    return linhas + [l]

def arte(item, i, destino):
    W, H = 1080, 1350; c = degrade(W, H, *FUNDOS[i % 4]); d = ImageDraw.Draw(c)
    laranja = i % 4 == 1
    selo = "ITABIRITO E REGIÃO"; fs = fonte("Bold", 30)
    d.rounded_rectangle((70, 80, 70 + d.textlength(selo, font=fs) + 48, 136), 28, fill=(16, 20, 31) if laranja else LARANJA)
    d.text((94, 90), selo, font=fs, fill=BRANCO)
    tam = 104
    while len(quebrar(d, item["gancho"], fonte("ExtraBold", tam), 940)) > 5: tam -= 6
    f = fonte("ExtraBold", tam); y = 250
    for l in quebrar(d, item["gancho"], f, 940): d.text((70, y), l, font=f, fill=BRANCO); y += int(tam * 1.15)
    y += 50; fc = fonte("SemiBold", 46)
    for l in quebrar(d, CTA.get(item["cta"], item["cta"]), fc, 940): d.text((70, y), l, font=fc, fill=BRANCO if laranja else AMARELO); y += 60
    logo = Image.open(os.path.join(KIT, "logo.png")).convert("RGBA"); logo.thumbnail((260, 96), Image.LANCZOS)
    c.paste(logo, (70, H - 70 - logo.height), logo)
    t = "3tapbrasil.com"; ft = fonte("SemiBold", 34); d.text((W - 70 - d.textlength(t, font=ft), H - 70 - 40), t, font=ft, fill=(235, 235, 240))
    c.save(destino, quality=90)

def turno(hora): h = int(hora.split(":")[0]); return "manha" if h < 12 else "tarde" if h < 17 else "noite"

def main():
    teste = "--teste" in sys.argv; origem = [a for a in sys.argv[1:] if a != "--teste"][0]
    dados = json.load(urllib.request.urlopen(origem) if origem.startswith("http") else open(origem, encoding="utf-8"))
    caminho = os.path.join(AQUI, "fila.json")
    fila = [x for x in json.load(open(caminho, encoding="utf-8")) if x.get("gerado") != "muse"]
    novos = []
    for i, x in enumerate(dados, 1):
        arq = f"muse-{x['data']}.jpg"
        if not teste: arte(x, i, os.path.join(AQUI, arq))
        legenda = f"{x['legenda']}\n\n👉 {CTA.get(x['cta'], x['cta'])}\n\n{HASHTAGS.get(x['publico'], '#Itabirito #3Tap')}"
        falta = []
        campos = sorted(set(re.findall(r"\[[^\]]+\]", x["legenda"])))
        if campos: falta.append("preencher " + ", ".join(campos))
        if any(s in (x.get("observacao") or "").lower() for s in SO_COM_DADO_REAL): falta.append(x["observacao"])
        item = {"tipo": "FEED", "arquivo": arq, "legenda": legenda, "tema": f"muse-{x['data']}", "data": x["data"],
                "turno": turno(x["hora"]), "aprovado": not falta, "gerado": "muse"}
        if x["tipo"] == "reel": item["obs"] = "No plano era reel; sai como foto até existir o vídeo real."
        if falta: item["falta"] = "; ".join(falta)
        novos.append(item)
        print(("OK     " if not falta else "ESPERA ") + f"{x['data']} {item['turno']:6} {x['gancho']}" + (f"  ({item['falta']})" if falta else ""))
    if not teste:
        with open(caminho, "w", encoding="utf-8") as s: json.dump(fila + novos, s, ensure_ascii=False, indent=1); s.write("\n")

main()
