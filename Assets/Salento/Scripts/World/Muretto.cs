using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Muretto a secco a moduli da 2 m circa: un nucleo a trapezio (nella mesh unita, con la collisione, e da lontano
    /// basta lui) e da vicino le pietre vere di Tools/modelli/muretto_secco.py, disegnate in instancing.
    /// Il disegno non si ripete: 16 moduli diversi, scelti a caso fra quelli che combaciano e girati a caso, e ogni
    /// muretto ha la sua altezza, la sua tinta e il suo stato (tenuto bene o mezzo crollato).
    /// </summary>
    public static class Muretto
    {
        public const float Vista = 80f;
        const float Modulo = 2f;   // lunghezza di un modulo; oltre questa distanza le pietre non si disegnano
        // nucleo: sta qualche centimetro dentro le pietre
        const float Base = 0.72f, Cima = 0.45f, Alto = 0.82f, AltoRotto = 0.42f;

        /// <summary>I pezzi, nell'ordine di MODULI in muretto_secco.py (è anche l'ordine delle caselle nella texture del
        /// nucleo). Le due lettere sono i giunti ai capi: si accostano solo capi uguali. "r" = mezzo crollato.</summary>
        static readonly string[] Pezzi = { "aa1", "ab1", "ac1", "bb1", "bc1", "cc1", "aa2", "ab2", "ac2", "bb2", "bc2", "cc2", "abr", "bcr", "acr", "bbr" };
        static readonly Color32[] Tinte = { new Color32(255, 255, 255, 255), new Color32(226, 228, 222, 255), new Color32(242, 226, 202, 255) };

        /// <summary>Il carattere di un muretto: si tiene lo stesso per tutta la sua lunghezza.</summary>
        public class Stile
        {
            public readonly int tinta;
            public readonly float alto, crolli;
            internal char giunto;       // con che giunto comincia il prossimo modulo
            internal int ultimo = -1;   // il pezzo appena messo: mai due volte di fila

            /// <param name="tinta">se non c'è, una a caso</param>
            public Stile(System.Random rng, int tinta = -1)
            {
                this.tinta = tinta >= 0 ? tinta % Tinte.Length : rng.Next(Tinte.Length);
                alto = 0.85f + (float)rng.NextDouble() * 0.3f;
                double stato = rng.NextDouble();    // metà tenuti bene, qualcuno malandato
                crolli = stato < 0.5 ? 0.02f : stato < 0.85 ? 0.12f : 0.35f;
                giunto = "abc"[rng.Next(3)];
            }
        }

        /// <summary>Un pezzo dritto di muretto da a a b (in piano: la quota la mette il rilievo). Più pezzi dello stesso
        /// muretto si passano lo stesso stile e continuano uno nell'altro.</summary>
        public static void Tratto(MeshBatcher solid, PropLibrary lib, SalentoMaterials m, Vector3 a, Vector3 b, System.Random rng,
            Stile stile, bool testaA = true, bool testaB = true)
        {
            Material Pietra(Material _) => Materiale(m, stile.tinta);
            Tratto(solid, m, a, b, rng, stile, testaA, testaB, '\0', (pezzo, trs) => lib.AddInstanced(pezzo, trs, Vista, false, Pietra));
        }

        /// <summary>Il materiale delle pietre con quella tinta.</summary>
        public static Material Materiale(SalentoMaterials m, int tinta) => m.MurettoSecco("muretto_pietre_" + tinta, "props/muretto_pietre", Tinte[tinta]);

        /// <summary>Come sopra, ma le pietre (nome del pezzo e matrice, in piano) le riceve chi chiama.</summary>
        /// <param name="fine">con che giunto deve finire, se il muretto continua in un altro pezzo; altrimenti '\0'</param>
        public static void Tratto(MeshBatcher solid, SalentoMaterials m, Vector3 a, Vector3 b, System.Random rng, Stile stile,
            bool testaA, bool testaB, char fine, System.Action<string, Matrix4x4> pietra)
        {
            float len = Vector3.Distance(a, b);
            if (len < 0.8f) return;
            Vector3 dir = (b - a) / len;
            float yaw = Mathf.Atan2(dir.x, dir.z) * Mathf.Rad2Deg;
            var nucleo = solid.Get(m.MurettoSecco("muretto_secco_" + stile.tinta, "muretto_secco", Tinte[stile.tinta]));

            // moduli lunghi un po' diversi, che insieme fanno la lunghezza giusta
            var lunghi = new float[Mathf.Max(1, Mathf.RoundToInt(len / Modulo))];
            float somma = 0f;
            for (int i = 0; i < lunghi.Length; i++) somma += lunghi[i] = 0.86f + (float)rng.NextDouble() * 0.28f;

            if (testaA) pietra(Testa(rng), Matrice(a, yaw + 180f, new Vector3(1f, stile.alto, 1f)));
            float s = 0f;
            for (int i = 0; i < lunghi.Length; i++)
            {
                float l = lunghi[i] / somma * len;
                Vector3 c = a + dir * (s + l * 0.5f);
                s += l;
                char arrivo = i == lunghi.Length - 1 ? fine : '\0';
                bool capo = i == 0 && testaA || i == lunghi.Length - 1 && testaB || arrivo != '\0';
                bool rotto = !capo && rng.NextDouble() < stile.crolli;
                int k = Scegli(rng, stile, rotto, arrivo, out bool giro);
                float alto = stile.alto * (0.98f + (float)rng.NextDouble() * 0.04f), y = giro ? yaw + 180f : yaw;
                Nucleo(nucleo, c, l, y, (rotto ? AltoRotto : Alto) * alto, k);
                pietra("muretto_" + Pezzi[k], Matrice(c, y, new Vector3(1f, alto, l / Modulo)));
            }
            if (testaB) pietra(Testa(rng), Matrice(b, yaw, new Vector3(1f, stile.alto, 1f)));
        }

        static string Testa(System.Random rng) => rng.Next(2) == 0 ? "muretto_testa_1" : "muretto_testa_2";

        /// <summary>Un pezzo a caso fra quelli che combaciano con il giunto; 'giro' = va messo girato di mezzo giro.</summary>
        static int Scegli(System.Random rng, Stile stile, bool rotto, char arrivo, out bool giro)
        {
            int scelto = -1, quanti = 0;
            for (int k = 0; k < Pezzi.Length; k++)
            {
                string p = Pezzi[k];
                if (p[2] == 'r' != rotto || k == stile.ultimo || p[0] != stile.giunto && p[1] != stile.giunto) continue;
                if (arrivo != '\0' && (p[0] == stile.giunto ? p[1] : p[0]) != arrivo) continue;
                if (rng.Next(++quanti) == 0) scelto = k;    // uno a caso senza fare la lista
            }
            string s = Pezzi[scelto];
            giro = s[0] != stile.giunto || s[1] == stile.giunto && rng.Next(2) == 0;
            stile.giunto = giro ? s[0] : s[1];
            stile.ultimo = scelto;
            return scelto;
        }

        /// <summary>Posizione, giro e scala, con il pezzo inclinato lungo il muro come il terreno: in salita i moduli non
        /// fanno i gradini e le pietre restano dritte.</summary>
        static Matrix4x4 Matrice(Vector3 p, float yaw, Vector3 scala)
        {
            var t = Matrix4x4.TRS(p, Quaternion.Euler(0f, yaw, 0f), scala);
            Vector3 z = t.GetColumn(2);   // un metro del pezzo lungo il muro
            t.m12 += (Rilievo.Quota(p + z) - Rilievo.Quota(p - z)) * 0.5f;
            return t;
        }

        /// <summary>Il trapezio, vestito con la casella 'k' della texture (4 x 4): la faccia dello stesso modulo che lo copre.</summary>
        static void Nucleo(MeshBuilder mb, Vector3 c, float lungo, float yaw, float alto, int k)
        {
            Quaternion r = Quaternion.Euler(0f, yaw, 0f);
            float hl = lungo * 0.5f, b = Base * 0.5f, t = Cima * 0.5f;
            Vector3 P(float x, float y, float z) => c + r * new Vector3(x, y, z);
            Vector3 lb0 = P(-b, 0, -hl), lb1 = P(-b, 0, hl), lt0 = P(-t, alto, -hl), lt1 = P(-t, alto, hl);
            Vector3 rb0 = P(b, 0, -hl), rb1 = P(b, 0, hl), rt0 = P(t, alto, -hl), rt1 = P(t, alto, hl);
            const float M = 0.02f;      // margine: le caselle accanto non devono trasparire
            float U(float u) => (k % 4 + M + (1f - 2f * M) * u) * 0.25f;
            float V(float v) => 1f - (k / 4 + 1f - M - (1f - 2f * M) * Mathf.Min(1f, v)) * 0.25f;
            mb.QuadUV(lb1, lt1, lt0, lb0, U(1), U(0), V(0), V(alto));
            mb.QuadUV(rb0, rt0, rt1, rb1, U(0), U(1), V(0), V(alto));
            mb.QuadUV(rt0, lt0, lt1, rt1, U(0), U(1), V(0.2f), V(0.2f + Cima));   // cima: la stessa pietra vista di piatto
            mb.QuadUV(lb0, lt0, rt0, rb0, U(0), U(Base * 0.5f), V(0), V(alto));
            mb.QuadUV(rb1, rt1, lt1, lb1, U(0), U(Base * 0.5f), V(0), V(alto));
        }
    }
}
