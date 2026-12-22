using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>Cartelli o disegni a terra di un tipo (Tools/viabilita.py, segnali_minori.py, segnali_strade.py).</summary>
    [Serializable]
    public class OsmSegnale
    {
        /// <summary>Nome del segnale, o "=stile|altezza delle lettere|testo" per un pannello scritto.</summary>
        public string k;
        /// <summary>Cartelli: x, y sull'asse della via, verso di chi legge (bussola), larghezza della via (negativa = senso unico,
        /// 0 = il palo sta proprio lì), altezza del centro. A terra: x, y, verso di chi legge, largo, lungo.</summary>
        public List<float> p = new List<float>();
    }

    /// <summary>Targa sul muro: un segnale, o una scritta ("stile|altezza delle lettere", testo con "|" per andare a capo).</summary>
    [Serializable]
    public class OsmTarga
    {
        public string k, t;
        /// <summary>Per ogni targa: x, y sul muro, verso di chi legge, altezza del centro.</summary>
        public List<float> p = new List<float>();
    }

    /// <summary>
    /// Segnaletica stradale: cartelli e pannelli scritti su palo, targhe sui muri, linee, frecce e scritte sull'asfalto, posti auto,
    /// delineatori. Posizioni da Tools/viabilita.py (paesi) e Tools/segnali_strade.py (strade fra i paesi), disegni da
    /// Tools/genera_segnali.py. Tutto finisce nelle mesh unite; qui restano solo le linee di stop e precedenza, per il traffico.
    /// </summary>
    public static class Segnaletica
    {
        [Serializable] class Segno { public string k; public int c, f; public float m, l = 1f, h = 1f; }
        [Serializable]
        class Elenco
        {
            public int colonne = 16, righe = 8;
            public List<Segno> segni = new List<Segno>(), terra = new List<Segno>();
            public string lettere = "";
            public List<float> passi = new List<float>();
            public List<string> stili = new List<string>();
        }
        [Serializable]
        class Strade
        {
            public List<OsmSegnale> segnali = new List<OsmSegnale>(), terra = new List<OsmSegnale>();
            public List<float> linee = new List<float>();
        }
        struct Linea { public Vector3 p, verso; public float mezza; public bool stop; }
        struct Palo { public Vector3 q; public float cima; public bool trovato, inStrada, esatto, muro; }

        const float Vernice = 0.062f;       // come la mezzeria, appena sopra l'asfalto
        const float VerniceFuori = 0.046f;  // le strade fra i paesi hanno l'asfalto un po' più basso
        const float Casella = 32f / 19f;    // riga di scritta alta così, rispetto alle maiuscole (genera_segnali.py)
        const int LettereRiga = 32, RigheLettere = 16;

        static Dictionary<string, Segno> s_segni, s_terra;
        static readonly Dictionary<char, int> s_lettere = new Dictionary<char, int>();
        static Elenco s_elenco;
        static readonly Dictionary<string, List<Linea>> s_linee = new Dictionary<string, List<Linea>>();

        public static void Clear(string paese) => s_linee.Remove(paese);

        /// <summary>Metri dal muso alla linea di stop o precedenza davanti; infinito se non c'è.</summary>
        public static float Davanti(Vector3 muso, Vector3 avanti, out Vector3 linea, out bool stop)
        {
            float best = float.PositiveInfinity;
            linea = default; stop = false;
            foreach (var l in s_linee.Values)
                foreach (var b in l)
                {
                    float d = Semafori.Davanti(b.p, b.verso, b.mezza, muso, avanti, 30f);
                    if (d < best) { best = d; linea = b.p; stop = b.stop; }
                }
            return best;
        }

        static void Carica()
        {
            if (s_elenco != null) return;
            var ta = Resources.Load<TextAsset>("Salento/segnali");
            s_elenco = ta != null ? JsonUtility.FromJson<Elenco>(ta.text) : new Elenco();
            s_segni = new Dictionary<string, Segno>();
            s_terra = new Dictionary<string, Segno>();
            foreach (var s in s_elenco.segni) s_segni[s.k] = s;
            foreach (var s in s_elenco.terra) s_terra[s.k] = s;
            for (int i = 0; i < s_elenco.lettere.Length; i++) s_lettere[s_elenco.lettere[i]] = i;
        }

        static void Versi(float gradi, out Vector3 verso, out Vector3 destra)
        {
            float a = gradi * Mathf.Deg2Rad;
            verso = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
            destra = new Vector3(verso.z, 0f, -verso.x);
        }

        /// <summary>libero(punto, margine dalle case, margine dalle strade) come per i lampioni.</summary>
        public static System.Collections.IEnumerator Costruisci(OsmTownData data, Vector3 centro, float raggio, MeshBatcher props,
            SalentoMaterials mats, Func<Vector3, float, float, bool> libero, List<Vector2> arredi)
        {
            Carica();
            var linee = s_linee[data.town] = new List<Linea>();
            var bianco = props.Get(mats.Faro);
            int fatti = 0;
            foreach (var tipo in data.segnali)
            {
                if (tipo.k != "strisce" && tipo.k != "stop" && tipo.k != "precedenza") continue;
                for (int i = 0; i + 4 < tipo.p.Count; i += 5)
                {
                    if ((++fatti & 63) == 0) yield return null;
                    Vector3 p = centro + new Vector3(tipo.p[i], 0f, tipo.p[i + 1]);
                    Versi(tipo.p[i + 2], out var verso, out var destra);
                    float larga = Mathf.Abs(tipo.p[i + 3]);
                    if (tipo.k == "strisce")
                    {
                        // larghe mezzo metro, una ogni metro, lunghe 3 m nel verso della via
                        for (float t = -larga * 0.5f + 0.5f; t <= larga * 0.5f - 0.4f; t += 1f)
                            Rettangolo(bianco, p + destra * t, verso, destra, 0.5f, 3f, Vernice);
                        continue;
                    }
                    bool stop = tipo.k == "stop";
                    linee.Add(new Linea { p = p, verso = verso, mezza = larga * 0.5f, stop = stop });
                    // sulle chianche del centro storico non si dipinge
                    if (larga >= 7f || data.Norma(new Vector2(p.x - centro.x, p.z - centro.z)) > 0.45f)
                        ATerra(props, mats, bianco, p, verso, destra, larga, tipo.p[i + 3] < 0f, stop);
                }
            }
            var passi = Terra(data.terra, centro, props, mats, Vernice);
            while (passi.MoveNext()) yield return null;
            passi = Cartelli(data.segnali, centro, props, mats, libero, arredi, data.town);
            while (passi.MoveNext()) yield return null;
            passi = Targhe(data.targhe, centro, props, mats, libero);
            while (passi.MoveNext()) yield return null;
        }

        /// <summary>Le strade fra i paesi, da segnali_strade.json: tutto in coordinate di gioco, i pali già al loro posto.</summary>
        public static void FraIPaesi(MeshBatcher props, SalentoMaterials mats)
        {
            var ta = Resources.Load<TextAsset>("Salento/segnali_strade");
            if (ta == null) return;
            Carica();
            var d = JsonUtility.FromJson<Strade>(ta.text);
            var linee = s_linee["strade"] = new List<Linea>();
            for (int i = 0; i + 4 < d.linee.Count; i += 5)
            {
                Versi(d.linee[i + 2], out var verso, out _);
                linee.Add(new Linea { p = new Vector3(d.linee[i], 0f, d.linee[i + 1]), verso = verso, mezza = d.linee[i + 3] * 0.5f, stop = d.linee[i + 4] > 0.5f });
            }
            var passi = Terra(d.terra, Vector3.zero, props, mats, VerniceFuori);
            while (passi.MoveNext()) { }
            passi = Cartelli(d.segnali, Vector3.zero, props, mats, null, null, "");
            while (passi.MoveNext()) { }
        }

        // ---- cartelli

        static System.Collections.IEnumerator Cartelli(List<OsmSegnale> segnali, Vector3 centro, MeshBatcher props, SalentoMaterials mats,
            Func<Vector3, float, float, bool> libero, List<Vector2> arredi, string paese)
        {
            // più segnali nello stesso punto stanno su un palo solo, alto quanto basta per tutti
            var pali = new Dictionary<(int, int, int), Palo>();
            var dati = SalentoWorld.Instance != null && SalentoWorld.Instance.Data != null ? SalentoWorld.Instance.Data.towns.Find(t => t.id == paese) : null;
            int fatti = 0, senzaPosto = 0;
            foreach (var tipo in segnali)
            {
                if (tipo.k == "strisce") continue;
                bool scritta = tipo.k[0] == '=', gate = tipo.k == "paese" || tipo.k == "fine_paese";
                s_segni.TryGetValue(tipo.k, out var segno);
                string[] parti = scritta ? tipo.k.Substring(1).Split('|') : null;
                float cap = scritta ? float.Parse(parti[1], System.Globalization.CultureInfo.InvariantCulture) : 0f;
                float largo = scritta ? Larga(parti[2]) * cap * Casella : gate ? 2f : segno != null ? segno.m * segno.l : 0f;
                float altoSegno = scritta ? cap * Casella : gate ? 0.5f : segno != null ? segno.m * segno.h : 0f;
                if (largo <= 0f && tipo.k != "delineatore" && tipo.k != "cono") continue;
                for (int i = 0; i + 4 < tipo.p.Count; i += 5)
                {
                    if ((++fatti & 63) == 0) yield return null;
                    Vector3 p = centro + new Vector3(tipo.p[i], 0f, tipo.p[i + 1]);
                    float larga = Mathf.Abs(tipo.p[i + 3]), alto = tipo.p[i + 4];
                    Versi(tipo.p[i + 2], out var verso, out var destra);
                    if (tipo.k == "delineatore") { Delineatore(props, mats, p, verso, destra); continue; }
                    if (tipo.k == "cono") { Cono(props, mats, p); continue; }

                    var chiave = (Mathf.RoundToInt(tipo.p[i] * 10f), Mathf.RoundToInt(tipo.p[i + 1] * 10f), Mathf.RoundToInt(tipo.p[i + 2]) * 1000 + Mathf.RoundToInt(larga * 10f));
                    if (!pali.TryGetValue(chiave, out var palo))
                    {
                        palo.esatto = larga <= 0f;
                        palo.q = p;
                        palo.trovato = palo.esatto && (libero == null || libero(p, 0.1f, -1000f));
                        // sul marciapiede a destra; dove non c'è posto un po' più avanti o indietro, o rasente al muro
                        for (int t = 0; t < 15 && !palo.trovato && !palo.esatto; t++)
                        {
                            int lungo = t / 3;                                        // 0, -1, 1, -2, 2
                            float fuori = t % 3 == 0 ? 0.6f : t % 3 == 1 ? 0.3f : -0.2f;
                            palo.q = p + destra * (larga * 0.5f + fuori) + verso * ((lungo & 1) == 1 ? -(lungo + 1) / 2 : lungo / 2);
                            palo.inStrada = fuori < 0f;
                            palo.trovato = libero(palo.q, 0.1f, palo.inStrada ? -0.5f : 0.1f);
                        }
                        // vicoli dove il palo non ci sta: il segnale sporge dal muro della casa, a bandiera
                        for (float t = Mathf.Max(0.8f, larga * 0.5f - 0.5f); t < larga * 0.5f + 2f && !palo.trovato && !palo.esatto; t += 0.1f)
                        {
                            palo.q = p + destra * t;
                            palo.muro = palo.trovato = !libero(palo.q, 0f, -1000f);
                        }
                        if (palo.trovato && !palo.muro && arredi != null) arredi.Add(new Vector2(palo.q.x, palo.q.z));
                        if (palo.trovato && !palo.muro && !palo.inStrada && (libero == null || !palo.esatto)) DettagliCampagna.AddTronco(Rilievo.Su(palo.q), 0.05f, 2f);
                    }
                    if (!palo.trovato) { senzaPosto++; pali[chiave] = palo; continue; }
                    if (gate)
                    {
                        // inizio e fine del centro abitato: 2 x 0,5 m su due pali
                        var frazione = dati != null ? dati.Frazione(new Vector2(tipo.p[i], tipo.p[i + 1])) : null;
                        string nome = (tipo.k == "paese" ? "paese_" : "fine_") + (frazione != null ? frazione.id : paese);
                        var img = Resources.Load<Texture2D>("Salento/Cartelli/" + nome);
                        if (img == null) continue;
                        MeshBatcher.Ancora(Rilievo.Quota(palo.q.x, palo.q.z));
                        var zinco = props.Get(mats.Zincato);
                        for (int s = -1; s <= 1; s += 2) zinco.AddCylinder(palo.q + destra * (0.7f * s) + verso * 0.05f, 0.03f, alto + 0.25f, 5);
                        Lastra(props.Get(mats.Get("cartello_" + nome, Color.white, 0.1f, img)), zinco, palo.q + Vector3.up * alto, verso, destra, 2f, 0.5f, 1f, 1f, 4, new Rect(0, 0, 1, 1));
                        MeshBatcher.FineAncora();
                        pali[chiave] = palo;
                        continue;
                    }
                    if (!palo.muro) palo.cima = Mathf.Max(palo.cima, alto + altoSegno * 0.5f);
                    pali[chiave] = palo;
                    Vector3 c = palo.q - verso * 0.045f + Vector3.up * alto;   // davanti al palo: dietro ce ne può stare un altro per chi viene di là
                    // un pannello lungo che finirebbe nel muro si sposta verso la strada
                    if (palo.muro)
                    {
                        props.Get(mats.Zincato).AddBox(c - destra * 0.1f + verso * 0.03f, new Vector3(0.3f, 0.04f, 0.03f), Mathf.Atan2(verso.x, verso.z) * Mathf.Rad2Deg);
                        c -= destra * (largo * 0.5f + 0.12f);
                    }
                    else if (largo > 0.7f && libero != null && !libero(palo.q + destra * (largo * 0.5f), 0f, -1000f)) c -= destra * (largo * 0.5f - 0.12f);
                    if (scritta)
                    {
                        MeshBatcher.Ancora(Rilievo.Quota(palo.q.x, palo.q.z));   // rigido: su un pendio non si storce
                        Scritta(props.Get(mats.Scritte), c, verso, destra, s_elenco.stili.IndexOf(parti[0]), cap * Casella, parti[2]);
                        var retro = props.Get(mats.Zincato);
                        Vector3 b = c + verso * 0.012f, su = Vector3.up * (altoSegno * 0.5f), l = destra * (largo * 0.5f);
                        retro.AddQuad(b + l - su, b + l + su, b - l + su, b - l - su);
                        MeshBatcher.FineAncora();
                    }
                    else Lastra(props.Get(mats.Segnali), props.Get(mats.Zincato), c, verso, destra, segno.m, segno.m, segno.l, segno.h, segno.f, Casa(segno));
                }
            }
            var mb = props.Get(mats.Zincato);
            var tubi = new Dictionary<(int, int), (Vector3 q, float cima)>();      // segnali schiena a schiena: un tubo solo
            foreach (var palo in pali.Values)
            {
                if (!palo.trovato || palo.cima <= 0f) continue;
                var dove = (Mathf.RoundToInt(palo.q.x * 10f), Mathf.RoundToInt(palo.q.z * 10f));
                tubi[dove] = (palo.q, tubi.TryGetValue(dove, out var t) ? Mathf.Max(t.cima, palo.cima) : palo.cima);
            }
            foreach (var (q, cima) in tubi.Values) mb.AddCylinder(q, 0.03f, cima, 5);
            Debug.Log($"[Salento] Segnaletica di {(paese == "" ? "le strade fra i paesi" : paese)}: {fatti} cartelli su {pali.Count} pali, {senzaPosto} senza posto");
        }

        static Rect Casa(Segno s) => new Rect((float)(s.c % s_elenco.colonne) / s_elenco.colonne, 1f - (s.c / s_elenco.colonne + 1f) / s_elenco.righe,
            1f / s_elenco.colonne, 1f / s_elenco.righe);

        /// <summary>Targhe sui muri: solo dove il muro c'è davvero e davanti è libero (un monumento può aver tolto la casa).</summary>
        static System.Collections.IEnumerator Targhe(List<OsmTarga> targhe, Vector3 centro, MeshBatcher props, SalentoMaterials mats, Func<Vector3, float, float, bool> libero)
        {
            int fatte = 0;
            foreach (var targa in targhe)
            {
                var parti = targa.k.Split('|');
                s_segni.TryGetValue(targa.k, out var segno);
                float cap = segno == null && parti.Length > 1 ? float.Parse(parti[1], System.Globalization.CultureInfo.InvariantCulture) : 0f;
                if (segno == null && cap <= 0f) continue;
                for (int i = 0; i + 3 < targa.p.Count; i += 4)
                {
                    if ((++fatte & 31) == 0) yield return null;
                    Vector3 p = centro + new Vector3(targa.p[i], 0f, targa.p[i + 1]);
                    Versi(targa.p[i + 2], out var verso, out var destra);
                    if (libero(p + verso * 0.35f, 0f, -1000f) || !libero(p - verso * 0.35f, 0f, -1000f)) continue;
                    MeshBatcher.Ancora(Rilievo.Quota(p.x, p.z));
                    Vector3 c = p - verso * 0.045f + Vector3.up * targa.p[i + 3];
                    if (segno != null) Lastra(props.Get(mats.Segnali), props.Get(mats.Zincato), c, verso, destra, segno.m, segno.m, segno.l, segno.h, segno.f, Casa(segno));
                    else Scritta(props.Get(mats.Scritte), c, verso, destra, s_elenco.stili.IndexOf(parti[0]), cap * Casella, targa.t);
                    MeshBatcher.FineAncora();
                }
            }
        }

        /// <summary>Larghezza di una riga di testo, in caselle.</summary>
        static float Larga(string riga)
        {
            float l = 0f;
            foreach (char ch in riga) if (s_lettere.TryGetValue(ch, out int k)) l += s_elenco.passi[k] / 32f;
            return l;
        }

        /// <summary>Scritta con le lettere di segnali_scritte.png, centrata in c: ogni lettera si porta dietro il suo fondo, e le righe
        /// più corte si riempiono ai lati.</summary>
        static void Scritta(MeshBuilder mb, Vector3 c, Vector3 verso, Vector3 destra, int stile, float casella, string testo)
        {
            if (stile < 0) return;
            var righe = testo.Split('|');
            float larga = 0f;
            foreach (var r in righe) larga = Mathf.Max(larga, Larga(r) * casella);
            for (int r = 0; r < righe.Length; r++)
            {
                float y = ((righe.Length - 1) * 0.5f - r) * casella, x = -larga * 0.5f, bordo = (larga - Larga(righe[r]) * casella) * 0.5f;
                if (bordo > 0.005f) x = Lettera(mb, c, verso, destra, stile, casella, x, y, ' ', bordo);
                foreach (char ch in righe[r])
                    if (s_lettere.TryGetValue(ch, out int k)) x = Lettera(mb, c, verso, destra, stile, casella, x, y, ch, s_elenco.passi[k] / 32f * casella);
                if (bordo > 0.005f) Lettera(mb, c, verso, destra, stile, casella, x, y, ' ', bordo);
            }
        }

        static float Lettera(MeshBuilder mb, Vector3 c, Vector3 verso, Vector3 destra, int stile, float casella, float x, float y, char ch, float largo)
        {
            int k = s_lettere[ch], riga = stile * 3 + k / LettereRiga;
            float mezza = s_elenco.passi[k] / 32f * 0.5f, u = k % LettereRiga + 0.5f;
            float u0 = (u - mezza) / LettereRiga, u1 = (u + mezza) / LettereRiga, v0 = 1f - (riga + 1f) / RigheLettere, v1 = 1f - (float)riga / RigheLettere;
            Vector3 a = c + destra * x + Vector3.up * (y - casella * 0.5f), l = destra * largo, su = Vector3.up * casella;
            int i = mb.uvs.Count;
            mb.AddQuad(a, a + su, a + su + l, a + l);
            mb.uvs[i] = new Vector2(u0, v0); mb.uvs[i + 1] = new Vector2(u0, v1); mb.uvs[i + 2] = new Vector2(u1, v1); mb.uvs[i + 3] = new Vector2(u1, v0);
            return x + largo;
        }

        /// <summary>Paletto bianco di margine, con la fascia nera e il catarifrangente: rosso per chi ce l'ha a destra, bianco dall'altra parte.</summary>
        static void Delineatore(MeshBatcher props, SalentoMaterials mats, Vector3 p, Vector3 verso, Vector3 destra)
        {
            props.Get(mats.Faro).AddBox(p, new Vector3(0.12f, 1f, 0.05f), Mathf.Atan2(verso.x, verso.z) * Mathf.Rad2Deg);
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 n = verso * s, d = destra * s, q = p + n * -0.028f + Vector3.up * 0.7f;     // s = 1: la faccia che vede chi va nel verso
                props.Get(mats.VerniceNera).AddQuad(q - d * 0.06f, q - d * 0.06f + Vector3.up * 0.2f, q + d * 0.06f + Vector3.up * 0.2f, q + d * 0.06f);
                q += n * -0.004f + Vector3.up * 0.04f;
                props.Get(s > 0 ? mats.Tenda : mats.Faro).AddQuad(q - d * 0.02f, q - d * 0.02f + Vector3.up * 0.12f, q + d * 0.02f + Vector3.up * 0.12f, q + d * 0.02f);
            }
        }

        static void Cono(MeshBatcher props, SalentoMaterials mats, Vector3 p)
        {
            var arancio = props.Get(mats.Arancione);
            arancio.AddBox(p, new Vector3(0.36f, 0.03f, 0.36f), 0f);
            arancio.AddCylinder(p + Vector3.up * 0.03f, 0.13f, 0.5f, 8, 0.025f);
            props.Get(mats.Faro).AddCylinder(p + Vector3.up * 0.22f, 0.096f, 0.12f, 8, 0.071f, false);
        }

        // ---- a terra

        /// <summary>Linea d'arresto: mezza via, o tutta se è a senso unico.</summary>
        internal static void Riga(MeshBuilder mb, Vector3 p, Vector3 verso, float larga, bool unico, float spessa)
        {
            var destra = new Vector3(verso.z, 0f, -verso.x);
            Rettangolo(mb, unico ? p : p + destra * (larga * 0.25f), verso, destra, unico ? larga - 0.6f : larga * 0.5f - 0.3f, spessa, Vernice);
        }

        /// <summary>Disegni di segnali_terra.png e rettangoli di un colore (linee, zebrature, posti auto).</summary>
        static System.Collections.IEnumerator Terra(List<OsmSegnale> terra, Vector3 centro, MeshBatcher props, SalentoMaterials mats, float y)
        {
            int fatti = 0;
            foreach (var tipo in terra)
            {
                s_terra.TryGetValue(tipo.k, out var segno);
                var mat = segno != null ? mats.SegnaliTerra : tipo.k == "giallo" ? mats.RigaGialla : tipo.k == "blu" ? mats.VerniceBlu : tipo.k == "nero" ? mats.VerniceNera : mats.Faro;
                for (int i = 0; i + 4 < tipo.p.Count; i += 5)
                {
                    if ((++fatti & 255) == 0) yield return null;
                    Versi(tipo.p[i + 2], out var verso, out var destra);
                    var mb = props.Get(mat);
                    int v = mb.uvs.Count;
                    Rettangolo(mb, centro + new Vector3(tipo.p[i], 0f, tipo.p[i + 1]), verso, destra, tipo.p[i + 3], tipo.p[i + 4], y + (segno != null ? 0.002f : 0.001f));
                    if (segno != null) Disegno(mb, v, segno.c);
                }
            }
        }

        /// <summary>Un disegno di segnali_terra.png in un punto qualsiasi, a y metri da terra.</summary>
        internal static void Simbolo(MeshBatcher props, SalentoMaterials mats, string nome, Vector3 p, float gradi, float y)
        {
            Carica();
            if (!s_terra.TryGetValue(nome, out var segno)) return;
            Versi(gradi, out var verso, out var destra);
            var mb = props.Get(mats.SegnaliTerra);
            int v = mb.uvs.Count;
            Rettangolo(mb, p, verso, destra, segno.l, segno.h, y);
            Disegno(mb, v, segno.c);
        }

        /// <summary>Dà a un quadrato di Rettangolo la sua casella di segnali_terra.png (8 x 4).</summary>
        static void Disegno(MeshBuilder mb, int v, int casella)
        {
            const float o = 0.004f;   // un filo dentro la casella, per non prendere il bordo di quella accanto
            float u0 = casella % 8 / 8f + o, u1 = (casella % 8 + 1) / 8f - o, v0 = 1f - (casella / 8 + 1) / 4f + o, v1 = 1f - casella / 8 / 4f - o;
            mb.uvs[v] = new Vector2(u0, v0); mb.uvs[v + 1] = new Vector2(u0, v1); mb.uvs[v + 2] = new Vector2(u1, v1); mb.uvs[v + 3] = new Vector2(u1, v0);
        }

        static void ATerra(MeshBatcher props, SalentoMaterials mats, MeshBuilder bianco, Vector3 p, Vector3 verso, Vector3 destra, float larga, bool unico, bool stop)
        {
            float corsia = unico ? larga - 0.6f : larga * 0.5f - 0.3f;
            Vector3 c = unico ? p : p + destra * (larga * 0.25f);
            if (stop)
            {
                Riga(bianco, p, verso, larga, unico, 0.5f);
                if (corsia < 1.8f || !s_terra.TryGetValue("stop", out var scritta)) return;
                var mb = props.Get(mats.SegnaliTerra);
                int v = mb.uvs.Count;
                Rettangolo(mb, c - verso * 2f, verso, destra, scritta.l, scritta.h, Vernice);
                Disegno(mb, v, scritta.c);
                return;
            }
            int n = Mathf.Max(2, Mathf.FloorToInt(corsia / 0.75f));
            for (int i = 0; i < n; i++)
            {
                Vector3 b = c + destra * ((i + 0.5f - n * 0.5f) * corsia / n) + Vector3.up * Vernice;   // punta verso chi arriva
                bianco.AddTriangle(b - destra * 0.25f, b + destra * 0.25f, b - verso * 0.7f);
            }
        }

        static void Rettangolo(MeshBuilder mb, Vector3 c, Vector3 verso, Vector3 destra, float largo, float lungo, float y)
        {
            c.y = y;
            Vector3 l = verso * (lungo * 0.5f), s = destra * (largo * 0.5f);
            mb.AddQuad(c - l - s, c + l - s, c + l + s, c - l + s, 0.1f);
        }

        /// <summary>Lastra ritagliata sulla sagoma del segnale: fronte verso chi arriva, retro grigio.
        /// lati: 3 triangolo, -3 triangolo rovesciato, 4 rettangolo (l e h = parte della casella occupata), -4 rombo, 8 stop, 12 tondo.</summary>
        static void Lastra(MeshBuilder fronte, MeshBuilder retro, Vector3 c, Vector3 verso, Vector3 destra, float largo, float alto, float l, float h, int lati, Rect uv)
        {
            int n = Mathf.Abs(lati), a = fronte.vertices.Count, b = retro.vertices.Count;
            for (int i = 0; i < n; i++)
            {
                // in senso orario visto da chi legge, nella casella da -0,5 a 0,5
                float g = (lati == 8 ? i + 0.5f : i) * Mathf.PI * 2f / n;
                Vector2 q = lati == 3 ? new Vector2(i == 0 ? 0f : i == 1 ? 0.49f : -0.49f, i == 0 ? 0.457f : -0.393f)
                    : lati == -3 ? new Vector2(i == 0 ? 0f : i == 1 ? -0.49f : 0.49f, i == 0 ? -0.457f : 0.393f)
                    : lati == 4 ? new Vector2((i == 0 || i == 3 ? -1f : 1f) * l, (i < 2 ? 1f : -1f) * h) * 0.492f
                    : new Vector2(Mathf.Sin(g), Mathf.Cos(g)) * (lati == 8 ? 0.53f : 0.495f);
                Vector3 p = c + destra * (q.x * largo) + Vector3.up * (q.y * alto);
                fronte.vertices.Add(p); fronte.normals.Add(-verso);
                fronte.uvs.Add(new Vector2(uv.x + (q.x + 0.5f) * uv.width, uv.y + (q.y + 0.5f) * uv.height));
                retro.vertices.Add(p + verso * 0.015f); retro.normals.Add(verso); retro.uvs.Add(Vector2.zero);
                if (i < 2) continue;
                fronte.triangles.Add(a); fronte.triangles.Add(a + i - 1); fronte.triangles.Add(a + i);
                retro.triangles.Add(b); retro.triangles.Add(b + i); retro.triangles.Add(b + i - 1);
            }
        }
    }
}
