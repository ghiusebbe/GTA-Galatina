"""
Cerca parole nel "Vocabolario dei dialetti salentini (Terra d'Otranto)" di Gerhard Rohlfs
(Bayerische Akademie der Wissenschaften, 1956-1961, Open Access CC BY 4.0: publikationen.badw.de).

Non scarica gli 1,1 GB di scansioni: legge via HTTP Range solo i flussi di testo OCR dei PDF
e salva il testo estratto nella cache temporanea (%TEMP%/rohlfs), fuori dal repo.

Uso (con Blender o direttamente con il Python di Blender):
  blender -b --python Tools/rohlfs.py -- pijare spettare          # lemmi salentini (accetta "ddh")
  blender -b --python Tools/rohlfs.py -- -p galatina pijare       # filtra per paese (sigla o nome)
  blender -b --python Tools/rohlfs.py -- -it aspettare caldo      # italiano -> salentino (Vol. 3 + voci)
  blender -b --python Tools/rohlfs.py -- -comune Galatina Lecce   # nomi dialettali, abitanti e nomignoli
  blender -b --python Tools/rohlfs.py -- -griko pane              # voci grike (marcate con •)
  blender -b --python Tools/rohlfs.py -- --sync                   # pre-scarica in cache tutti e 3 i volumi
"""
from concurrent.futures import ThreadPoolExecutor
import http.client
import os
import re
import sys
import tempfile
import threading
import unicodedata
import zlib

HOST = "publikationen.badw.de"
VOLUMES = {
    "v1": ("000915996", "Vol. 1 (A-M, 1956)", 24, None),
    "v2": ("006209134", "Vol. 2 (N-Z, 1959)", 4, None),
    "v3": ("000916000", "Vol. 3 (Supp., Repertorio it.-sal., Comuni, 1961)", 9, None),
}
CACHE = os.path.join(tempfile.gettempdir(), "rohlfs")
UA = "salento-dialetto/1.0"

# Sigle Rohlfs (prov. di Lecce, Vol. 1 pp. 19-20) per i paesi e le zone di Salento Stories
PAESI = {
    "galatina": ["ga", "3"],      # L ga = Galatina; L 3 = Gorgoni (oriundo di Galatina)
    "noha": ["n"],
    "sogliano": ["so"],
    "soleto": ["sl"],
    "cutrofiano": ["cu", "18"],   # L 18 = Vacca (ceramica di Cutrofiano)
    "galatone": ["g", "30"],
    "lecce": ["l", "1", "4", "6", "7", "11", "16", "31", "33", "37"],
    "cavallino": ["cv", "21"],
    "lizzanello": ["li"],
    "martano": ["ma"],
    "corigliano": ["co"],
    "melpignano": ["mp"],
    "zollino": ["z"],
    "calimera": ["cl", "15"],
    "sternatia": ["st"],
    "castrignano": ["cs", "cg"],
    "copertino": ["cp"],
    "nardo": ["na", "9", "29"],
    "gallipoli": ["gp", "12", "24", "27", "28", "32", "34", "42", "44"],
    "maglie": ["ml", "10"],
    "otranto": ["ot", "26"],
    "tricase": ["tr"],
    "leuca": ["leu"],
    "ugento": ["u"],
    "castro": ["cr"],
    "vernole": ["v"],
    "aradeo": ["ar"],
    "squinzano": ["sq", "8"],
    "novoli": ["nl", "41", "43"],
    "salice": ["sal", "13"],
    "scorrano": ["sc"],
    "poggiardo": ["po"],
    "casarano": ["ca"],
    "parabita": ["pb"],
    "matino": ["m"],
    "alessano": ["al"],
    "salve": ["sa"],
    # Zone del gioco
    "zona-galatina": ["ga", "n", "so", "sl", "cu", "g", "3"],
    "zona-lecce": ["l", "cv", "li", "ce", "6", "7", "21", "33"],
    "grecia": ["sl", "ma", "co", "mp", "cu", "z", "cl", "st", "cs", "15"],
    "arneo": ["cp", "na", "lv", "vg", "9", "29"],
    "sud": ["gp", "ml", "ot", "tr", "leu", "u", "cr", "al", "sa", "10", "26", "27", "34"],
}


