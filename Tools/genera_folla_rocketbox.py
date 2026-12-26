#!/usr/bin/env python3
"""
Pipeline batch open source per generare personaggi e folla del Salento da Microsoft Rocketbox (MIT)
riggati sullo scheletro Quaternius UAL (CC0) con la stessa qualita' di Uccio.

Ogni personaggio usa una coppia (testa, corpo) da Modelli/personaggi/folla_salento.json:
- se testa != corpo, usa Tools/rocketbox_vestito.py (salda la cucitura del collo e allinea la pelle)
- poi passa a Tools/rig_ual.py --solo-mesh (FBX leggero ~500 KB, zero clip duplicate!)
- esporta direttamente in Assets/Salento/Resources/Salento/Personaggi/<id>.fbx (+ <id>_tex/)

Uso:
  blender -b --python Tools/genera_folla_rocketbox.py -- \
      --rocketbox <cartella_Microsoft-Rocketbox> \
      --ual <AnimationLibrary_Godot_Standard.glb> \
      [--ricetta Modelli/personaggi/folla_salento.json] \
      [--solo zio_cosimo,ninetta] [--fuori <cartella di prova>] \
      [--con-anim] [--dry-run]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(TOOLS_DIR, ".."))
OUT_DIR = os.path.join(REPO_ROOT, "Assets", "Salento", "Resources", "Salento", "Personaggi")
DEFAULT_RECIPE = os.path.join(REPO_ROOT, "Modelli", "personaggi", "folla_salento.json")


def resolve_lfs_if_needed(path):
    """Se il file e' un pointer Git LFS (es. in una copia sandbox), risolve il binario reale da .git/lfs/objects."""
    if not os.path.exists(path) or os.path.getsize(path) > 512:
        return path
    try:
        txt = open(path, encoding="utf-8", errors="ignore").read()
        if "git-lfs.github.com/spec/v1" in txt:
            import re
            m = re.search(r"sha256:([0-9a-f]{64})", txt)
            if m:
                sha = m.group(1)
                obj = os.path.join(REPO_ROOT, ".git", "lfs", "objects", sha[:2], sha[2:4], sha)
                if os.path.exists(obj):
                    return obj
    except Exception:
        pass
    return path


