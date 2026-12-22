"""Il foglio delle icone della mappa (Resources/Salento/Mappa/icone.png) e i loro nomi (icone.json).

    python3 Tools/genera_icone_mappa.py [chrome]

Le icone sono di Maki (Mapbox) e Temaki (Rapid), tutte e due CC0: i disegni stanno in Tools/sorgenti/icone_mappa/.
Per aggiungerne una: metti lì il file .svg (quadrato) col nome italiano e rilancia. Le icone sono bianche: il colore lo dà il
gioco (Missions/SalentoMinimap.cs), che le mette sopra un tondo ("disco", la prima casella). Il disegno lo fa Chrome o
Chromium senza finestra: nelle sessioni cloud c'è già.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SVG = os.path.join(HERE, "sorgenti", "icone_mappa")
OUT = os.path.join(HERE, "..", "Assets", "Salento", "Resources", "Salento", "Mappa")
LATO, CASELLA = 8, 64        # 8 x 8 caselle da 64 px
MARGINE = 4                  # attorno a ogni icona, così rimpicciolendo non entrano le vicine


def main():
    chrome = next((c for c in [*sys.argv[1:], "/opt/pw-browsers/chromium", *map(shutil.which, ("chromium", "google-chrome", "chrome"))]
                   if c and os.path.exists(c)), None)
    if not chrome:
        sys.exit("Serve Chrome o Chromium: python3 Tools/genera_icone_mappa.py <percorso di chrome>")
    nomi = sorted(f[:-4] for f in os.listdir(SVG) if f.endswith(".svg"))
    if len(nomi) + 1 > LATO * LATO:
        sys.exit(f"{len(nomi)} icone: non ci stanno nel foglio")
    pezzi = [f'<circle cx="{CASELLA / 2}" cy="{CASELLA / 2}" r="{CASELLA / 2 - 2}"/>']
    for i, nome in enumerate(nomi, 1):
        testo = open(os.path.join(SVG, nome + ".svg"), encoding="utf-8").read()
        corpo = re.search(r"<svg[^>]*>(.*)</svg>", testo, re.S).group(1)
        s = (CASELLA - 2 * MARGINE) / float(re.search(r'viewBox="0 0 ([\d.]+)', testo).group(1))     # 15, qualcuna 40
        pezzi.append(f'<g transform="translate({i % LATO * CASELLA + MARGINE} {i // LATO * CASELLA + MARGINE}) scale({s})">{corpo}</g>')
    n = LATO * CASELLA
    pagina = (f'<html><body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}">'
              f'<style>*{{fill:#fff}}</style>{"".join(pezzi)}</svg></body></html>')
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        html = os.path.join(tmp, "icone.html")
        open(html, "w", encoding="utf-8").write(pagina)
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                        f"--window-size={n},{n}", f"--screenshot={os.path.join(OUT, 'icone.png')}", "file://" + html],
                       check=True, stderr=subprocess.DEVNULL)
    json.dump({"lato": LATO, "nomi": ["disco"] + nomi}, open(os.path.join(OUT, "icone.json"), "w", encoding="utf-8"), indent=1)
    print(len(nomi), "icone:", ", ".join(nomi))


if __name__ == "__main__":
    main()
