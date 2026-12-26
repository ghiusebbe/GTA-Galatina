"""
Blender: base in scala reale per il modello di un monumento, ed esportazione FBX per Unity.

Crea   (sagoma OSM estrusa, origine già nel punto del luogo, facciata verso -Y = vista frontale):
    blender -b --python Tools/blender_landmark.py -- crea galatina_chiesa_madre
    -> Modelli/galatina_chiesa_madre.blend  (gli edifici vicini sono nella collezione "Riferimento", non esportata)

Esporta (dal .blend modellato; unisce la collezione "Modello" e aggiunge la versione da lontano e le collisioni):
    blender -b Modelli/galatina_chiesa_madre.blend --python Tools/blender_landmark.py -- esporta
    -> Assets/Salento/Modelli/galatina_chiesa_madre.fbx

Assi: in Blender X = est, Y = nord quando heading = 0; l'FBX esce con gli stessi assi in Unity (X, Z).
"""
import json
import math
import os
import sys

import bmesh
import bpy

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
RES = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento")
LAT_M, LON_M = 110574.0, 111320.0  # come GeoProjection.cs
REF_RADIUS = 80.0
LOD1_MIN_SIZE, LOD1_RATIO = 1.0, 0.5   # da lontano: via i pezzi sotto 1 m, metà dei triangoli sul resto
#                                        (bugnati e ringhiere: ob["lod1_min"] = 0.45 nello script del modello li tiene)
#                                        ob["lod1_fermi"] = "mat1,mat2": materiali che da lontano restano com'erano (maioliche, muri a fasce)
#                                        ob["lod1_via"] = "mat1": materiali che da lontano spariscono (telai e croci delle finestre: resta il vetro)
#                                        ob["lod1_sotto"] = -0.5: da lontano via tutto quello che sta sotto questa quota (sale sotto terra)
#                                        ob["lod1_dentro"] = "x0,x1,d0,d1,misura|...": da lontano via i pezzi piu' piccoli di misura (m) che stanno
#                                        dentro questi rettangoli in pianta (coordinate del modello): vasi e attrezzi nelle stanze
#                                        una collezione "Lontano" (scultura.lontano) = pezzi semplici aggiunti solo al LOD1 al posto di quelli
LOD1_LEGGERO = 1500                    # se ne restano già meno di così non si dimezza: si mangerebbe il bordo delle piazze
LOD1_MASSIMO = 25000                    # e mai più di così: alle qualità basse (telefono) si vede quasi sempre questa versione
COLLIDER_MIN_SIZE, COLLIDER_RATIO = 2.0, 0.4   # collisioni: solo i pezzi grandi (muri, gradini, lampioni, panchine)


def meters(lat0, lon0, lat, lon, cos0):
    return (lon - lon0) * LON_M * cos0, (lat - lat0) * LAT_M


def contains(poly, x, y):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def height(b):
    if b["height"] > 0:
        return b["height"]
    if b["kind"] in ("church", "basilica", "cathedral", "chapel"):
        return {"chapel": 9.0, "basilica": 20.0}.get(b["kind"], 15.0)
    return (b["levels"] or 2) * 3.7


