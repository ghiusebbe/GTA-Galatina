"""Bozza della disposizione dei comandi a tocco, con le stesse misure di Core/Tocco.cs su uno schermo 20:9 da 2400x1080.

    python3 Tools/sorgenti/tocco/bozza.py Docs/Salento/hud/tocco      scrive tocco_a_piedi.jpg e tocco_in_auto.jpg

È un disegno sopra due foto del gioco, non il gioco: se cambi posti o misure in Tocco.Disponi, cambiali anche qui.
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "..", "..")) + "/"
W, H = 2400, 1080
MM = H / 68.0
U = min(H * 1.25 / 1080, W / 1500)
foglio = Image.open(R + 'Assets/Salento/Resources/Salento/Hud/tocco.png').convert('RGBA')
ICONE = ['Disco', 'Anello', 'Pomello', 'Spara', 'Pugno', 'Mira', 'Salta', 'Corri', 'Giu', 'Sali', 'Scendi', 'Gas', 'Freno', 'FrenoAMano', 'Clacson',
         'Visuale', 'Radio', 'Telefono', 'Pausa', 'Tocca', 'Avanti', 'Paracadute', 'Chiudi', 'Mappa']
F = R + 'Assets/Salento/Resources/Salento/Hud/BarlowSemiCondensed-Bold.ttf'
def font(px): return ImageFont.truetype(F, int(px))

def casella(im, nome, cx, cy, lato, colore):
    i = ICONE.index(nome)
    c = foglio.crop((i % 8 * 128, i // 8 * 128, i % 8 * 128 + 128, i // 8 * 128 + 128)).resize((int(lato), int(lato)), Image.LANCZOS)
    a = c.getchannel('A').point(lambda v: int(v * colore[3] / 255))
    strato = Image.new('RGBA', c.size, colore[:3] + (0,)); strato.putalpha(a)
    im.alpha_composite(strato, (int(cx - lato / 2), int(cy - lato / 2)))

def pulsante(im, nome, cx, cy, dmm, acceso=False, scritta=None):
    lato = dmm * MM
    casella(im, 'Disco', cx, cy, lato, (220, 140, 40, 158) if acceso else (13, 10, 8, 107))
    casella(im, 'Anello', cx, cy, lato, (255, 245, 224, 153))
    casella(im, nome, cx, cy, lato, (255, 247, 230, 217))
    if scritta:
        d = ImageDraw.Draw(im); f = font(24)
        w = d.textlength(scritta, font=f)
        d.text((cx - w / 2, cy + lato / 2 + 2), scritta, font=f, fill=(255, 235, 190, 255), stroke_width=3, stroke_fill=(20, 14, 10, 255))

def da_destra(mmx, mmy): return (W - mmx * MM, H - mmy * MM)

def toppa(b, r, da):
    """Copre un pezzo della HUD vecchia rimasto nella foto con la striscia 'da' lì accanto, allungata."""
    pezzo = b.crop(da).resize((r[2] - r[0], r[3] - r[1]), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    b.paste(pezzo, (r[0], r[1]))

def sfondo(foto):
    b = Image.open(R + 'Docs/Salento/hud/' + foto).convert('RGB')
    if foto == 'in_auto.jpg':
        toppa(b, (40, 580, 560, 700), (40, 705, 560, 720))            # la riga della radio
        toppa(b, (1560, 760, 1920, 1080), (1560, 735, 1920, 758))     # il tachimetro
        toppa(b, (1470, 285, 1920, 355), (1470, 262, 1920, 284))      # l'avviso dei carabinieri
    # la fascia della foto senza la HUD vecchia, allargata a tutto lo schermo: nitida, solo un po' scurita
    b = b.crop((360, 235, 1693, 835)).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    return Image.blend(b, Image.new('RGB', b.size, (30, 26, 24)), 0.12).convert('RGBA')

def riquadro(d, r, testo, corpo=30):
    d.rounded_rectangle(r, 14, outline=(255, 235, 190, 150), width=3, fill=(20, 14, 10, 90))
    f = font(corpo)
    righe = testo.split('\n')
    y = (r[1] + r[3]) / 2 - len(righe) * corpo * 0.6
    for riga in righe:
        w = d.textlength(riga, font=f)
        d.text(((r[0] + r[2]) / 2 - w / 2, y), riga, font=f, fill=(255, 240, 210, 255))
        y += corpo * 1.2

def pannello(titolo, foto, modo):
    im = sfondo(foto)
    strato = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(strato)
    # radar in alto a sinistra
    lato = 250 * U; c = (140 * U, 140 * U)
    d.ellipse((c[0] - lato / 2, c[1] - lato / 2, c[0] + lato / 2, c[1] + lato / 2), fill=(200, 180, 150, 210), outline=(120, 70, 30, 255), width=14)
    f = font(28); t = 'radar'; d.text((c[0] - d.textlength(t, font=f) / 2, c[1] - 34), t, font=f, fill=(60, 40, 20, 255))
    t = 'tocca: mappa'; f = font(22); d.text((c[0] - d.textlength(t, font=f) / 2, c[1] + 2), t, font=f, fill=(60, 40, 20, 255))
    riquadro(d, (W / 2 - 420, 22, W / 2 + 420, 110), 'obiettivo della missione')
    riquadro(d, (W - 500, 22, W - 30, 250), 'arma (tocca: cambia)   ora\nvita   soldi   stelle', 28)
    im.alpha_composite(strato)
    d = ImageDraw.Draw(im)
    # pausa e telefono accanto al radar
    dd = 9; passo = (dd + 1.5) * MM
    x = c[0] + lato / 2 + 1 * MM + dd / 2 * MM; y = (1.5 + dd / 2) * MM
    pulsante(im, 'Pausa', x, y, dd, scritta='pausa'); pulsante(im, 'Telefono', x + passo, y, dd, scritta='telefono')
    # leva
    lx, ly = 24 * MM, H - 22 * MM
    casella(im, 'Disco', lx, ly, 26.1 * MM, (13, 10, 8, 60)); casella(im, 'Anello', lx, ly, 26.1 * MM, (255, 245, 224, 120))
    casella(im, 'Pomello', lx + 4 * MM, ly - 3 * MM, 13.5 * MM, (255, 245, 224, 150))
    f = font(26); t = 'leva: nasce dove posi il pollice'
    d.text((lx - 9 * MM, ly + 13.6 * MM), t, font=f, fill=(255, 235, 190, 255), stroke_width=3, stroke_fill=(20, 14, 10, 255))
    t = 'trascina qui in mezzo e a destra: giri la visuale'; f = font(28)
    d.text((W / 2 - d.textlength(t, font=f) / 2, H * 0.47), t, font=f, fill=(255, 235, 190, 255), stroke_width=3, stroke_fill=(20, 14, 10, 255))
    if modo == 'piedi':
        pulsante(im, 'Spara', *da_destra(17, 19), 15, scritta='spara')
        pulsante(im, 'Salta', *da_destra(36, 12), 12, scritta='salta')
        pulsante(im, 'Corri', *da_destra(34, 29), 12, acceso=True, scritta='corri')
        pulsante(im, 'Mira', *da_destra(14, 39), 12, scritta='mira')
        pulsante(im, 'Giu', *da_destra(51, 11), 10, scritta='giù')
        pulsante(im, 'Sali', *da_destra(50, 26), 11, scritta='sali')
        # invito toccabile
        f = font(41); t = 'Sali su Alfa Remo Giulietto'; w = d.textlength(t, font=f)
        x0 = W / 2 - (w + 70) / 2; yy = H - 190 * U - 30
        casella(im, 'Disco', x0 + 26, yy, 56, (13, 10, 8, 140)); casella(im, 'Anello', x0 + 26, yy, 56, (255, 245, 224, 204)); casella(im, 'Tocca', x0 + 26, yy, 56, (255, 247, 230, 255))
        d.text((x0 + 70, yy - 26), t, font=f, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(20, 14, 10, 255))
    else:
        pulsante(im, 'Gas', *da_destra(17, 19), 15, scritta='gas')
        pulsante(im, 'Freno', *da_destra(37, 13), 13, scritta='freno / retro')
        pulsante(im, 'Scendi', *da_destra(34, 31), 10, scritta='scendi')
        pulsante(im, 'FrenoAMano', *da_destra(14, 39), 11, scritta='freno a mano')
        pulsante(im, 'Clacson', *da_destra(52, 25), 10, scritta='clacson')
        pulsante(im, 'Spara', *da_destra(33, 47), 11, scritta='spara dal finestrino')
        xl = (2 + dd / 2) * MM; yl = c[1] + lato / 2 + (1.5 + dd / 2) * MM
        pulsante(im, 'Visuale', xl, yl, dd, scritta='visuale'); pulsante(im, 'Radio', xl + passo, yl, dd, scritta='radio')
    f = font(44); d.text((W / 2 - d.textlength(titolo, font=f) / 2, H - 70), titolo, font=f, fill=(255, 235, 190, 255), stroke_width=4, stroke_fill=(20, 14, 10, 255))
    return im.convert('RGB')

pannello('A PIEDI', 'a_piedi.jpg', 'piedi').save(sys.argv[1] + '_a_piedi.jpg', quality=93)
pannello('IN AUTO', 'in_auto.jpg', 'auto').save(sys.argv[1] + '_in_auto.jpg', quality=93)
