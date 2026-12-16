#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 138 com PIL,
refletindo a bancada verde-escura de vidro com neon lima."""
import os
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
os.makedirs(ASSETS, exist_ok=True)

def fonte(tamanho, negrito=False):
    nome = "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"
    caminho = f"/usr/share/fonts/truetype/dejavu/{nome}"
    return ImageFont.truetype(caminho, tamanho) if os.path.exists(caminho) else ImageFont.load_default()

FUNDO = (6, 18, 6)
LIMA = (163, 230, 53)
TEXTO = (242, 251, 228)
MUTED = (167, 196, 154)
VIDRO = (14, 40, 16)
BORDA = (64, 110, 40)

def fundo_gradiente(w, h):
    img = Image.new("RGB", (w, h), FUNDO)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(h):
        t = i / h
        d.line([(0, i), (w, i)], fill=(int(6 + 8 * t), int(18 + 24 * t), int(6 + 10 * t)))
    d.ellipse([w - 420, -260, w + 180, 300], fill=(101, 163, 13, 52))
    d.ellipse([-260, h - 240, 320, h + 220], fill=(163, 230, 53, 34))
    return img

def atomo(d, centro, raio, simbolo, cor):
    x, y = centro
    d.ellipse([x - raio, y - raio, x + raio, y + raio], fill=cor, outline=(247, 254, 231), width=3)
    d.ellipse([x - raio * 0.55, y - raio * 0.72, x - raio * 0.05, y - raio * 0.22],
              fill=(255, 255, 255, 90))
    d.text((x, y), simbolo, font=fonte(int(raio * 0.62), True), fill=(247, 254, 231), anchor="mm")

def molecula_agua(d, centro, escala=1.0, balanco=0):
    cx, cy = centro
    oxigenio = (cx, cy - 26 * escala)
    h1 = (cx - 118 * escala, cy + 62 * escala + balanco)
    h2 = (cx + 118 * escala, cy + 62 * escala - balanco)
    for h in (h1, h2):
        d.line([oxigenio, h], fill=(217, 249, 157, 200), width=int(13 * escala))
    atomo(d, h1, int(46 * escala), "H", (214, 211, 209))
    atomo(d, h2, int(46 * escala), "H", (214, 211, 209))
    atomo(d, oxigenio, int(66 * escala), "O", (220, 38, 38))

def cartao(d, caixa, raio=22):
    d.rounded_rectangle(caixa, radius=raio, fill=VIDRO + (215,), outline=BORDA, width=2)

def desenhar_print():
    W, H = 1280, 800
    img = fundo_gradiente(W, H)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([48, 40, 116, 108], fill=LIMA)
    d.text((82, 74), "138", font=fonte(24, True), fill=(18, 43, 2), anchor="mm")
    d.text((136, 48), "Química Essencial", font=fonte(36, True), fill=TEXTO)
    d.text((138, 92), "átomos, moléculas e reações sem decoreba · local e privado",
           font=fonte(19), fill=MUTED)
    for i, rotulo in enumerate(["Água", "Gás carbônico", "Glicose", "Cal hidratada"]):
        x = 716 + i * 132
        ativo = i == 0
        d.rounded_rectangle([x, 52, x + 122, 96], radius=22,
                            fill=LIMA if ativo else VIDRO, outline=BORDA, width=2)
        d.text((x + 61, 74), rotulo, font=fonte(15, ativo),
               fill=(18, 43, 2) if ativo else TEXTO, anchor="mm")
    cartao(d, [48, 136, 1232, 500], 26)
    d.text((80, 166), "A molécula da água", font=fonte(28, True), fill=TEXTO)
    d.text((80, 208), "Dois hidrogênios abraçados num oxigênio, num ângulo de 104,5°.",
           font=fonte(19), fill=MUTED)
    d.text((80, 240), "É esse formato torto que faz a água dissolver quase tudo.",
           font=fonte(19), fill=MUTED)
    d.text((80, 300), "H2O", font=fonte(64, True), fill=TEXTO)
    d.text((80, 384), "3 átomos · massa molar 18,02 g/mol", font=fonte(20), fill=MUTED)
    molecula_agua(d, (920, 318), 1.15)
    cartao(d, [48, 524, 640, 752])
    d.text((80, 546), "MONTE SUA MOLÉCULA", font=fonte(17, True), fill=(217, 249, 157))
    elementos = [("H", (214, 211, 209)), ("C", (68, 64, 60)), ("N", (37, 99, 235)),
                 ("O", (220, 38, 38)), ("Na", (124, 58, 237)), ("Cl", (34, 197, 94)),
                 ("Ca", (13, 148, 136)), ("Fe", (180, 83, 9))]
    for i, (simbolo, cor) in enumerate(elementos):
        x = 112 + i * 66
        atomo(d, (x, 626), 28, simbolo, cor)
    d.text((80, 684), "Clique num elemento para adicionar um átomo.", font=fonte(18), fill=MUTED)
    d.text((80, 712), "Massa molar e composição se atualizam na hora.", font=fonte(18), fill=MUTED)
    cartao(d, [664, 524, 1232, 752])
    d.text((696, 546), "BALANCEIE A REAÇÃO", font=fonte(17, True), fill=(217, 249, 157))
    d.rounded_rectangle([696, 584, 1200, 640], radius=14, fill=(5, 16, 5), outline=BORDA, width=2)
    d.text((716, 612), "H2 + O2 -> H2O", font=fonte(22), fill=TEXTO, anchor="lm")
    d.text((696, 676), "2 H2 + O2 -> 2 H2O", font=fonte(34, True), fill=LIMA)
    d.text((696, 722), "átomos empatados dos dois lados", font=fonte(17), fill=MUTED)
    img.save(os.path.join(ASSETS, "print.png"))

def desenhar_gif():
    W, H = 960, 540
    quadros = []
    for f in range(30):
        t = f / 29
        img = fundo_gradiente(W, H)
        d = ImageDraw.Draw(img, "RGBA")
        d.text((44, 34), "ARA 138 · Química Essencial", font=fonte(30, True), fill=TEXTO)
        if t < 0.5:
            d.text((44, 76), "montando a molécula da água, átomo a átomo",
                   font=fonte(20), fill=MUTED)
            cartao(d, [36, 116, 924, 470], 24)
            balanco = int(10 * (t * 2))
            molecula_agua(d, (480, 300), 1.25, balanco)
            d.text((480, 448), "H2O · 18,02 g/mol", font=fonte(26, True), fill=LIMA, anchor="mm")
        else:
            d.text((44, 76), "balanceando a reação: nada se cria, tudo se empata",
                   font=fonte(20), fill=MUTED)
            cartao(d, [36, 116, 924, 470], 24)
            d.text((480, 220), "H2 + O2 -> H2O", font=fonte(40, True), fill=MUTED, anchor="mm")
            d.text((480, 300), "↓", font=fonte(40, True), fill=LIMA, anchor="mm")
            d.text((480, 386), "2 H2 + O2 -> 2 H2O", font=fonte(44, True), fill=LIMA, anchor="mm")
        quadros.append(img)
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=110, loop=0)

if __name__ == "__main__":
    desenhar_print()
    desenhar_gif()
    print("assets gerados: print.png, demo.gif")
