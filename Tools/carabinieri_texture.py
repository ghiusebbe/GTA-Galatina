# Divisa da carabiniere dal poliziotto Rocketbox Police_Male_03 (texture m172):
# via le scritte POLICE (schiena, petto, berretto), banda rossa sui pantaloni, berretto nero con fascia rossa e fiamma argentata.
# Crea l'avatar "<Grado>_Male_03" accanto all'originale, così genera_folla_rocketbox.py lo trova come gli altri.
# I gradi seguono la tabella di it.wikipedia "Gradi e qualifiche dell'Arma dei Carabinieri":
#   carabiniere  spallina nera bordata di rosso, fiamma d'argento di metallo, soggolo di cuoio nero
#   appuntato    come sopra, due galloni rossi a V sulla spallina
#   maresciallo  una barretta d'argento sulla spallina, fiamma ricamata d'oro, soggolo a cordone d'argento
# Uso: python Tools/carabinieri_texture.py <cartella_Microsoft-Rocketbox> [carabiniere|appuntato|maresciallo]
# poi: blender -b --python Tools/carabinieri_divisa.py -- <cartella dell'avatar> <grado>   (bandoliera e alamari)
import math, os, shutil, sys
from PIL import Image, ImageDraw

rb = sys.argv[1]
grado = sys.argv[2] if len(sys.argv) > 2 else "carabiniere"
nome = grado.capitalize() + "_Male_03"
src = os.path.join(rb, "Assets", "Avatars", "Professions", "Police_Male_03")
dst = os.path.join(rb, "Assets", "Avatars", "Professions", nome)
os.makedirs(os.path.join(dst, "Export"), exist_ok=True)
os.makedirs(os.path.join(dst, "Textures"), exist_ok=True)
for f in os.listdir(os.path.join(src, "Export")):
    shutil.copyfile(os.path.join(src, "Export", f), os.path.join(dst, "Export", f.replace("Police_Male_03", nome)))
for f in os.listdir(os.path.join(src, "Textures")):
    shutil.copyfile(os.path.join(src, "Textures", f), os.path.join(dst, "Textures", f))
T = os.path.join(dst, "Textures")
ROSSO = (150, 22, 30)


def copia(im, box, da_dy):
    """Copre un rettangolo con la stoffa presa poco più in basso (o in alto): toppa invisibile."""
    x0, y0, x1, y1 = box
    im.paste(im.crop((x0, y0 + da_dy, x1, y1 + da_dy)), (x0, y0))


def banda(im, box, cond, mezza=22):
    """La riga bianca della cucitura esterna diventa la banda rossa dei carabinieri, larga ~4 cm: per ogni riga
    dell'immagine si colora da un bordo all'altro della riga bianca, allargata di `mezza` pixel per lato."""
    px = im.load()
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        xs = [x for x in range(x0, x1) if cond(*px[x, y][:3])]
        if not xs: continue
        for x in range(min(xs) - mezza, max(xs) + mezza + 1):
            r, g, b = px[x, y][:3]
            l = 0.8 + 0.6 * min(1.0, (r + g + b) / 3 / 90)   # la piega del tessuto resta
            px[x, y] = tuple(min(255, int(c * l)) for c in (196, 24, 38))


def tingi(im, box, cond, colore):
    """I pixel del rettangolo che soddisfano cond prendono il colore, con la loro luminosità (pieghe e ombre restano)."""
    px = im.load()
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b = px[x, y][:3]
            if cond(r, g, b):
                l = (r + g + b) / 3 / 255
                k = 0.45 + 0.75 * l
                px[x, y] = tuple(min(255, int(c * k)) for c in colore) + px[x, y][3:]


