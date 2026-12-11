"""
Cerca parole griko (Grecìa salentina) in due dizionari in rete, che NON stanno nel repo (nessuna licenza):
  C  Dizionario griko-italiano del Comune di Castrignano dei Greci (castrignanodeigreci.it): una pagina, in cache
  R  Vocabolario di Rize Grike (rizegrike.com/vocabolario.php): ricerca sul sito, con esempi e fonti (Rohlfs, Cassoni...)

  blender -b --python Tools/griko.py -- thàlassa agàpi        # griko -> italiano (voci che iniziano così)
  blender -b --python Tools/griko.py -- -it mare amore        # italiano -> griko

Sul PC non c'è Python di sistema: si lancia con il Python di Blender (vedi la skill salento-dialetto).
"""
import html
import os
import re
import sys
import tempfile
import unicodedata
import urllib.parse
import urllib.request

URL_C = ("https://castrignanodeigreci.it/dizionario-griko-italiano-castrignano-de-greci-castrignano-dei-greci-"
         "griko-grecia-salentina-grecia-salentina-salento-puglia-lecce/")
URL_R = "https://www.rizegrike.com/vocabolario.php"
CACHE = os.path.join(tempfile.gettempdir(), "griko_castrignano.txt")
UA = {"User-Agent": "Mozilla/5.0 (salento-dialetto)"}


def senza_accenti(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def testo(raw):
    raw = re.sub(r"<br\s*/?>|</p>", "\n", raw, flags=re.I)
    raw = html.unescape(re.sub(r"<[^>]+>", "", raw))
    return [re.sub(r"\s+", " ", r).strip() for r in raw.splitlines() if r.strip()]


def castrignano():
    """Righe 'voce, categoria – significato' del dizionario di Castrignano."""
    if not os.path.exists(CACHE):
        raw = urllib.request.urlopen(urllib.request.Request(URL_C, headers=UA), timeout=30).read().decode("utf-8")
        righe = [r for r in testo(raw) if re.match(r"^[^\s,]+(\s[^\s,]+)?, .*–", r)]
        open(CACHE, "w", encoding="utf-8").write("\n".join(righe))
    return open(CACHE, encoding="utf-8").read().splitlines()


def rize(parola, lingua):
    """Risultati di Rize Grike (lingua = 'Grico' o 'Italiano'): una riga per voce."""
    dati = urllib.parse.urlencode({"termine": parola, "lingua": lingua, "send": "Conferma scelta"}).encode()
    raw = urllib.request.urlopen(urllib.request.Request(URL_R, data=dati, headers=UA), timeout=30).read()
    tab = raw.decode("utf-8", "replace").split("id='vocabolario'", 1)[-1].split("</table>", 1)[0]
    voci = []
    for riga in re.findall(r"<tr[^>]*>(.*?)</tr>", tab.split("<tbody", 1)[-1], flags=re.S):
        celle = [" ".join(testo(c)) for c in re.findall(r"<td[^>]*>(.*?)</td>", riga, flags=re.S)]
        if len(celle) >= 2:
            es = f"  [{celle[2]}]" if len(celle) > 2 and celle[2] else ""
            voci.append(f"{celle[0]} = {celle[1]}{es}")
    return voci[:8]


def main(args):
    da_italiano = args[:1] == ["-it"]
    voci = castrignano()
    for parola in args[1:] if da_italiano else args:
        print(f"=== {parola}")
        p = senza_accenti(parola)
        if da_italiano:
            c = [v for v in voci if re.search(r"\b" + re.escape(p) + r"\b", senza_accenti(v.split("–", 1)[-1]))]
        else:
            c = [v for v in voci if senza_accenti(v.split(",", 1)[0]).startswith(p)]
        for v in c[:8]:
            print("C ", v)
        try:
            for r in rize(parola, "Italiano" if da_italiano else "Grico"):
                print("R ", r[:300])
        except OSError as e:
            print("R  (Rize Grike non risponde:", e, ")")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    main(argv)