def prism(name, pts, h, coll):
    if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])) < 0:
        pts = pts[::-1]                                   # in senso orario le facce guarderebbero dentro
    n = len(pts)
    verts = [(x, y, 0.0) for x, y in pts] + [(x, y, h) for x, y in pts]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def crea(poi_id):
    world = json.load(open(os.path.join(RES, "world.json"), encoding="utf-8"))
    poi = next((p for p in world["pois"] if p["id"] == poi_id), None)
    if not poi:
        sys.exit(f"Luogo '{poi_id}' non trovato in world.json")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    model = bpy.data.collections.new("Modello")
    ref = bpy.data.collections.new("Riferimento")
    scene.collection.children.link(model)
    scene.collection.children.link(ref)

    found = False
    if poi.get("town"):
        town = next(t for t in world["towns"] if t["id"] == poi["town"])
        osm = json.load(open(os.path.join(RES, "towns", poi["town"] + ".json"), encoding="utf-8"))
        cos0 = math.cos(math.radians(world["origin"]["lat"]))

        # stessa posizione che calcola SalentoWorld.ResolvePois / OsmTownBuilder.ToPoints (coordinate relative al paese)
        off = poi.get("offset", {"x": 0, "y": 0})
        px, py = meters(town["lat"], town["lon"], poi.get("lat", town["lat"]), poi.get("lon", town["lon"]), cos0)
        px, py = px + off["x"], py + off["y"]
        sx, sy = meters(town["lat"], town["lon"], osm["centerLat"], osm["centerLon"], cos0)

        # mondo -> locale del prefab: togli il punto e annulla la rotazione Euler(0, heading, 0) di Unity
        a = math.radians(poi.get("heading", 0))
        ca, sa = math.cos(a), math.sin(a)

        def local(x, y):
            dx, dy = x + sx - px, y + sy - py
            return dx * ca - dy * sa, dx * sa + dy * ca

        for i, b in enumerate(osm["buildings"]):
            f = b["points"]
            pts = [local(f[k], f[k + 1]) for k in range(0, len(f) - 1, 2)]
            if len(pts) > 1 and pts[0] == pts[-1]:
                pts.pop()
            if len(pts) < 3 or min(math.hypot(x, y) for x, y in pts) > REF_RADIUS:
                continue
            if not found and contains(pts, 0.0, 0.0):
                found = True
                prism(poi_id, pts, height(b), model)
            else:
                ob = prism(f"edificio_{i}", pts, height(b), ref)
                ob.display_type = "WIRE"
                ob.hide_select = True

    if not found:
        print(f"ATTENZIONE: nessuna sagoma OSM sotto '{poi_id}': parti da zero (o correggi lat/lon/offset)")

    os.makedirs(os.path.join(ROOT, "Modelli"), exist_ok=True)
    out = os.path.join(ROOT, "Modelli", poi_id + ".blend")
    if os.path.exists(out):
        sys.exit(f"{out} esiste già: non lo sovrascrivo")
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("Creato", out)


def _islands(bm):
    """pezzi staccati della mesh, ognuno con la diagonale del suo ingombro."""
    bm.faces.ensure_lookup_table()
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        seen.add(f.index)
        stack, verts = [f], set()
        while stack:
            g = stack.pop()
            verts.update(g.verts)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        cs = [v.co for v in verts]
        diag = math.dist([min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)])
        out.append((diag, verts))
    return out


def _raddrizza(bm):
    """Gira in fuori i pezzi chiusi con le facce verso l'interno: in Unity da fuori sparirebbero (i fianchi della
    Chiesa Madre erano una scatola aperta)."""
    seen, girati = set(), 0
    bm.faces.index_update()
    for f in bm.faces:
        if f.index in seen:
            continue
        seen.add(f.index)
        pezzo, chiuso = [f], True
        for g in pezzo:                                   # la lista cresce mentre la si scorre
            for e in g.edges:
                chiuso = chiuso and len(e.link_faces) == 2
                for k in e.link_faces:
                    if k.index not in seen:
                        seen.add(k.index)
                        pezzo.append(k)
        if chiuso and sum(g.calc_center_median().dot(g.normal) * g.calc_area() for g in pezzo) < -1e-6:
            bmesh.ops.reverse_faces(bm, faces=pezzo)
            girati += 1
    if girati:
        print(f"  {girati} pezzi avevano le facce girate verso l'interno: raddrizzati")