def spallina(im, lato, grado):
    """Le controspalline (nella texture: x 605-730 la sinistra, 1355-1480 la destra, y 1013-1065; la punta col bottone
    verso il collo): panno nero col bordo rosso, bottone d'argento, e il segno del grado verso l'esterno."""
    y0, y1, yc = 1013, 1065, 1039
    fuori, punta = (607, 728) if lato > 0 else (1478, 1357)
    corpo = fuori + (punta - fuori) * 0.78
    poly = [(fuori, y0), (corpo, y0), (punta, yc), (corpo, y1), (fuori, y1)]
    maschera = Image.new("L", im.size, 0); ImageDraw.Draw(maschera).polygon(poly, fill=255)
    px, m = im.load(), maschera.load()
    bx = 710 if lato > 0 else 1376
    for y in range(y0 - 2, y1 + 3):
        for x in range(min(fuori, punta) - 2, max(fuori, punta) + 3):
            if m[x, y] and (x - bx) ** 2 + (y - yc) ** 2 > 81:
                v = min(sum(px[x, y]) // 3, 34)              # via i galloni della polizia, resta la trama del panno
                px[x, y] = (v, v, v + 2)
    d = ImageDraw.Draw(im)
    d.line(poly + [poly[0]], fill=(176, 22, 34), width=4)
    d.ellipse((bx - 8, yc - 8, bx + 8, yc + 8), fill=(150, 152, 158), outline=(70, 70, 75), width=2)
    d.ellipse((bx - 5, yc - 6, bx + 1, yc), fill=(220, 222, 228))
    s = 1 if lato > 0 else -1                               # verso la punta
    if grado == "appuntato":                                # due galloni rossi a V, il vertice verso l'esterno
        for k in range(2):
            a = fuori + s * (14 + 13 * k)
            for w in range(7):
                d.line([(a + s * (26 + w), y0 + 4), (a + s * w, yc), (a + s * (26 + w), y1 - 4)], fill=(196 - 12 * (w % 2), 28, 40), width=1)
    elif grado == "maresciallo":                            # una barretta d'argento rigata
        a = fuori + s * 14
        d.rectangle((min(a, a + s * 9), y0 + 6, max(a, a + s * 9), y1 - 6), fill=(196, 198, 204), outline=(110, 110, 115))
        for y in range(y0 + 8, y1 - 6, 4):
            d.line([(min(a, a + s * 9), y), (max(a, a + s * 9), y + 3)], fill=(130, 132, 138))


# --- corpo (2048 px): scritte e righe bianche
for nome in ("m172_body_color.tga",):
    p = os.path.join(T, nome)
    im = Image.open(p).convert("RGB")
    copia(im, (870, 380, 1170, 500), 150)          # POLICE sulla schiena
    copia(im, (1196, 1130, 1302, 1180), -70)       # POLICE sul petto
    bianco = lambda r, g, b: r > 120 and g > 120 and b > 120
    banda(im, (280, 30, 330, 870), bianco)          # banda rossa larga, gamba sinistra
    banda(im, (1700, 30, 1760, 870), bianco)        # banda rossa larga, gamba destra
    copia(im, (60, 1610, 500, 1670), -60)          # niente fascia bianca alle maniche
    copia(im, (1560, 1610, 1990, 1670), -60)
    spallina(im, 1, grado)
    spallina(im, -1, grado)
    # camicia bianca (quella della polizia è grigia): si schiarisce, la cravatta scura resta
    px = im.load()
    for y in range(820, 1030):
        for x in range(930, 1195):
            r, g, b = px[x, y]
            l = (r + g + b) / 3
            if l > 70 and max(r, g, b) - min(r, g, b) < 30:
                v = int(min(250, 120 + l * 0.55)); px[x, y] = (v, v, min(255, v + 2))
    # bottoni d'argento al posto dei bottoni neri a pressione (davanti e sul taschino)
    d = ImageDraw.Draw(im)
    for bx, by in ((1092, 1227), (1092, 1405), (1092, 1567), (1203, 1181)):
        d.ellipse((bx - 10, by - 10, bx + 10, by + 10), fill=(120, 122, 128), outline=(45, 45, 50), width=2)
        d.ellipse((bx - 7, by - 7, bx + 6, by + 6), fill=(178, 180, 186))
        d.ellipse((bx - 6, by - 6, bx - 1, by - 1), fill=(232, 234, 238))
    im.save(p)

# --- testa (2048 px): il berretto come quello vero (foto di Wikimedia "Berretto Carabinieri.jpg"):
# fascia nera di gros-grain con un filetto rosso sopra e uno sotto, e sulla calotta la fiamma d'argento grande
# (Tools/riferimenti/fiamma_carabinieri.png = "Fiamma dei carabinieri.svg" di Wikimedia Commons, pubblico dominio)
p = os.path.join(T, "m172_head_color.tga")
im = Image.open(p).convert("RGB")
x0, y0, x1, y1 = 740, 1858, 2000, 1978
d = ImageDraw.Draw(im)
for y in range(y0, y1):          # gros-grain: righe fitte, appena più chiare e più scure
    g = 22 + (5 if (y // 2) % 2 else 0)
    d.line([(x0, y), (x1, y)], fill=(g, g, g + 3))
FILETTO = (176, 22, 34)
for y in (1880, y1 - 7):       # bordo alto della fascia vera (riga bianca del modello) e bordo basso
    d.rectangle((x0, y, x1, y + 6), fill=FILETTO)

# la fiamma: 6.5 cm sulla calotta davanti, la granata appena sopra la fascia (u 0.50, v 0.225 -> 0.15);
# sulla calotta "su" è verso il basso dell'immagine, quindi va capovolta
f = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "riferimenti", "fiamma_carabinieri.png")).convert("LA")
f = f.resize((150, 148), Image.LANCZOS)
l, a = f.split()
if grado == "maresciallo":     # fiamma ricamata d'oro (it.wikipedia: "Fiamma dorata carabinieri sfondo nero")
    oro = lambda k: l.point(lambda v: min(255, int((40 + v * 0.95) * k)))
    f = Image.merge("RGBA", (oro(1.0), oro(0.82), oro(0.45), a))
else:                          # truppa: fiamma d'argento di metallo; il nero dei contorni diventa grigio scuro
    l = l.point(lambda v: min(255, int(75 + v * 1.05)))
    f = Image.merge("RGBA", (l, l, l.point(lambda v: min(255, v + 6)), a))
f = f.transpose(Image.ROTATE_180)   # capovolta e non a specchio: la fiamma piega a destra
im.paste(f, (1024 - 75, 1572), f)
if grado == "maresciallo":     # soggolo a cordone d'argento (x 845-1520, y 1790-1850, fra i bottoni)
    for y in range(1790, 1850):
        for x in range(845, 1520):
            t = (y - 1790) % 30                             # due cordoni da 30 px, ognuno attorcigliato
            if t < 3 or t > 27: c = (40, 40, 44)
            else:
                g = 150 + int(70 * math.sin((x + t * 1.6) * 0.45))
                c = (g, g, g + 6)
            im.putpixel((x, y), c)
im.save(p)
print(grado, "pronto in", dst)
