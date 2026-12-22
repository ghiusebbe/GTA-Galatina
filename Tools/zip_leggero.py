# -*- coding: utf-8 -*-
"""Alleggerisce una zip scaricata da Sketchfab (glTF): tiene geometria, licenza e la sola texture del colore a 1024 px (o a quelli dati).

Per i modelli che nel gioco finiscono senza texture (le moto, Modelli/moto.py) le texture 4K servono solo a leggere i
colori: la zip di Vespa 50 Special passa da 41 a 2 MB. Serve python3 con pillow:

    python3 -I Tools/zip_leggero.py <scaricata.zip> Modelli/veicoli_esterni/<nome>.zip [pixel]
"""
import io
import json
import sys
import zipfile

from PIL import Image

def alleggerisci(da, a, lato=1024):
    with zipfile.ZipFile(da) as z:
        g = json.loads(z.read("scene.gltf"))
        usate = set()
        for m in g.get("materials", []):
            for k in ("normalTexture", "occlusionTexture", "emissiveTexture", "extensions"):
                m.pop(k, None)
            p = m.get("pbrMetallicRoughness", {})
            p.pop("metallicRoughnessTexture", None)
            if "baseColorTexture" in p:
                usate.add(g["textures"][p["baseColorTexture"]["index"]]["source"])
        with zipfile.ZipFile(a, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as f:
            for i, img in enumerate(g.get("images", [])):
                if i not in usate:
                    img["uri"] = "textures/tolta.png"
                    continue
                im = Image.open(io.BytesIO(z.read(img["uri"]))).convert("RGBA")
                im.thumbnail((int(lato), int(lato)), Image.LANCZOS)
                img["uri"] = img["uri"].rsplit(".", 1)[0] + ".png"
                img["mimeType"] = "image/png"
                b = io.BytesIO()
                im.save(b, "PNG", optimize=True)
                f.writestr(img["uri"], b.getvalue())
            if any(i not in usate for i in range(len(g.get("images", [])))):
                b = io.BytesIO()
                Image.new("RGB", (1, 1)).save(b, "PNG")
                f.writestr("textures/tolta.png", b.getvalue())
            g.pop("extensionsRequired", None)
            f.writestr("scene.gltf", json.dumps(g))
            for n in ("scene.bin", "license.txt"):
                f.writestr(n, z.read(n))


if __name__ == "__main__":
    alleggerisci(*sys.argv[1:4])
