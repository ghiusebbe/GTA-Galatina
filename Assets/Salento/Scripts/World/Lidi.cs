using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Quello che c'è sulle spiagge (Props/spiaggia_*, Tools/modelli/spiaggia.py): ogni tanto un lido con le file di ombrelloni e
    /// lettini, il chiosco, le cabine e la torretta del bagnino; in mezzo la spiaggia libera, con gli ombrelloni e gli asciugamani di
    /// chi se li porta da casa, più fitti vicino alle strade; dietro, la staccionata e i ciuffi d'erba della duna.
    /// Intanto segna anche i posti della gente (GenteMare): chi sta sul lettino, chi fa il bagno, chi al chiosco.
    /// Le posizioni vengono dalla spiaggia stessa (<see cref="Spiagge.Leggi"/>: quanto si è lontani dall'acqua), quindi le file
    /// seguono la riva. Sempre uguali a ogni partita.
    /// </summary>
    public static class Lidi
    {
        const string P = "spiaggia_", Luci = "spiagge";
        const float Acqua = -0.6f;
        const float DistGrandi = 420f, DistOmbrelloni = 340f, DistLettini = 190f, DistPiccoli = 110f;
        static readonly string[] s_stili = { "blu", "paglia", "giallo", "verde" };

        static PropLibrary s_lib;
        static System.Random s_rng;
        static Func<Vector2, float> s_strada;
        static Func<Vector2, bool> s_occupato;
        static Func<Vector2, TownLandMask> s_paese;
        static MeshBuilder s_urti;
        static int s_lidi, s_ombrelloni, s_cose;
        static readonly List<Vector3> s_ingombri = new List<Vector3>();     // chioschi, cabine, barche a riva: x, z, raggio

        static float R(float a, float b) => a + (float)s_rng.NextDouble() * (b - a);
        static bool Caso(float p) => s_rng.NextDouble() < p;

        /// <param name="costa">tutta la costa, con la terra a sinistra</param>
        /// <param name="strada">metri dalla carreggiata più vicina</param>
        /// <param name="occupato">c'è un luogo o una casa?</param>
        /// <param name="paese">la maschera del paese di mare in quel punto, o null</param>
        public static void Posa(List<Riva.Tratto> costa, Transform parent, PropLibrary lib, Func<Vector2, float> strada, Func<Vector2, bool> occupato,
            Func<Vector2, TownLandMask> paese)
        {
            GenteMare.Svuota();
            if (!lib.Has(P + "lido_blu")) return;
            s_lib = lib; s_strada = strada; s_occupato = occupato; s_paese = paese;
            s_lidi = s_ombrelloni = s_cose = 0;
            Lampioni.Clear(Luci);
            foreach (var linea in Catene(costa))
            {
                s_rng = new System.Random(Mathf.RoundToInt(linea[0].x * 7f + linea[0].y * 13f));
                GenteMare.Semina(Mathf.RoundToInt(linea[0].x * 11f + linea[0].y * 5f));
                s_urti = new MeshBuilder();
                s_ingombri.Clear();
                s_tratti.Clear();
                s_primo = GenteMare.Posti.Count;
                Spiaggia(new Linea(linea));
                if (s_urti.triangles.Count == 0) continue;
                var go = new GameObject("Lido (urti)");
                go.transform.SetParent(parent, false);
                go.isStatic = true;
                go.AddComponent<MeshCollider>().sharedMesh = s_urti.ToMesh("Lido");
            }
            Debug.Log($"[Salento] spiagge: {s_lidi} lidi, {s_ombrelloni} ombrelloni, {s_cose} cose posate, {GenteMare.Posti.Count} posti per la gente");
            s_lib = null; s_strada = null; s_occupato = null; s_paese = null; s_urti = null;
        }

        // ------------------------------------------------------------------ la linea di costa

        class Linea
        {
            readonly List<Vector2> m_p;
            readonly float[] m_s;
            public readonly float lunga;
            public Linea(List<Vector2> p)
            {
                m_p = p; m_s = new float[p.Count];
                for (int i = 1; i < p.Count; i++) m_s[i] = m_s[i - 1] + (p[i] - p[i - 1]).magnitude;
                lunga = m_s[p.Count - 1];
            }
            public Vector2 A(float s)
            {
                s = Mathf.Clamp(s, 0f, lunga);
                int k = Array.BinarySearch(m_s, s);
                if (k < 0) k = ~k;
                k = Mathf.Clamp(k, 1, m_p.Count - 1);
                return Vector2.Lerp(m_p[k - 1], m_p[k], Mathf.InverseLerp(m_s[k - 1], m_s[k], s));
            }
            /// <summary>Verso della costa attorno a s, mediato su 'largo' metri (il mare è a destra).</summary>
            public Vector2 Lungo(float s, float largo) => (A(s + largo * 0.5f) - A(s - largo * 0.5f)).normalized;
        }

        /// <summary>I tratti di spiaggia, uniti dove uno comincia dove finisce l'altro.</summary>
        static List<List<Vector2>> Catene(List<Riva.Tratto> costa)
        {
            var fatte = new List<List<Vector2>>();
            foreach (var t in costa)
            {
                if (t.tipo != Riva.Spiaggia || t.punti.Count < 2) continue;
                var prima = fatte.Find(l => (l[l.Count - 1] - t.punti[0]).sqrMagnitude < 25f);
                if (prima != null) prima.AddRange(t.punti); else fatte.Add(new List<Vector2>(t.punti));
            }
            fatte.RemoveAll(l => { float s = 0f; for (int i = 1; i < l.Count; i++) s += (l[i] - l[i - 1]).magnitude; return s < 25f; });
            return fatte;
        }

        static Vector2 Mare(Vector2 lungo) => new Vector2(lungo.y, -lungo.x);
        static float Gira(Vector2 verso) => Mathf.Atan2(verso.x, verso.y) * Mathf.Rad2Deg;

        /// <summary>Sabbia asciutta su cui si può mettere qualcosa. Nei paesi oltre la battigia la sabbia è quella di TerraPaese.</summary>
        static bool Sabbia(Vector2 p, float bordo, out Spiagge.Punto q)
        {
            bool stesa = Spiagge.Leggi(p.x, p.y, out q);
            if (q.acqua < 1f || s_occupato(p)) return false;
            foreach (var i in s_ingombri) if ((new Vector2(i.x, i.y) - p).sqrMagnitude < i.z * i.z) return false;
            var m = s_paese(p);
            if (m == null) return stesa && q.bordo > bordo && q.erba < 0.5f;
            if (m.Sabbiosa(p) < 0.95f) return false;
            float terra = Rilievo.Quota(p.x, p.y);
            q.y = stesa ? Mathf.Max(q.y, terra) : terra;
            return true;
        }

        /// <summary>Il punto a 'metri' dall'acqua, venendo dal mare in linea retta.</summary>
        static bool DallAcqua(Vector2 costa, Vector2 mare, float metri, out Vector2 p)
        {
            p = costa;
            float prima = -99f;
            for (float d = 34f; d > -40f; d -= 2f)
            {
                var q = costa + mare * d;
                Spiagge.Leggi(q.x, q.y, out var s);
                float a = s.acqua == 0f ? -99f : s.acqua;       // fuori dalla superficie: mare aperto
                if (a >= metri && prima > -99f) { p = q + mare * (2f * Mathf.InverseLerp(metri, metri + Mathf.Max(0.01f, a - prima), a)); return true; }
                prima = a;
            }
            return false;
        }

        // ------------------------------------------------------------------ posare

        static void Metti(string nome, Vector2 p, float y, float yaw, float distanza, bool urti = false, bool ombre = true)
        {
            var m = Matrix4x4.TRS(new Vector3(p.x, y, p.y), Quaternion.Euler(0f, yaw, 0f), Vector3.one);
            if (urti) { Porti.Scatole(s_urti, s_lib.Scatole(P + nome), m); s_ingombri.Add(new Vector3(p.x, p.y, nome.StartsWith("chiosco") ? 4.8f : nome.StartsWith("cabina") ? 1.4f : 1.9f)); }
            Porti.SuAcqua(s_lib, P + nome, m, distanza, ombre);
            s_cose++;
        }

        static void Spiaggia(Linea l)
        {
            float s = R(0f, 40f);
            bool lido = Caso(0.4f);
            while (s < l.lunga)
            {
                float fatto = lido ? Lido(l, s) : 0f;
                if (fatto > 0f) s_tratti.Add(new Vector2(s, s + fatto));
                float dopo = fatto > 0f ? s + fatto : s;
                float libera = lido && fatto <= 0f ? 45f : R(140f, 420f);      // non c'era posto: si riprova poco più in là
                Libera(l, dopo, Mathf.Min(l.lunga, dopo + libera));
                s = dopo + libera;
                lido = true;
            }
            Duna(l);
            Bagno(l);
        }

        // ------------------------------------------------------------------ il lido

        /// <summary>Un lido che comincia a s; restituisce quanto è lungo, 0 se non ci sta.</summary>
        static float Lido(Linea l, float s)
        {
            float passo = R(3.5f, 4.2f), fondo = R(3.4f, 4.1f);
            int colonne = 6 + s_rng.Next(9), file = 2 + s_rng.Next(4);
            float largo = colonne * passo + 14f;
            while (s + largo > l.lunga && colonne > 6) { colonne--; largo -= passo; }
            if (s + largo > l.lunga) return 0f;
            Vector2 a = l.A(s), b = l.A(s + largo), centro = l.A(s + largo * 0.5f);
            if ((b - a).magnitude < largo * 0.88f || s_strada(centro) > 900f) return 0f;     // riva troppo storta, o ci si arriva solo a piedi
            Vector2 lungo = (b - a).normalized, mare = Mare(lungo);
            float verso = Gira(mare), davanti = R(4.5f, 6.5f);

            // la prima fila, una colonna alla volta; poi smussata, così segue la riva senza scalini
            var prima = new Vector2[colonne];
            var retro = new float[colonne];
            for (int i = 0; i < colonne; i++)
            {
                Vector2 c = centro + lungo * ((i - (colonne - 1) * 0.5f) * passo);
                if (!DallAcqua(c, mare, davanti, out var p)) return 0f;
                retro[i] = Vector2.Dot(p - centro, mare);
            }
            for (int giro = 0; giro < 2; giro++)
                for (int i = 1; i < colonne - 1; i++) retro[i] = Mathf.Min(retro[i], (retro[i - 1] + retro[i + 1]) * 0.5f);
            for (int i = 0; i < colonne; i++) prima[i] = centro + lungo * ((i - (colonne - 1) * 0.5f) * passo) + mare * retro[i];

            // quante file ci stanno: almeno tre posti su quattro
            int buone = 0;
            for (int j = 0; j < file; j++)
            {
                int ok = 0;
                for (int i = 0; i < colonne; i++) if (Sabbia(prima[i] - mare * (j * fondo + 1f), 2f, out _)) ok++;
                if (ok * 4 < colonne * 3) break;
                buone++;
            }
            if (buone < 2) return 0f;
            file = buone;
            s_lidi++;

            string stile = s_stili[s_rng.Next(s_stili.Length)];
            int corsia = colonne / 2 + s_rng.Next(3) - 1;       // la colonna lasciata libera per la passerella
            for (int j = 0; j < file; j++)
                for (int i = 0; i < colonne; i++)
                {
                    if (i == corsia || Caso(0.03f)) continue;
                    Vector2 p = prima[i] - mare * (j * fondo) + new Vector2(R(-0.12f, 0.12f), R(-0.12f, 0.12f));
                    if (!Sabbia(p, 2f, out var q)) continue;
                    bool chiuso = stile != "paglia" && Caso(j == 0 ? 0.05f : 0.05f + 0.10f * j);     // le file dietro restano vuote più spesso
                    Vector2 palo = p - mare * 0.35f;
                    Insieme();
                    bool gente = GenteMare.Caso() < (chiuso ? 0.1f : 0.72f - 0.08f * j);
                    if (Sabbia(palo, 1.5f, out var qp)) { Metti((chiuso ? "lido_chiuso_" : "lido_") + stile, palo, qp.y, R(0f, 45f), DistOmbrelloni); s_ombrelloni++; }
                    foreach (int lato in s_lati)
                    {
                        if (Caso(0.05f)) continue;
                        Vector2 c = p + lungo * (lato * R(0.68f, 0.86f)) + mare * R(-0.1f, 0.25f);
                        if (!Sabbia(c, 1.5f, out var qc)) continue;
                        bool piatto = chiuso || Caso(0.3f);
                        float yaw = verso + R(-7f, 7f);
                        Metti("lettino_" + stile + (piatto ? "_2" : "_1"), c, qc.y, yaw, DistLettini);
                        if (!gente || GenteMare.Caso() > 0.82f) continue;
                        if (piatto) Qualcuno(GenteMare.Caso() < 0.5f ? GenteMare.Posa.Prono : GenteMare.Posa.Supino, c, qc.y + 0.32f, Quaternion.Euler(0f, yaw, 0f));
                        else Qualcuno(GenteMare.Posa.Lettino, c, qc.y, Quaternion.Euler(0f, yaw, 0f));
                    }
                    if (!chiuso && Caso(0.45f)) Metti("tavolino", p + lungo * 0.12f + mare * 0.25f, q.y, R(0f, 360f), DistPiccoli, false, false);
                }

            // la passerella, dalla riva fin dietro l'ultima fila; in fondo il chiosco da un lato e le cabine dall'altro
            Vector2 testa = prima[corsia];
            float coda = file * fondo + 3f;
            for (float d = 2.5f; d > -coda; d -= 2f)
            {
                Vector2 u = testa + mare * d, v = testa + mare * (d - 2f);
                if (!Sabbia(u, 1.5f, out var qu) || !Sabbia(v, 1.5f, out var qv)) continue;
                Inclinato("passerella_" + (1 + s_rng.Next(2)), u, qu.y, v, qv.y, DistLettini);
            }
            Metti("cestino", testa + lungo * 1.1f - mare * (coda - 1.5f), Quota(testa + lungo * 1.1f - mare * (coda - 1.5f)), 0f, DistPiccoli);

            int da = Caso(0.5f) ? 1 : -1;
            float mezzo = colonne * passo * 0.5f;
            // dietro le file, se la spiaggia è larga; se no in testa, accanto agli ombrelloni
            bool dietro = Chiosco(testa + lungo * (da * 5.5f) - mare * (coda + 3f), verso, lungo, mare);
            if (!dietro && !Chiosco(centro + lungo * (da * (mezzo + 5f)) + mare * (retro[da > 0 ? colonne - 1 : 0] - fondo * 0.8f), verso, lungo, mare)) da = -da;
            int cabine = 3 + s_rng.Next(5);
            for (int k = 0; k < cabine; k++)
            {
                Vector2 p = dietro ? testa - lungo * (da * (3f + k * 1.75f)) - mare * (coda + 1.5f)
                    : centro - lungo * (da * (mezzo + 3f)) + mare * (retro[da > 0 ? 0 : colonne - 1] - 1f - k * 1.75f);
                if (Sabbia(p, 2f, out var q) && Piano(p, 0.7f, 0.5f)) Metti("cabina_" + stile, p, q.y, dietro ? verso : verso + (da > 0 ? 90f : -90f), DistGrandi, true);
            }

            // il bagnino, il pattino pronto, i pedalò in fila
            Vector2 t = testa + lungo * (da * passo * 0.5f) + mare * (davanti - 2.6f);
            if (Sabbia(t, 0f, out var qt))
            {
                Metti("torretta", t, qt.y, verso, DistGrandi, true);
                GenteMare.Metti(GenteMare.Posa.Torretta, new Vector3(t.x, qt.y + 1.84f, t.y), verso, 0, 0).soglia = 0.3f;     // il bagnino: dalle nove alle sette
            }
            Vector2 r = t + lungo * (da * 3f);
            if (Sabbia(r, 0f, out var qr)) Metti("pattino", r, qr.y, verso + R(-12f, 12f), DistOmbrelloni, true);
            if (Caso(0.6f))
                for (int k = 0, n = 2 + s_rng.Next(4); k < n; k++)
                {
                    Vector2 p = prima[da > 0 ? 0 : colonne - 1] - lungo * (da * (4f + k * 2.1f)) + mare * (davanti - 3f);
                    if (Sabbia(p, 0f, out var q)) Metti("pedalo_" + (1 + s_rng.Next(2)), p, q.y, verso + R(-9f, 9f), DistOmbrelloni, true);
                }

            // la fila di boe dove finisce la zona dei bagnanti
            for (float d = -largo * 0.5f; d <= largo * 0.5f; d += 7f)
            {
                Vector2 p = centro + lungo * d + mare * 62f;
                if (Spiagge.Secca(p.x, p.y) || Rilievo.Quota(p.x, p.y) > 0.5f) continue;
                Metti("boa_" + (Mathf.RoundToInt(d / 7f) % 3 == 0 ? 2 : 1), p, Acqua, R(0f, 360f), 260f, false, false);
            }
            return largo;
        }

        static readonly int[] s_lati = { -1, 1 };

        static float Quota(Vector2 p) => Sabbia(p, 0f, out var q) ? q.y : Rilievo.Quota(p.x, p.y);

        /// <summary>I quattro angoli sono sulla sabbia e quasi alla stessa quota?</summary>
        static bool Piano(Vector2 p, float mezzo, float salto)
        {
            float min = 99f, max = -99f;
            for (int k = 0; k < 4; k++)
            {
                if (!Sabbia(p + new Vector2(k % 2 == 0 ? mezzo : -mezzo, k < 2 ? mezzo : -mezzo), 1f, out var q)) return false;
                min = Mathf.Min(min, q.y); max = Mathf.Max(max, q.y);
            }
            return max - min < salto;
        }

        static bool Chiosco(Vector2 p, float verso, Vector2 lungo, Vector2 mare)
        {
            float alto = -99f;
            foreach (float x in s_angoli)
                foreach (float z in s_angoli)
                {
                    if (!Sabbia(p + lungo * (x * 3.6f) + mare * (1f + z * 3.1f), 1f, out var q)) return false;
                    alto = Mathf.Max(alto, q.y);
                }
            if (!Piano(p, 3.3f, 0.75f)) return false;
            string nome = "chiosco_" + (1 + s_rng.Next(3));
            Metti(nome, p, alto - 0.05f, verso, 600f, true);
            var giro = Quaternion.Euler(0f, verso, 0f);
            foreach (var l in s_lib.Luci(P + nome))
            {
                Vector3 luce = new Vector3(p.x, alto, p.y) + giro * l;
                luce.y -= Rilievo.Quota(luce.x, luce.z);        // AddTesta ci somma il terreno
                Lampioni.AddTesta(Luci, luce);
            }
            AlBar(new Vector3(p.x, alto - 0.05f + 0.16f, p.y), verso);
            return true;
        }
        static readonly float[] s_angoli = { -1f, 1f };

        /// <summary>Un pezzo lungo 2 m (sul suo asse z) steso da u a v, inclinato come la sabbia.</summary>
        static void Inclinato(string nome, Vector2 u, float yu, Vector2 v, float yv, float distanza)
        {
            var d = new Vector3(v.x - u.x, yv - yu, v.y - u.y);
            var m = Matrix4x4.TRS(new Vector3((u.x + v.x) * 0.5f, (yu + yv) * 0.5f, (u.y + v.y) * 0.5f), Quaternion.LookRotation(d), Vector3.one);
            Porti.SuAcqua(s_lib, P + nome, m, distanza, false);
            s_cose++;
        }

        // ------------------------------------------------------------------ la spiaggia libera

        /// <summary>Quanta gente ci viene, 0-1: si addensano in certi punti, e dove si arriva in macchina.</summary>
        static float Folla(Vector2 c) => (Mathf.PerlinNoise(c.x / 70f + 31f, c.y / 70f + 17f) * 1.8f - 0.25f) * Mathf.Lerp(1f, 0.35f, Mathf.InverseLerp(100f, 600f, s_strada(c)));

        static void Libera(Linea l, float da, float a)
        {
            for (float s = da + R(2f, 7f); s < a; s += R(2.5f, 8f))
            {
                Vector2 c = l.A(s), lungo = l.Lungo(s, 24f), mare = Mare(lungo);
                if (!Caso(Folla(c))) continue;
                float metri = 2.8f + 12f * Mathf.Pow((float)s_rng.NextDouble(), 1.7f);
                if (!DallAcqua(c, mare, metri, out var p) || !Sabbia(p, 2f, out var q)) continue;
                float verso = Gira(mare) + R(-35f, 35f);
                Vector2 avanti = new Vector2(Mathf.Sin(verso * Mathf.Deg2Rad), Mathf.Cos(verso * Mathf.Deg2Rad)), lato = new Vector2(avanti.y, -avanti.x);
                bool ombra = Caso(0.82f);
                if (ombra) { Metti("ombrellone_" + (1 + s_rng.Next(6)), p, q.y, R(0f, 360f), DistOmbrelloni); s_ombrelloni++; }
                int gente = 1 + s_rng.Next(ombra ? 4 : 2);
                Insieme();
                for (int k = 0; k < gente; k++)
                {
                    Vector2 t = p + lato * ((k - (gente - 1) * 0.5f) * R(1.05f, 1.3f)) + avanti * R(0.3f, 0.9f);
                    if (!Sabbia(t, 1.5f, out var qt)) continue;
                    if (Caso(0.72f)) Steso("telo_" + (1 + s_rng.Next(6)), t, qt.y, verso + R(-14f, 14f));
                    else
                    {
                        string sdraio = "sdraio_" + (1 + s_rng.Next(3));
                        float yaw = verso + R(-20f, 20f);
                        Metti(sdraio, t, qt.y, yaw, DistLettini);
                        if (GenteMare.Caso() < 0.75f) Qualcuno(GenteMare.Posa.Sdraio, t, qt.y, Quaternion.Euler(0f, yaw, 0f));
                    }
                }
                Vicino("borsa_frigo", 0.5f, p, -avanti * 0.5f);
                Vicino("secchiello", 0.22f, p, avanti * 2.4f);
                Vicino("pallone", 0.16f, p, avanti * 2.8f);
                Vicino("materassino_" + (1 + s_rng.Next(2)), 0.18f, p, -avanti * 1.6f);
            }
        }

        static void Vicino(string nome, float quanto, Vector2 p, Vector2 dove)
        {
            if (!Caso(quanto)) return;
            Vector2 c = p + dove + new Vector2(R(-0.7f, 0.7f), R(-0.7f, 0.7f));
            if (Sabbia(c, 1.5f, out var q)) Metti(nome, c, q.y, R(0f, 360f), DistPiccoli);
        }

        /// <summary>Un asciugamano, quasi sempre con qualcuno sopra: inclinato come la sabbia che ha sotto.</summary>
        static void Steso(string nome, Vector2 p, float y, float yaw)
        {
            Vector3 su = Vector3.up;
            if (Spiagge.Leggi(p.x + 0.8f, p.y, out var e) && Spiagge.Leggi(p.x - 0.8f, p.y, out var o) && Spiagge.Leggi(p.x, p.y + 0.8f, out var n) && Spiagge.Leggi(p.x, p.y - 0.8f, out var s))
                su = new Vector3(o.y - e.y, 1.6f, s.y - n.y).normalized;
            var giro = Quaternion.FromToRotation(Vector3.up, su) * Quaternion.Euler(0f, yaw, 0f);
            Porti.SuAcqua(s_lib, P + nome, Matrix4x4.TRS(new Vector3(p.x, y, p.y), giro, Vector3.one), DistPiccoli, false);
            s_cose++;
            float che = GenteMare.Caso();
            if (che < 0.8f) Qualcuno(che < 0.3f ? GenteMare.Posa.Supino : che < 0.54f ? GenteMare.Posa.Prono : GenteMare.Posa.Seduto, p, y + 0.04f, giro);
        }

        // ------------------------------------------------------------------ la gente

        static readonly List<Vector2> s_tratti = new List<Vector2>();       // dove ci sono i lidi, in metri lungo la costa
        static float s_ora;
        static int s_primo;         // il primo posto di questa spiaggia

        /// <summary>Chi sta insieme arriva e se ne va più o meno alla stessa ora.</summary>
        static void Insieme() => s_ora = GenteMare.Fra(0.03f, 0.97f);

        static GenteMare.Posto Qualcuno(GenteMare.Posa posa, Vector2 p, float y, Quaternion giro)
        {
            var o = GenteMare.Metti(posa, new Vector3(p.x, y, p.y), giro);
            o.soglia = Mathf.Clamp(s_ora + GenteMare.Fra(-0.05f, 0.05f), 0.02f, 0.99f);
            return o;
        }

        /// <summary>Ci si può stare in piedi, all'asciutto o con l'acqua non più su del petto?</summary>
        static bool InPiedi(Vector2 p, out float y)
        {
            bool sabbia = Sabbia(p, 0f, out var q);
            y = q.y;
            if (sabbia) return true;
            if (!Spiagge.Leggi(p.x, p.y, out q) || q.acqua >= 1f || q.y < Acqua - 0.85f || s_occupato(p)) return false;
            foreach (var i in s_ingombri) if ((new Vector2(i.x, i.y) - p).sqrMagnitude < i.z * i.z) return false;
            y = q.y;
            return true;
        }

        /// <summary>Uno da solo che guarda verso 'gradi', o due o tre in cerchio che chiacchierano.</summary>
        static void InCerchio(Vector2 p, int quanti, float gradi)
        {
            for (int k = s_primo; k < GenteMare.Posti.Count; k++)        // qui c'è già qualcuno
            {
                var o = GenteMare.Posti[k];
                if (!o.SiMuove && (new Vector2(o.p.x, o.p.z) - p).sqrMagnitude < 1.7f * 1.7f) return;
            }
            float giro = GenteMare.Fra(0f, 360f), raggio = quanti < 2 ? 0f : GenteMare.Fra(0.5f, 0.68f);
            for (int k = 0; k < quanti; k++)
            {
                float a = quanti < 2 ? gradi : giro + k * 360f / quanti + GenteMare.Fra(-14f, 14f);
                Vector2 q = p - new Vector2(Mathf.Sin(a * Mathf.Deg2Rad), Mathf.Cos(a * Mathf.Deg2Rad)) * raggio;
                if (!InPiedi(q, out float y)) continue;
                float che = GenteMare.Caso();
                Qualcuno(quanti > 1 && (k == 0 || che < 0.35f) ? GenteMare.Posa.Parla : che < 0.6f ? GenteMare.Posa.Braccia : GenteMare.Posa.InPiedi, q, y, Quaternion.Euler(0f, a, 0f));
            }
        }

        /// <summary>In acqua e lungo la riva: chi si bagna, chi nuota, chi chiacchiera, chi passeggia. Di più davanti ai lidi.</summary>
        static void Bagno(Linea l)
        {
            float letta = -99f, folla = 0f;
            float Gente(float s)
            {
                foreach (var t in s_tratti) if (s > t.x && s < t.y) return 0.85f;
                if (Mathf.Abs(s - letta) > 20f) { folla = Folla(l.A(s)); letta = s; }
                return folla;
            }
            for (float s = GenteMare.Fra(2f, 12f); s < l.lunga; s += GenteMare.Fra(4f, 12f))
            {
                if (GenteMare.Caso() > Gente(s)) continue;
                Vector2 c = l.A(s), lungo = l.Lungo(s, 24f), mare = Mare(lungo);
                Insieme();
                float che = GenteMare.Caso();
                if (che < 0.72f)
                {
                    // con l'acqua alle caviglie o alla vita, o sul bagnasciuga
                    float metri = che < 0.5f ? -GenteMare.Fra(4f, 25f) : GenteMare.Fra(0.6f, 2.6f);
                    int quanti = GenteMare.Caso() < 0.35f ? 1 : GenteMare.Caso() < 0.65f ? 2 : 3;
                    if (DallAcqua(c, mare, metri, out var p)) InCerchio(p, quanti, Gira(mare) + GenteMare.Fra(-70f, 70f));
                    continue;
                }
                // al largo, ma prima delle boe
                float largo = GenteMare.Fra(38f, 56f), avanti = GenteMare.Fra(18f, 45f);
                Vector2 da = c + mare * largo, fine = l.A(s + avanti);
                fine += Mare(l.Lungo(s + avanti, 24f)) * largo;
                if (!Fondo(da)) continue;
                const float Sotto = Acqua - 1.12f;       // la stessa quota di chi nuota in Ped
                if (che > 0.88f || (fine - da).magnitude < 10f || !Fondo(fine) || !Fondo((da + fine) * 0.5f)) { Qualcuno(GenteMare.Posa.Galleggia, da, Sotto, Quaternion.Euler(0f, GenteMare.Fra(0f, 360f), 0f)); continue; }
                Qualcuno(GenteMare.Posa.Nuota, da, Sotto, Quaternion.identity).via = new List<Vector3> { new Vector3(da.x, Sotto, da.y), new Vector3(fine.x, Sotto, fine.y) };
            }
            for (float s = GenteMare.Fra(5f, 60f); s < l.lunga; s += GenteMare.Fra(60f, 150f))
            {
                if (GenteMare.Caso() > Gente(s) + 0.2f) continue;
                float metri = GenteMare.Fra(0.6f, 1.8f), quanto = GenteMare.Fra(50f, 130f);
                Insieme();
                var uno = Passeggia(l, s, metri, quanto);
                if (uno == null || GenteMare.Caso() > 0.45f) continue;
                var due = Passeggia(l, s, metri + 0.85f, uno.Lunga);
                if (due != null) due.soglia = uno.soglia;       // in due: alla stessa altezza della riva
            }
        }

        /// <summary>L'acqua è alta: chi nuota non striscia sul fondo.</summary>
        static bool Fondo(Vector2 p) => (!Spiagge.Leggi(p.x, p.y, out var q) || q.y < Acqua - 1.3f) && Rilievo.Quota(p.x, p.y) < 0.5f && !s_occupato(p);

        static GenteMare.Posto Passeggia(Linea l, float s, float metri, float quanto)
        {
            var via = new List<Vector3>();
            for (float d = 0f; d <= quanto && s + d < l.lunga; d += 4f)
            {
                if (!DallAcqua(l.A(s + d), Mare(l.Lungo(s + d, 24f)), metri, out var p) || !InPiedi(p, out float y)) break;
                var q = new Vector3(p.x, y, p.y);
                if (via.Count > 0 && (q - via[via.Count - 1]).magnitude > 7f) break;
                via.Add(q);
            }
            if (via.Count < 6) return null;
            var o = Qualcuno(GenteMare.Posa.Cammina, new Vector2(via[0].x, via[0].z), via[0].y, Quaternion.identity);
            o.via = via;
            return o;
        }

        /// <summary>Chi serve dietro al banco, chi è seduto sugli sgabelli, chi beve in piedi. p è in mezzo alla pedana.</summary>
        static void AlBar(Vector3 p, float verso)
        {
            var giro = Quaternion.Euler(0f, verso, 0f);
            var barista = GenteMare.Metti(GenteMare.Posa.InPiedi, p + giro * new Vector3(GenteMare.Fra(-1.2f, 0.6f), 0f, 0.25f), verso, 0, GenteMare.Caso() < 0.5f ? 1 : 2);
            barista.bar = barista.fisso = true;
            foreach (float x in s_sgabelli)
            {
                Insieme();
                if (GenteMare.Caso() > 0.65f) continue;
                Vector3 q = p + giro * new Vector3(x, 0f, 1.85f);
                Qualcuno(GenteMare.Posa.Sgabello, new Vector2(q.x, q.z), q.y, Quaternion.Euler(0f, verso + 180f + GenteMare.Fra(-15f, 15f), 0f)).bar = true;
            }
            foreach (float x in s_angoli)
            {
                Insieme();
                if (GenteMare.Caso() > 0.7f) continue;
                Vector3 c = p + giro * new Vector3(x * GenteMare.Fra(1.3f, 2.1f), 0f, 3.05f);
                float a = GenteMare.Fra(0f, 180f);
                for (int k = 0; k < 2; k++)
                {
                    var g = Quaternion.Euler(0f, a + k * 180f, 0f);
                    Vector3 q = c - g * Vector3.forward * 0.42f;
                    Qualcuno(k == 0 ? GenteMare.Posa.Parla : GenteMare.Posa.Braccia, new Vector2(q.x, q.z), q.y, g).bar = true;
                }
            }
        }
        static readonly float[] s_sgabelli = { -1.7f, -0.5f, 1.1f, 2.1f };

        // ------------------------------------------------------------------ la duna

        /// <summary>Al piede della duna: a tratti la staccionata, e dappertutto i ciuffi alti d'erba.</summary>
        static void Duna(Linea l)
        {
            Vector2 prima = default;
            float quota = 0f;
            bool attaccata = false;
            for (float s = 1f; s < l.lunga; s += 1f)
            {
                Vector2 c = l.A(s), mare = Mare(l.Lungo(s, 30f));
                bool trovata = false;
                Spiagge.Punto q = default;
                Vector2 p = c;
                float erbaPrima = 0f;
                for (float d = 6f; d > -38f && !trovata; d -= 2f)
                {
                    p = c + mare * d;
                    trovata = Spiagge.Leggi(p.x, p.y, out q) && q.acqua > 7f && q.erba > 0.16f;
                    if (!trovata) { erbaPrima = q.erba; continue; }
                    // il punto giusto fra questo passo e quello prima: la staccionata viene dritta, non a zig-zag
                    if (q.erba > erbaPrima && erbaPrima < 0.16f) p += mare * (2f * Mathf.InverseLerp(0.16f, 0.16f + (q.erba - erbaPrima), q.erba));
                    trovata = Spiagge.Leggi(p.x, p.y, out q);
                }
                if (!trovata || s_occupato(p) || s_paese(p) != null) { attaccata = false; continue; }

                for (int k = 0; k < 2; k++)
                {
                    Vector2 e = p - mare * R(0.5f, 9f) + new Vector2(R(-1f, 1f), R(-1f, 1f));
                    if (!Spiagge.Leggi(e.x, e.y, out var qe) || qe.erba < 0.25f || !Caso(qe.erba * 0.45f)) continue;
                    Porti.SuAcqua(s_lib, P + "erba_" + (1 + s_rng.Next(2)), Matrix4x4.TRS(new Vector3(e.x, qe.y - 0.04f, e.y), Quaternion.Euler(0f, R(-40f, 40f), 0f), Vector3.one * R(0.7f, 1.25f)), 130f, false);
                    s_cose++;
                }

                // la staccionata va avanti a passi di due metri, a tratti
                bool qui = Mathf.PerlinNoise(c.x / 55f + 3f, c.y / 55f + 71f) > 0.52f;
                if (qui && attaccata)
                {
                    float m = (p - prima).magnitude;
                    if (m < 1.9f) continue;
                    if (m < 3.4f)
                    {
                        Vector2 fine = prima + (p - prima) * (2f / m);
                        if (Spiagge.Leggi(fine.x, fine.y, out var qf))
                        {
                            var d = new Vector3(fine.x - prima.x, qf.y - quota, fine.y - prima.y);
                            Porti.SuAcqua(s_lib, P + "staccionata_" + (1 + s_rng.Next(2)), Matrix4x4.TRS(new Vector3((fine.x + prima.x) * 0.5f, (qf.y + quota) * 0.5f, (fine.y + prima.y) * 0.5f),
                                Quaternion.LookRotation(d) * Quaternion.Euler(0f, -90f, 0f), Vector3.one), DistLettini);
                            s_cose++;
                            prima = fine; quota = qf.y;
                            continue;
                        }
                    }
                }
                attaccata = qui;
                prima = p; quota = q.y;
            }
        }
    }
}