def find_rocketbox_fbx(rb_root, rel_spec, viso=False):
    """Risolve 'Adults/Male_Adult_09' -> <rb_root>/Assets/Avatars/Adults/Male_Adult_09/Export/Male_Adult_09.fbx."""
    parts = rel_spec.replace("\\", "/").split("/")
    name = parts[-1] + ("_facial" if viso else "")
    candidates = [
        os.path.join(rb_root, "Assets", "Avatars", *parts, "Export", f"{name}.fbx"),
        os.path.join(rb_root, "Avatars", *parts, "Export", f"{name}.fbx"),
        os.path.join(rb_root, *parts, "Export", f"{name}.fbx"),
        os.path.join(rb_root, *parts, f"{name}.fbx"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None


def import_single_to_blend(blender_exe, fbx_path, out_blend):
    """Importa un singolo avatar Rocketbox ricollegando le texture a ../Textures e salva un .blend pulito."""
    expr = (
        "import bpy, os, sys\n"
        "a = sys.argv[sys.argv.index('--') + 1:]\n"
        "f, out = a[0], a[1]\n"
        "bpy.ops.wm.read_factory_settings(use_empty=True)\n"
        "bpy.ops.import_scene.fbx(filepath=f)\n"
        "tex = os.path.join(os.path.dirname(f), '..', 'Textures')\n"
        "for o in bpy.data.objects:\n"
        "  if o.type != 'MESH': continue\n"
        "  for m in o.data.materials:\n"
        "    if not (m and m.node_tree): continue\n"
        "    for n in m.node_tree.nodes:\n"
        "      if n.type == 'TEX_IMAGE' and n.image:\n"
        "        p = os.path.abspath(os.path.join(tex, os.path.basename(n.image.filepath.replace('\\\\','/'))))\n"
        "        if os.path.exists(p): n.image.filepath = p; n.image.reload()\n"
        "bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))\n"
    )
    subprocess.run([blender_exe, "-b", "--python-exit-code", "1", "--python-expr", expr, "--", fbx_path, out_blend], check=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(description="Genera cast e folla Rocketbox riggati UAL per Salento Stories")
    ap.add_argument("--rocketbox", required=True, help="Cartella clone di Microsoft-Rocketbox")
    ap.add_argument("--ual", required=True, help="File AnimationLibrary_Godot_Standard.glb di Quaternius")
    ap.add_argument("--ricetta", default=DEFAULT_RECIPE, help="JSON con l'elenco personaggi")
    ap.add_argument("--solo", default="", help="Lista separata da virgola degli id da generare")
    ap.add_argument("--con-anim", action="store_true", help="Includi animazioni NLA nell'FBX (default: --solo-mesh)")
    ap.add_argument("--dry-run", action="store_true", help="Controlla percorsi senza esportare")
    ap.add_argument("--viso", action="store_true", help="Testa da *_facial.fbx: bocca e espressioni animate (componente Faccia)")
    ap.add_argument("--fuori", default=OUT_DIR, help="Cartella d'uscita, per le prove (default: quella del gioco)")
    args = ap.parse_args(argv)

    try:
        import bpy
        blender_exe = bpy.app.binary_path   # su Linux sys.executable e' il Python dentro Blender, non Blender
    except ImportError:
        blender_exe = sys.executable
    if "blender" not in os.path.basename(blender_exe).lower():
        blender_exe = r"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe"

    recipe = json.load(open(args.ricetta, encoding="utf-8"))
    wanted = {x.strip() for x in args.solo.split(",") if x.strip()} if args.solo else None

    ual_path = resolve_lfs_if_needed(args.ual)
    os.makedirs(args.fuori, exist_ok=True)
    ok, skipped = 0, 0

    with tempfile.TemporaryDirectory(prefix="salento_rb_") as tmp:
        # Se ual_path e' un oggetto LFS senza estensione .fbx, copialo con estensione .fbx per Blender
        if ual_path != args.ual and args.ual.lower().endswith(".fbx"):
            import shutil
            ual_tmp = os.path.join(tmp, "ual_ref.fbx")
            shutil.copyfile(ual_path, ual_tmp)
            ual_path = ual_tmp

        for entry in recipe.get("personaggi", []):
            cid = entry["id"]
            if wanted and cid not in wanted:
                continue
            head_fbx = find_rocketbox_fbx(args.rocketbox, entry["testa"], args.viso)
            body_fbx = find_rocketbox_fbx(args.rocketbox, entry["corpo"])
            if not head_fbx or not body_fbx:
                print(f"[SKIP] {cid}: manca FBX Rocketbox (testa={entry['testa']} -> {head_fbx}, corpo={entry['corpo']} -> {body_fbx})")
                skipped += 1
                continue

            out_fbx = os.path.join(args.fuori, f"{cid}.fbx")
            if args.dry_run:
                print(f"[OK] {cid}: {entry['testa']} + {entry['corpo']} -> {out_fbx}")
                ok += 1
                continue

            tmp_blend = os.path.join(tmp, f"{cid}.blend")
            if entry["testa"] == entry["corpo"]:
                import_single_to_blend(blender_exe, head_fbx, tmp_blend)
            else:
                subprocess.run([
                    blender_exe, "-b", "--python", os.path.join(TOOLS_DIR, "rocketbox_vestito.py"),
                    "--", head_fbx, body_fbx, tmp_blend
                ] + (["--tieni-cappello"] if entry.get("cappello") else []), check=True)

            if entry.get("spalline"):   # divise dei carabinieri: controspalline in cima alla spalla
                subprocess.run([blender_exe, "-b", tmp_blend, "--python-exit-code", "1", "--python",
                                os.path.join(TOOLS_DIR, "carabinieri_spalline.py")], check=True)
            if entry.get("trucco") or entry.get("aspetto"):   # eta', capelli, colori dei vestiti, cappello ("aspetto": tutto nella ricetta)
                subprocess.run([blender_exe, "-b", tmp_blend, "--python-exit-code", "1", "--python",
                                os.path.join(TOOLS_DIR, "personaggi_trucco.py"), "--", cid], check=True,
                               env={**os.environ, "SALENTO_RICETTA": os.path.abspath(args.ricetta)})
            rig_cmd = [
                blender_exe, "-b", tmp_blend, "--python", os.path.join(TOOLS_DIR, "rig_ual.py"),
                "--", ual_path, out_fbx
            ]
            if not args.con_anim:
                rig_cmd.append("--solo-mesh")
            if args.viso:
                rig_cmd.append("--viso")
            if entry.get("texSize"):
                rig_cmd += ["--tex-size", str(entry["texSize"])]

            subprocess.run(rig_cmd, check=True)
            if entry.get("aspetto"):   # rilievi e riflessi dei passanti il gioco li usa a 256: inutile tenerli grandi
                tex = os.path.splitext(out_fbx)[0] + "_tex"
                for f in sorted(os.listdir(tex)):
                    if f.endswith(("_normal.png", "_specular.png")):
                        im = bpy.data.images.load(os.path.join(tex, f)); im.scale(256, 256); im.save(); bpy.data.images.remove(im)
            ok += 1
            print(f"[FATTO] {cid} -> {out_fbx}")
            if entry.get("vecchio") is not None:
                print(f"[MANCA] {cid} ha ancora la testa di prima: ora Tools/anziani.py ... {cid} (Blender), poi python3 Tools/corporature.py ... {cid}")

    print(f"\nCompletato: {ok} personaggi pronti, {skipped} saltati.")
    if not args.dry_run and ok > 0:
        print("Ora in Unity lancia: Salento -> Crea animazioni personaggi")


if __name__ == "__main__":
    main()
