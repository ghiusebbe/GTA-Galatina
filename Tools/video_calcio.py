"""Taglia i filmati di calcio per il televisore della sala SalentoBet (RegiaCalcio.cs).

Legge Tools/sorgenti/video_calcio/tagli.json (i video originali, con link, autore e licenza, e gli spezzoni da
tagliare) e scrive in Assets/Salento/Resources/Salento/Video/Calcio/ uno .mp4 per spezzone:
320x180, 15 fotogrammi al secondo, H.264, senza audio. Il nome dice alla regia cos'è:
    <tipo>_<sorgente><n>[_dx|_sx][_m<decimi>].mp4
Gli spezzoni tolti da tagli.json vengono cancellati anche dalla cartella del gioco.

Uso (serve ffmpeg):  python3 Tools/video_calcio.py [--prova]
    --prova  controlla tagli.json e i file senza tagliare niente
"""
import json
import os
import subprocess
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
SORGENTI = os.path.join(QUI, "sorgenti", "video_calcio")
USCITA = os.path.join(RADICE, "Assets", "Salento", "Resources", "Salento", "Video", "Calcio")
TIPI = {"azione", "tiro", "parata", "angolo", "fallo", "gol", "esultanza", "pubblico"}
LICENZE_OK = ("CC0", "CC BY", "CC-BY", "PUBBLICO DOMINIO", "PUBLIC DOMAIN")


def secondi(v):
    """'12:03.5', '1:02:03' oppure un numero."""
    if isinstance(v, (int, float)):
        return float(v)
    s = 0.0
    for parte in str(v).split(":"):
        s = s * 60 + float(parte)
    return s


def main():
    prova = "--prova" in sys.argv
    with open(os.path.join(SORGENTI, "tagli.json"), encoding="utf-8") as f:
        dati = json.load(f)
    errori = []
    sorgenti = {}
    loghi = {}   # per sorgente: il filtro che cancella il logo di chi ha girato il video
    for s in dati.get("sorgenti", []):
        sid = s.get("id", "")
        if not sid.isalnum() or not sid.islower():
            errori.append(f"sorgente '{sid}': l'id deve essere minuscolo, solo lettere e numeri")
        lic = s.get("licenza", "").upper()
        if not lic.startswith(LICENZE_OK) or "NC" in lic or "ND" in lic:
            errori.append(f"sorgente '{sid}': licenza '{s.get('licenza')}' non va bene (serve CC0 o CC BY, senza NC né ND)")
        for campo in ("file", "link", "autore"):
            if not s.get(campo):
                errori.append(f"sorgente '{sid}': manca '{campo}'")
        percorso = os.path.join(SORGENTI, s.get("file", ""))
        if s.get("file") and not os.path.isfile(percorso):
            errori.append(f"sorgente '{sid}': non trovo {percorso}")
        elif s.get("file") and os.path.getsize(percorso) < 1000:
            errori.append(f"sorgente '{sid}': {s['file']} è un segnaposto Git LFS, scaricalo con git lfs pull")
        sorgenti[sid] = percorso
        # "logo": lo cancella (delogo); "ritaglio": tiene solo quel rettangolo (via tabelloni e strisce di sponsor)
        loghi[sid] = ""
        for chiave, filtro in (("logo", "delogo=x={}:y={}:w={}:h={},"), ("ritaglio", "crop=x={}:y={}:w={}:h={},")):
            v = s.get(chiave)
            if v is None:
                continue
            if isinstance(v, list) and len(v) == 4 and all(isinstance(n, int) for n in v):
                loghi[sid] += filtro.format(*v)
            else:
                errori.append(f"sorgente '{sid}': '{chiave}' va scritto [x, y, larghezza, altezza] in pixel del video")

    fatti = {}
    numeri = {}
    for i, t in enumerate(dati.get("tagli", [])):
        dove = f"taglio {i + 1}"
        sid, tipo = t.get("sorgente"), t.get("tipo")
        if sid not in sorgenti:
            errori.append(f"{dove}: sorgente '{sid}' sconosciuta")
            continue
        if tipo not in TIPI:
            errori.append(f"{dove}: tipo '{tipo}' sconosciuto (vanno bene: {', '.join(sorted(TIPI))})")
            continue
        da, a = secondi(t.get("da", 0)), secondi(t.get("a", 0))
        if a - da < 1.5 or a - da > 40:
            errori.append(f"{dove}: dura {a - da:.1f} s (deve stare fra 1,5 e 40)")
            continue
        numeri[(tipo, sid)] = numeri.get((tipo, sid), 0) + 1
        nome = f"{tipo}_{sid}{numeri[(tipo, sid)]}"
        if t.get("verso") in ("dx", "sx"):
            nome += "_" + t["verso"]
        elif t.get("verso"):
            errori.append(f"{dove}: verso '{t['verso']}' (dx = chi attacca va a destra, sx = a sinistra)")
        if tipo == "gol":
            m = t.get("momento")
            if m is None:
                errori.append(f"{dove}: per un gol serve 'momento' (quando entra la palla, in secondi dall'inizio del taglio)")
                continue
            m = secondi(m)
            if not 0.5 <= m <= a - da:
                errori.append(f"{dove}: 'momento' {m} fuori dal taglio")
                continue
            nome += f"_m{int(round(m * 10))}"
        fatti[nome + ".mp4"] = (sorgenti[sid], da, a, loghi[sid])

    if errori:
        print("\n".join("ERRORE: " + e for e in errori))
        print(f"{len(errori)} errori")
        return 1
    print(f"{len(fatti)} spezzoni da {len(sorgenti)} video: " + ", ".join(sorted({n.split('_')[0] for n in fatti})))
    if prova:
        return 0

    os.makedirs(USCITA, exist_ok=True)
    for nome, (src, da, a, logo) in sorted(fatti.items()):
        dest = os.path.join(USCITA, nome)
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{da:.2f}", "-i", src, "-t", f"{a - da:.2f}", "-an",
               "-vf", logo + "scale=320:180:force_original_aspect_ratio=increase,crop=320:180,fps=15",
               "-c:v", "libx264", "-profile:v", "baseline", "-pix_fmt", "yuv420p", "-crf", "30",
               "-movflags", "+faststart", dest]
        subprocess.run(cmd, check=True)
        print(f"  {nome}  {os.path.getsize(dest) // 1024} KB")
    for vecchio in os.listdir(USCITA):
        if vecchio.endswith(".mp4") and vecchio not in fatti:
            os.remove(os.path.join(USCITA, vecchio))
            if os.path.exists(os.path.join(USCITA, vecchio + ".meta")):
                os.remove(os.path.join(USCITA, vecchio + ".meta"))
            print(f"  tolto {vecchio}")
    print("0 errori")
    return 0


if __name__ == "__main__":
    sys.exit(main())