class RemotePDF:
    """Legge oggetti e flussi di testo da un PDF remoto via HTTP Range senza scaricare le immagini."""

    def __init__(self, bid):
        self.path = f"/de/{bid}/{bid}.pdf"
        self._tls = threading.local()
        self._lock = threading.Lock()
        self.xref = {}
        self.next_off = {}
        self.obj_cache = {}
        self.cmap_cache = {}
        self.size = self._head_size()
        self.pages = self._load_xref_and_pages()

    def _conn(self):
        c = getattr(self._tls, "conn", None)
        if c is None:
            c = http.client.HTTPSConnection(HOST, timeout=30)
            self._tls.conn = c
        return c

    def _reset_conn(self):
        c = getattr(self._tls, "conn", None)
        if c is not None:
            try:
                c.close()
            except Exception:
                pass
            self._tls.conn = None

    def _head_size(self):
        for _ in range(3):
            try:
                c = self._conn()
                c.request("HEAD", self.path, headers={"User-Agent": UA})
                r = c.getresponse()
                r.read()
                return int(r.getheader("Content-Length"))
            except Exception:
                self._reset_conn()
        raise RuntimeError(f"HEAD fallita su {self.path}")

    def get_range(self, start, end):
        end = min(end, self.size - 1)
        for attempt in range(4):
            try:
                c = self._conn()
                c.request("GET", self.path, headers={
                    "User-Agent": UA,
                    "Range": f"bytes={start}-{end}",
                })
                r = c.getresponse()
                data = r.read()
                if r.status in (200, 206):
                    return data
            except Exception:
                self._reset_conn()
                if attempt == 3:
                    raise
        return b""

    def _load_xref_and_pages(self):
        tail = self.get_range(max(0, self.size - 131072), self.size - 1)
        m = re.search(rb"startxref\s+(\d+)", tail)
        xp = int(m.group(1))
        xd = self.get_range(xp, self.size - 1)
        lines = xd.splitlines()
        i = 0
        while i < len(lines) and lines[i].strip() != b"xref":
            i += 1
        i += 1
        while i < len(lines) and not lines[i].strip().startswith(b"trailer"):
            p = lines[i].split()
            if len(p) == 2 and p[0].isdigit() and p[1].isdigit():
                s, cnt = int(p[0]), int(p[1])
                for j in range(cnt):
                    i += 1
                    ep = lines[i].split()
                    if len(ep) >= 3 and ep[2] == b"n":
                        self.xref[s + j] = int(ep[0])
            i += 1
        offs = sorted(set(self.xref.values()) | {xp})
        self.next_off = {offs[k]: offs[k + 1] for k in range(len(offs) - 1)}
        root = int(re.search(rb"/Root\s+(\d+)\s+0\s+R", xd).group(1))
        cat = self.get_obj(root)
        pr = int(re.search(rb"/Pages\s+(\d+)\s+0\s+R", cat).group(1))
        robj = self.get_obj(pr)
        kids = re.search(rb"/Kids\s*\[([^\]]+)\]", robj, re.S)
        return [int(k) for k in re.findall(rb"(\d+)\s+0\s+R", kids.group(1))]

    def get_obj(self, n):
        cached = self.obj_cache.get(n)
        if cached is not None:
            return cached
        off = self.xref[n]
        data = self.get_range(off, self.next_off[off] - 1)
        self.obj_cache[n] = data
        return data

    def prefetch_small(self, max_obj_size=90000, gap=8192):
        """Scarica in blocco tutti gli oggetti piccoli (testo, font, pagine) saltando le immagini."""
        small = []
        for obj_id, off in self.xref.items():
            end = self.next_off[off]
            if end - off <= max_obj_size:
                small.append((off, end, obj_id))
        small.sort()
        chunks = []
        for off, end, obj_id in small:
            if chunks and off - chunks[-1][1] <= gap and (end - chunks[-1][0]) < 1_000_000:
                chunks[-1][1] = max(chunks[-1][1], end)
                chunks[-1][2].append((off, end, obj_id))
            else:
                chunks.append([off, end, [(off, end, obj_id)]])

        def fetch_chunk(ch):
            a, b, items = ch
            blob = self.get_range(a, b - 1)
            return a, blob, items

        with ThreadPoolExecutor(max_workers=16) as ex:
            for base, blob, items in ex.map(fetch_chunk, chunks):
                for off, end, obj_id in items:
                    self.obj_cache[obj_id] = blob[off - base:end - base]
        return len(chunks)

    def get_stream(self, n):
        raw = self.get_obj(n)
        m = re.search(rb"stream\r?\n", raw)
        if not m:
            return b""
        hdr = raw[:m.start()]
        s = raw[m.end():]
        lm = re.search(rb"/Length\s+(\d+)(?!\s+0\s+R)", hdr)
        if lm:
            s = s[:int(lm.group(1))]
        else:
            e = s.rfind(b"endstream")
            if e != -1:
                s = s[:e]
            if s.endswith(b"\r\n"):
                s = s[:-2]
            elif s.endswith(b"\n") or s.endswith(b"\r"):
                s = s[:-1]
        if b"/FlateDecode" in hdr:
            try:
                return zlib.decompress(s)
            except zlib.error:
                return zlib.decompressobj().decompress(s)
        return s

    def get_cmap(self, font_id):
        with self._lock:
            if font_id in self.cmap_cache:
                return self.cmap_cache[font_id]
        fo = self.get_obj(font_id)
        tu = re.search(rb"/ToUnicode\s+(\d+)\s+0\s+R", fo)
        if not tu:
            val = None
        else:
            text = self.get_stream(int(tu.group(1))).decode("latin-1", "ignore")
            mp = {}
            cs = re.search(r"begincodespacerange\s*<([0-9A-Fa-f]+)>", text)
            clen = len(cs.group(1)) // 2 if cs else 2
            for blk in re.findall(r"beginbfchar(.*?)endbfchar", text, re.S):
                for src, dst in re.findall(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
                    mp[int(src, 16)] = bytes.fromhex(dst).decode("utf-16-be", "ignore")
            for blk in re.findall(r"beginbfrange(.*?)endbfrange", text, re.S):
                for line in blk.splitlines():
                    m = re.match(r"\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", line)
                    if m:
                        a, b, c = int(m.group(1), 16), int(m.group(2), 16), int(m.group(3), 16)
                        for k in range(a, b + 1):
                            mp[k] = chr(c + (k - a))
                    else:
                        m2 = re.match(r"\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*\[(.*)\]", line)
                        if m2:
                            a = int(m2.group(1), 16)
                            for idx, v in enumerate(re.findall(r"<([0-9A-Fa-f]+)>", m2.group(3))):
                                mp[a + idx] = bytes.fromhex(v).decode("utf-16-be", "ignore")
            val = (clen, mp)
        with self._lock:
            self.cmap_cache[font_id] = val
        return val

    def page_entries(self, idx):
        pobj = self.get_obj(self.pages[idx])
        fm = re.search(rb"/Font\s+(\d+)\s+0\s+R", pobj)
        fdict = self.get_obj(int(fm.group(1))) if fm else pobj
        fonts = {}
        for fn, fid in re.findall(rb"(/[^\s/<>\[\]]+)\s+(\d+)\s+0\s+R", fdict):
            fonts[fn.decode()] = self.get_cmap(int(fid))
        cm = re.search(rb"/Contents\s*\[([^\]]+)\]", pobj)
        cids = (
            [int(x) for x in re.findall(rb"(\d+)\s+0\s+R", cm.group(1))]
            if cm
            else [int(re.search(rb"/Contents\s+(\d+)\s+0\s+R", pobj).group(1))]
        )
        lines = []
        for cid in cids:
            st = self.get_stream(cid)
            if b"BT" in st:
                lines.extend(extract_xy_lines(st, fonts))
        return rebuild_entries(lines)


def _unescape(b):
    out = bytearray()
    i, n = 0, len(b)
    while i < n:
        c = b[i]
        if c == 0x5C and i + 1 < n:
            i += 1
            nc = b[i]
            if nc == 110: out.append(10)
            elif nc == 114: out.append(13)
            elif nc == 116: out.append(9)
            elif nc == 98: out.append(8)
            elif nc == 102: out.append(12)
            elif nc in (40, 41, 92): out.append(nc)
            elif 48 <= nc <= 55:
                o = bytes([nc])
                for _ in range(2):
                    if i + 1 < n and 48 <= b[i + 1] <= 55:
                        i += 1
                        o += bytes([b[i]])
                    else:
                        break
                out.append(int(o, 8) & 0xFF)
            elif nc in (10, 13):
                if nc == 13 and i + 1 < n and b[i + 1] == 10:
                    i += 1
            else:
                out.append(nc)
        else:
            out.append(c)
        i += 1
    return bytes(out)


def _dec(raw, fi):
    if not fi:
        return raw.decode("latin-1", "ignore")
    clen, mp = fi
    if clen == 2:
        return "".join(mp.get((raw[i] << 8) | raw[i + 1], "") for i in range(0, len(raw) - 1, 2))
    return "".join(mp.get(b, chr(b)) for b in raw)


def extract_xy_lines(b, fonts):
    """Estrae righe (x, y, testo) dal flusso PDF preservando l'ordine di lettura ABBYY."""
    tokens = []
    i, n = 0, len(b)
    while i < n:
        c = b[i]
        if c in (9, 10, 12, 13, 32):
            i += 1
        elif c == 40:
            depth = 1
            i += 1
            s = i
            while i < n and depth > 0:
                cc = b[i]
                if cc == 92:
                    i += 2
                    continue
                if cc == 40:
                    depth += 1
                elif cc == 41:
                    depth -= 1
                    if depth == 0:
                        tokens.append(("str", _unescape(b[s:i])))
                        i += 1
                        break
                i += 1
        elif c == 60:
            if i + 1 < n and b[i + 1] == 60:
                i += 2
            else:
                j = b.find(b">", i + 1)
                hx = re.sub(rb"\s+", b"", b[i + 1:j])
                if len(hx) % 2:
                    hx += b"0"
                tokens.append(("str", bytes.fromhex(hx.decode())))
                i = j + 1
        elif c == 91:
            tokens.append(("as", None))
            i += 1
        elif c == 93:
            tokens.append(("ae", None))
            i += 1
        elif c == 47:
            j = i + 1
            while j < n and b[j] not in (9, 10, 12, 13, 32, 40, 41, 60, 62, 91, 93, 37, 47):
                j += 1
            tokens.append(("op", b[i:j].decode("latin-1")))
            i = j
        else:
            j = i
            while j < n and b[j] not in (9, 10, 12, 13, 32, 40, 41, 60, 62, 91, 93, 37, 47):
                j += 1
            if j == i:
                i += 1
            else:
                tokens.append(("op", b[i:j].decode("latin-1")))
                i = j

    cur_font = None
    cur_x, cur_y = 0.0, 0.0
    in_a = False
    ai = []
    st = []
    lines = []
    cur = None
    for k, v in tokens:
        if k == "as":
            in_a = True
            ai = []
        elif k == "ae":
            in_a = False
            st.append(("arr", ai))
        elif in_a:
            ai.append((k, v))
        elif k == "str":
            st.append((k, v))
        elif k == "op":
            if v == "Tf" and len(st) >= 2:
                cur_font = st[-2][1]
                st.clear()
            elif v == "Tm" and len(st) >= 6:
                try:
                    cur_x, cur_y = float(st[-2][1]), float(st[-1][1])
                except ValueError:
                    pass
                st.clear()
            elif v in ("Tj", "TJ") and st:
                txt = ""
                if v == "Tj" and st[-1][0] == "str":
                    txt = _dec(st[-1][1], fonts.get(cur_font))
                elif v == "TJ" and st[-1][0] == "arr":
                    parts = []
                    for ak, av in st[-1][1]:
                        if ak == "str":
                            parts.append(_dec(av, fonts.get(cur_font)))
                        elif ak == "op":
                            try:
                                if float(av) < -150:
                                    parts.append(" ")
                            except ValueError:
                                pass
                    txt = "".join(parts)
                if txt:
                    if cur is None or abs(cur_y - cur[1]) > 3.5 or cur_x < cur[0] - 25:
                        cur = [cur_x, cur_y, [txt]]
                        lines.append(cur)
                    else:
                        cur[2].append(txt)
                st.clear()
            elif v in ("Td", "TD", "T*", "ET"):
                st.clear()
            else:
                st.append((k, v))
    return [(x, y, re.sub(r"\s+", " ", "".join(t)).strip()) for x, y, t in lines if "".join(t).strip()]


def rebuild_entries(lines):
    """Ricompone i lemmi su due colonne sfruttando il rientro sporgente (~10 pt) di Rohlfs."""
    if not lines:
        return []
    # Rimuove testatina superiore (numero pagina / parola guida) e piede (München Ak. Abh.)
    filtered = [
        (x, y, t) for x, y, t in lines
        if not re.match(r"^München\s+Ak\.", t)
        and not re.match(r"^\d{1,4}$", t)
    ]
    if not filtered:
        return []
    # Stima i margini sinistri delle due colonne (x < 280 vs x >= 280)
    left_xs = sorted(x for x, _, _ in filtered if x < 280)
    right_xs = sorted(x for x, _, _ in filtered if x >= 280)
    l_base = left_xs[min(2, len(left_xs) - 1)] if left_xs else 75.0
    r_base = right_xs[min(2, len(right_xs) - 1)] if right_xs else 330.0

    entries = []
    cur = ""
    for x, y, t in filtered:
        # Salta la testatina in cima alla pagina (y molto alta con 1-2 parole o numero)
        if y > 715 and len(t) < 40 and "(" not in t and ":" not in t:
            continue
        base = l_base if x < 280 else r_base
        is_new = (x <= base + 4.5)
        if is_new:
            if cur:
                entries.append(cur)
            cur = t
        else:
            if not cur:
                cur = t
            elif cur.endswith("-") or cur.endswith("\u00ad"):
                cur = cur[:-1] + t
            else:
                cur = cur + " " + t
    if cur:
        entries.append(cur)
    return [re.sub(r"\s+", " ", e.replace("\u00ad", "")).strip() for e in entries if e.strip()]


def volume_path(vkey):
    return os.path.join(CACHE, f"{vkey}.txt")


def ensure_volume(vkey):
    os.makedirs(CACHE, exist_ok=True)
    path = volume_path(vkey)
    if os.path.exists(path):
        return path
    bid, label, start_p, end_p = VOLUMES[vkey]
    print(f"[rohlfs] Estraggo testo {label} da BAdW in cache ({path})...", file=sys.stderr, flush=True)
    pdf = RemotePDF(bid)
    n_chunks = pdf.prefetch_small()
    print(f"[rohlfs]   {vkey}: scaricati {n_chunks} blocchi di testo, estrazione pagine...", file=sys.stderr, flush=True)
    end_idx = end_p if end_p is not None else len(pdf.pages)
    indices = list(range(start_p, end_idx))

    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for idx in indices:
            ents = pdf.page_entries(idx)
            f.write(f"@@P {idx + 1}\n")
            for e in ents:
                f.write(e + "\n")
    os.replace(tmp, path)
    return path


def load_volume(vkey):
    path = ensure_volume(vkey)
    rows = []
    page = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("@@P "):
                page = int(line[4:])
            elif line:
                rows.append((vkey, page, line))
    return rows


# Caratteri cirillici simili a latini introdotti occasionalmente dall'OCR ABBYY nei PDF
_OCR_TR = str.maketrans(
    "аеорсухіАВЕКМНОРСТХпги",
    "aeopcyxiABEKMHOPCTXnru",
)


def norm(s):
    """Normalizza accenti, diacritici, cirillici OCR e grafia salentina (ddh/ḍḍ -> dd)."""
    s = s.translate(_OCR_TR)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    s = s.replace("ddh", "dd").replace("ddr", "dd").replace("’", "'")
    return s


def resolve_paese(spec):
    """Accetta nome comune/zona (es. galatina, zona-galatina) o sigle separate da virgola (ga,sl,so)."""
    codes = []
    for part in spec.lower().split(","):
        part = norm(part.strip())
        if part in PAESI:
            codes.extend(PAESI[part])
        elif part:
            codes.append(part)
    return list(dict.fromkeys(codes))


def match_paese(line, codes):
    """Verifica se una delle sigle Rohlfs compare dentro un blocco (L ...) della voce."""
    if not codes:
        return True
    clean = line.translate(_OCR_TR)
    # Trova tutti i blocchi tra parentesi che iniziano con L (o BLT)
    if "(BLT)" in clean or "(B L T)" in clean:
        return True
    for grp in re.findall(r"\(([^)]+)\)", clean):
        # Estrae la porzione dopo 'L ' fino a eventuale ' B ' o ' T '
        m = re.search(r"\bL\b(.*?)(?:\b[BT]\b|$)", grp)
        if not m:
            continue
        toks = re.findall(r"[A-Za-z0-9]+", m.group(1))
        for c in codes:
            if c in toks:
                return True
    return False


def split_vol3(rows):
    """Divide il Vol. 3 in: Supplemento, Repertorio italiano-salentino, Indice comuni."""
    supp, rep_it, comuni = [], [], []
    mode = "supp"
    for item in rows:
        _, page, line = item
        if page >= 225 and mode == "supp" and (
            re.search(r"REPERTORIO\s+ITALIANO", line, re.I) or (page >= 230 and ":" in line and line.startswith("a"))
        ):
            mode = "it"
        elif page >= 312 and mode == "it" and not (":" in line[:45]):
            if page >= 315:
                mode = "indici"
        if page >= 341 and re.search(r"^(Alessano|Alezio|Acquarica|Galatina|Matino)\s*:", line):
            mode = "comuni"
        if mode == "supp":
            supp.append(item)
        elif mode == "it":
            rep_it.append(item)
        elif mode == "comuni":
            comuni.append(item)
    return supp, rep_it, comuni


def search_lemma(query, codes, griko_only, limit):
    q = norm(query)
    vols = []
    if griko_only:
        vols = ["v1", "v2", "v3"]
    elif q and "a" <= q[0] <= "m":
        vols = ["v1", "v3"]
    elif q and "n" <= q[0] <= "z":
        vols = ["v2", "v3"]
    else:
        vols = ["v1", "v2", "v3"]

    hits = []
    for vk in vols:
        rows = load_volume(vk)
        if vk == "v3":
            rows, _, _ = split_vol3(rows)
        for v, p, line in rows:
            if griko_only and not line.startswith("•"):
                continue
            if not match_paese(line, codes):
                continue
            # Controlla il lemma principale e le varianti prima della definizione
            head = line.lstrip("•○° ").split(" ", 1)[0]
            nh = norm(re.sub(r"[0-9,;:.]+$", "", head))
            matched = nh.startswith(q)
            if not matched:
                # Controlla varianti nella testa della voce (es. "pigghiare (L ...), pijare (L ga)")
                prefix = norm(line[:180])
                if re.search(r"(?:^|[,;\s])" + re.escape(q) + r"[a-z]*\s*(?:\(|\[|[0-9]|\b(?:a\.|n\.|m\.|f\.|ag\.|av\.|v\.))", prefix):
                    matched = True
            if not matched and griko_only:
                if re.search(r"\b" + re.escape(q) + r"\b", norm(line)):
                    matched = True
            if matched:
                hits.append((0 if nh == q else 1 if nh.startswith(q) else 2, v, p, line))
    hits.sort(key=lambda x: (x[0], x[1], x[2]))
    return hits[:limit]


def search_italian(query, codes, limit):
    q = norm(query)
    v3_rows = load_volume("v3")
    supp, rep_it, _ = split_vol3(v3_rows)

    print(f"  [Repertorio italiano-salentino, Vol. 3]")
    it_hits = []
    for v, p, line in rep_it:
        if ":" in line:
            head = norm(line.split(":", 1)[0])
            if head == q or re.search(r"(?:^|[\s,(])" + re.escape(q) + r"(?:[\s,)]|$)", head):
                it_hits.append((0 if head.startswith(q) else 1, v, p, line))
    it_hits.sort(key=lambda x: x[0])
    for _, v, p, line in it_hits[:min(4, limit)]:
        print(f"    [{v} p.{p}] {line[:420]}")
    if not it_hits:
        print("    (nessuna voce nel repertorio)")

    print(f"  [Definizioni nei volumi" + (f", filtro={','.join(codes)}" if codes else "") + "]")
    pat = re.compile(r"(?:\b(?:a|n|m|f|ag|av|rfl|pt|prp|congz|int|loc)\.\s+[^;]{0,60}|[,;]\s*)\b" + re.escape(q) + r"\b")
    def_hits = []
    for vk in ["v1", "v2"]:
        for v, p, line in load_volume(vk):
            if not match_paese(line, codes):
                continue
            if pat.search(norm(line)):
                def_hits.append((v, p, line))
                if len(def_hits) >= limit:
                    break
        if len(def_hits) >= limit:
            break
    if len(def_hits) < limit:
        for v, p, line in supp:
            if not match_paese(line, codes):
                continue
            if pat.search(norm(line)):
                def_hits.append((v, p, line))
                if len(def_hits) >= limit:
                    break
    for v, p, line in def_hits[:limit]:
        print(f"    [{v} p.{p}] {line[:420]}")
    if not def_hits:
        print("    (nessuna definizione trovata)")


def search_comune(query, limit):
    q = norm(query)
    _, _, comuni = split_vol3(load_volume("v3"))
    found = 0
    for v, p, line in comuni:
        if q in norm(line):
            print(f"  [{v} p.{p}] {line[:420]}")
            found += 1
            if found >= limit:
                break
    if not found:
        print("  (non trovato nell'indice dei comuni)")


def main(args):
    if not args or "-h" in args or "--help" in args:
        print(__doc__.strip())
        return
    if "--sync" in args:
        for vk in ("v1", "v2", "v3"):
            ensure_volume(vk)
        print("Cache Rohlfs completa in:", CACHE)
        return

    mode = "lemma"
    paese_spec = ""
    limit = 8
    queries = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-it":
            mode = "it"
        elif a == "-comune":
            mode = "comune"
        elif a == "-griko":
            mode = "griko"
        elif a in ("-p", "--paese") and i + 1 < len(args):
            i += 1
            paese_spec = args[i]
        elif a == "-n" and i + 1 < len(args):
            i += 1
            limit = int(args[i])
        else:
            queries.append(a)
        i += 1

    codes = resolve_paese(paese_spec) if paese_spec else []
    for q in queries:
        hdr = f"=== {q}" + (f" (paese: {paese_spec} -> {','.join(codes)})" if codes else "")
        print(hdr)
        if mode == "it":
            search_italian(q, codes, limit)
        elif mode == "comune":
            search_comune(q, limit)
        else:
            hits = search_lemma(q, codes, griko_only=(mode == "griko"), limit=limit)
            for _, v, p, line in hits:
                print(f"  [{v} p.{p}] {line[:420]}")
            if not hits:
                print("  (non trovata)")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    main(argv)