def _variant(bm, name, materials, min_size, ratio, coll, massimo=None, fermi=(), via=(), spigoli=False, sotto=None, dentro=()):
    """copia della mesh senza i pezzi più piccoli di min_size (m) e alleggerita a ratio (e comunque sotto `massimo` triangoli).
    fermi: materiali che non si alleggeriscono (disegni a colori come le maioliche: accorpando i triangoli si mescolano).
    spigoli: dopo la saldatura gli angoli oltre 50 gradi restano vivi (muri fatti di facce staccate, che da lontano sembrerebbero gonfi).
    sotto: quota sotto cui da lontano non serve niente (una sala sotto terra).
    dentro: rettangoli (x0, x1, d0, d1, misura) in cui spariscono i pezzi piu' piccoli di misura."""
    b = bm.copy()
    if sotto is not None:
        bmesh.ops.delete(b, geom=[f for f in b.faces if max(v.co.z for v in f.verts) < sotto], context="FACES")
    if via:
        via = {i for i, m in enumerate(materials) if m and m.name in via}
        bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in via], context="FACES")
    b.faces.index_update()
    interno = lambda diag, verts: any(diag < m and all(x0 < v.co.x < x1 and d0 < -v.co.y < d1 for v in verts) for x0, x1, d0, d1, m in dentro)
    small = list({v for diag, verts in _islands(b) if diag < min_size or interno(diag, verts) for v in verts})
    bmesh.ops.delete(b, geom=small, context="VERTS")
    if massimo and len(b.faces) < LOD1_LEGGERO:
        ratio = 1.0
    if ratio < 1:
        # superfici fatte di triangoli staccati (rocce, falesie): senza saldarli l'alleggerimento ne cancella metà
        # e restano i buchi
        bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=0.001)
        if spigoli:
            for e in b.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(50):
                    e.smooth = False
    fermi = {i for i, m in enumerate(materials) if m and m.name in fermi}
    ferme = None
    if ratio < 1 and fermi:
        ferme = b.copy()
        bmesh.ops.delete(ferme, geom=[f for f in ferme.faces if f.material_index not in fermi], context="FACES")
        bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in fermi], context="FACES")
        massimo = massimo and max(1000, massimo - len(ferme.faces))
    if massimo and via:
        lontani = _lontani(materials)
        massimo -= len(lontani.polygons) if lontani else 0
    if massimo and len(b.faces) and len(b.faces) * ratio > massimo:       # la mesh è già tutta a triangoli; vuota se è tutto fermo o tolto
        ratio = massimo / len(b.faces)
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    for m in materials:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if ratio < 1:
        ob.modifiers.new("dec", "DECIMATE").ratio = ratio
        bpy.context.view_layer.update()
        ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob.modifiers.clear()
    lontani = _lontani(materials) if via else None
    if lontani:
        tutto = bmesh.new()
        tutto.from_mesh(ob.data)
        tutto.from_mesh(lontani)
        tutto.to_mesh(ob.data)
        tutto.free()
        bpy.data.meshes.remove(lontani)
    if ferme:
        tmp = bpy.data.meshes.new("ferme")
        ferme.to_mesh(tmp)
        ferme.free()
        tutto = bmesh.new()
        tutto.from_mesh(ob.data)
        tutto.from_mesh(tmp)
        tutto.to_mesh(ob.data)
        tutto.free()
        bpy.data.meshes.remove(tmp)
    return ob


def _lontani(materials):
    """copia a triangoli dei pezzi della collezione "Lontano", coi materiali numerati come in `materials`."""
    src = bpy.data.collections.get("Lontano")
    obs = [o for o in src.all_objects if o.type == "MESH"] if src else []
    if not obs:
        return None
    b = bmesh.new()
    for o in obs:
        tmp = o.data.copy()
        tmp.transform(o.matrix_world)
        num = [materials.index(m) for m in o.data.materials]
        for p in tmp.polygons:
            p.material_index = num[p.material_index]
        b.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    bmesh.ops.triangulate(b, faces=b.faces[:])
    me = bpy.data.meshes.new("lontani")
    b.to_mesh(me)
    b.free()
    return me


