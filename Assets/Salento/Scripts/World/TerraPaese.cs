using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// La terra di un paese di mare, stesa dalla sua maschera: quadretti da 4 m, tagliati lungo la costa vera e lungo il
    /// confine fra i suoli (terra, cemento dei moli, sabbia). I tratti di riga tutti uguali diventano un quadrato solo.
    /// </summary>
    public static class TerraPaese
    {
        struct V { public Vector3 p; public float terra, cemento, sabbia; }

        static readonly Vector3 s_su = Vector3.up * 0.004f;

        /// <param name="entro">la cella va stesa? (dentro il cerchio del paese)</param>
        /// <param name="suoli">terra, cemento, sabbia</param>
        public static void Stendi(TownLandMask mask, Func<int, int, bool> entro, MeshBuilder[] suoli)
        {
            int n = mask.Size;
            var terra = new float[n, n];
            for (int r = 0; r < n; r++)
                for (int c = 0; c < n; c++)
                {
                    if (!entro(r, c)) continue;
                    if (mask.ConCosta) { terra[r, c] = mask.Terra(r, c); continue; }
                    // senza la linea vera: la maschera ammorbidita (metà cella, metà media delle 9 attorno)
                    terra[r, c] = (mask.IsLandCell(r, c) ? 0.5f : 0f) + Media(n, r, c, (a, b) => entro(a, b) && mask.IsLandCell(a, b)) * 0.5f;
                }
            var cem = new float[n, n];
            var sab = new float[n, n];
            for (int r = 0; r < n; r++)
                for (int c = 0; c < n; c++)
                {
                    cem[r, c] = (mask.SuoloCella(r, c) == 1 ? 0.5f : 0f) + Media(n, r, c, (a, b) => mask.SuoloCella(a, b) == 1) * 0.5f;
                    sab[r, c] = (mask.SuoloCella(r, c) == 2 ? 0.5f : 0f) + Media(n, r, c, (a, b) => mask.SuoloCella(a, b) == 2) * 0.5f;
                }

            int Tipo(int r, int c) => cem[r, c] >= 0.5f ? 1 : sab[r, c] >= 0.5f ? 2 : 0;
            // -1 = da tagliare, altrimenti il suolo di tutto il quadretto
            int Pieno(int r, int c)
            {
                if (terra[r, c] < 0.5f || terra[r + 1, c] < 0.5f || terra[r, c + 1] < 0.5f || terra[r + 1, c + 1] < 0.5f) return -1;
                int t = Tipo(r, c);
                return Tipo(r + 1, c) == t && Tipo(r, c + 1) == t && Tipo(r + 1, c + 1) == t ? t : -1;
            }
            V Nodo(int r, int c) => new V { p = mask.CellCenter(r, c) + s_su, terra = terra[r, c], cemento = cem[r, c], sabbia = sab[r, c] };

            List<V> giro = new List<V>(8), dentro = new List<V>(8), a1 = new List<V>(8), a2 = new List<V>(8), a3 = new List<V>(8), a4 = new List<V>(8);
            for (int r = 0; r < n - 1; r++)
            {
                int c = 0;
                while (c < n - 1)
                {
                    if (terra[r, c] < 0.5f && terra[r + 1, c] < 0.5f && terra[r, c + 1] < 0.5f && terra[r + 1, c + 1] < 0.5f) { c++; continue; }
                    int t = Pieno(r, c);
                    if (t >= 0)
                    {
                        int start = c;
                        while (c < n - 1 && Pieno(r, c) == t) c++;
                        suoli[t].AddQuad(mask.CellCenter(r, start) + s_su, mask.CellCenter(r + 1, start) + s_su, mask.CellCenter(r + 1, c) + s_su, mask.CellCenter(r, c) + s_su, 0.05f);
                        continue;
                    }
                    giro.Clear();
                    giro.Add(Nodo(r, c)); giro.Add(Nodo(r + 1, c)); giro.Add(Nodo(r + 1, c + 1)); giro.Add(Nodo(r, c + 1));
                    Taglia(giro, v => v.terra, dentro, null);
                    Taglia(dentro, v => v.cemento, a1, a2);
                    Taglia(a2, v => v.sabbia, a3, a4);
                    Ventaglio(suoli[1], a1); Ventaglio(suoli[2], a3); Ventaglio(suoli[0], a4);
                    c++;
                }
            }
        }

        static float Media(int n, int r, int c, Func<int, int, bool> si)
        {
            int k = 0;
            for (int dr = -1; dr <= 1; dr++)
                for (int dc = -1; dc <= 1; dc++)
                    if (r + dr >= 0 && c + dc >= 0 && r + dr < n && c + dc < n && si(r + dr, c + dc)) k++;
            return k / 9f;
        }

        /// <summary>Divide un poligono dove il valore passa per 0,5: la parte sopra e (se serve) quella sotto.</summary>
        static void Taglia(List<V> giro, Func<V, float> val, List<V> sopra, List<V> sotto)
        {
            sopra.Clear(); sotto?.Clear();
            for (int k = 0; k < giro.Count; k++)
            {
                V a = giro[k], b = giro[(k + 1) % giro.Count];
                float x = val(a), y = val(b);
                if (x >= 0.5f) sopra.Add(a); else sotto?.Add(a);
                if ((x >= 0.5f) == (y >= 0.5f)) continue;
                float t = (0.5f - x) / (y - x);
                var m = new V { p = Vector3.Lerp(a.p, b.p, t), terra = Mathf.Lerp(a.terra, b.terra, t), cemento = Mathf.Lerp(a.cemento, b.cemento, t), sabbia = Mathf.Lerp(a.sabbia, b.sabbia, t) };
                sopra.Add(m); sotto?.Add(m);
            }
        }

        static void Ventaglio(MeshBuilder mb, List<V> g)
        {
            for (int k = 1; k + 1 < g.Count; k++) mb.AddTriangle(g[0].p, g[k].p, g[k + 1].p);
        }
    }
}
