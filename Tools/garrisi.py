"""
Cerca parole nel "Dizionario leccese-italiano" di Antonio Garrisi (antoniogarrisiopere.it).
Il dizionario NON sta nel repo (opera protetta): le pagine si scaricano in una cache nella cartella temporanea.

  blender -b --python Tools/garrisi.py -- pigghiare spettare        # voci che iniziano così
  blender -b --python Tools/garrisi.py -- -it Rompere Vendere       # voci il cui significato inizia così

Sul PC non c'è Python di sistema: si lancia con il Python di Blender (vedi la skill salento-dialetto).
"""
import html
import os
import re
import sys
import tempfile
import unicodedata
import urllib.request

URL = "https://www.antoniogarrisiopere.it/31_c0{}_DizioLecceItali.html"
CACHE = os.path.join(tempfile.gettempdir(), "garrisi")
LETTERE = "ABCDEFGILMNOPQRSTUVZ"


def pagina(lettera):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, lettera + ".txt")
    if not os.path.exists(path):
        req = urllib.request.Request(URL.format(lettera), headers={"User-Agent": "salento-dialetto/1.0"})
        raw = " ".join(urllib.request.urlopen(req, timeout=30).read().decode("latin-1").splitlines())
        raw = re.sub(r"<p[^>]*>", "\n", raw, flags=re.I)
        raw = re.sub(r"<[^>]+>", " ", raw)
        raw = html.unescape(raw).replace("δδ", "ḍḍ")
        righe = [re.sub(r"\s+", " ", r).strip() for r in raw.splitlines()]
        open(path, "w", encoding="utf-8").write("\n".join(r for r in righe if r))
    return open(path, encoding="utf-8").read().splitlines()


def senza_accenti(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def main(args):
    per_significato = args[:1] == ["-it"]
    for parola in args[1:] if per_significato else args:
        print(f"=== {parola}")
        p = senza_accenti(parola).replace("ddh", "dd")   # "ddh" del gioco = "ḍḍ" di Garrisi
        lettere = LETTERE if per_significato else [p[0].upper()] if p[0].upper() in LETTERE else LETTERE
        trovate = 0
        for l in lettere:
            for r in pagina(l):
                testa = senza_accenti(r.split(" ", 1)[0])
                if per_significato:
                    ok = re.search(r"[.;] (1- )?" + re.escape(parola) + r"[ ,:;.]", r) is not None
                else:
                    ok = testa.startswith(p)
                if ok and trovate < 6:
                    print(r[:500])
                    trovate += 1
        if not trovate:
            print("(non trovata)")


main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