def _collider_a_mano(name, materials, coll):
    """se il .blend ha una collezione "Collider" con delle mesh, le collisioni sono quelle, così come sono:
    serve dove si deve passare da varchi stretti (androni, ponti) che la decimazione rovinerebbe.
    Con ob["versi_giusti"] = True il verso delle facce non si ricalcola: per pavimenti e muri fatti di superfici aperte (cava_tufo)."""
    src = bpy.data.collections.get("Collider")
    obs = [o for o in src.all_objects if o.type == "MESH"] if src else []
    if not obs:
        return None
    b = bmesh.new()
    for o in obs:
        tmp = o.data.copy()
        tmp.transform(o.matrix_world)
        b.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    if not all(o.get("versi_giusti") for o in obs):
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    if materials:
        me.materials.append(materials[0])
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def esporta():
    """Esporta un FBX pensato per girare bene: tutto il modello unito in una mesh sola (pochi draw call) come
    <id>_LOD0, una versione da lontano <id>_LOD1 (Unity crea da solo il LODGroup) e <id>_collider per le collisioni."""
    name = os.path.splitext(os.path.basename(bpy.data.filepath))[0]
    coll = bpy.data.collections.get("Modello")
    if not name or not coll:
        sys.exit("Apri il .blend creato con 'crea' (serve la collezione 'Modello')")
    out_coll = bpy.data.collections.new("Export")
    bpy.context.scene.collection.children.link(out_coll)
    copies = []
    spigoli = any(o.get("lod1_spigoli") for o in coll.all_objects)
    sotto = max([o["lod1_sotto"] for o in coll.all_objects if o is not None and "lod1_sotto" in o], default=None)
    lod1_min = min([o["lod1_min"] for o in coll.all_objects if o is not None and "lod1_min" in o] or [LOD1_MIN_SIZE])
    fermi = {n for o in coll.all_objects if o is not None and "lod1_fermi" in o for n in o["lod1_fermi"].split(",")}
    via = {n for o in coll.all_objects if o is not None and "lod1_via" in o for n in o["lod1_via"].split(",")}
    dentro = [tuple(float(k) for k in q.split(",")) for o in coll.all_objects if o is not None and "lod1_dentro" in o for q in o["lod1_dentro"].split("|")]
    for ob in coll.all_objects:                           # copie indipendenti, poi unite con l'operatore di Blender
        if ob is not None and ob.type == "MESH":
            c = ob.copy()
            c.data = ob.data.copy()
            out_coll.objects.link(c)
            copies.append(c)
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=copies[0], selected_editable_objects=copies):
        bpy.ops.object.join()
    joined = copies[0]
    joined.data.transform(joined.matrix_world)
    joined.matrix_world.identity()
    materials = list(joined.data.materials)
    bm = bmesh.new()
    bm.from_mesh(joined.data)
    # poligoni a molti lati concavi: Unity non sa triangolarli e li scarta (buchi), Blender sì
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bpy.data.objects.remove(joined)
    bm.normal_update()
    _raddrizza(bm)
    lods = [_variant(bm, name + "_LOD0", materials, 0.0, 1.0, out_coll),
            _variant(bm, name + "_LOD1", materials, lod1_min, LOD1_RATIO, out_coll, LOD1_MASSIMO, fermi, via, spigoli, sotto, dentro),
            _collider_a_mano(name + "_collider", materials, out_coll)
            or _variant(bm, name + "_collider", materials, COLLIDER_MIN_SIZE, COLLIDER_RATIO, out_coll)]
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    for ob in lods:
        ob.select_set(True)
        print(f"  {ob.name}: {sum(len(p.vertices) - 2 for p in ob.data.polygons)} triangoli")
    out_dir = os.path.join(ROOT, "Assets", "Salento", "Modelli")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, name + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=out, use_selection=True, object_types={"MESH", "EMPTY"},
        apply_scale_options="FBX_SCALE_ALL", axis_forward="Z", axis_up="Y",
        bake_space_transform=True, path_mode="COPY", embed_textures=False)
    print("Esportato", out)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args[:1] == ["crea"] and len(args) == 2:
    crea(args[1])
elif args[:1] == ["esporta"]:
    esporta()
else:
    sys.exit(__doc__)
