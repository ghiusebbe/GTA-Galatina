using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Quello che si vede delle slot: il mobile e la leva (Tools/modelli/slot_taranta.py), i tre rulli che girano davvero, le cifre dei
    /// display, le lampadine che si rincorrono, e la mano che tira. Misure in metri dal filo del ripiano, a terra; chi gioca sta dalla
    /// parte delle z negative. Le figure sono tutte in Textures/props/slot_taranta.png (Tools/genera_slot.py).
    /// </summary>
    public partial class SlotTaranta
    {
        const int Celle = SlotRulli.Celle, Foglio = 2048;
        const float Raggio = 0.165f, LargoRullo = 0.132f, PassoRulli = 0.1413f, Inclina = 7.45f;       // come in slot_taranta.py
        static readonly Vector3 s_asse = new Vector3(0f, 1.1552f, 0.371f), s_finestra = new Vector3(0f, 1.1828f, 0.1981f);
        static readonly Vector3 s_perno = new Vector3(0.352f, 1.02f, 0.20f), s_pomo = new Vector3(0f, 0.235f, -0.15f);
        const float LevaGiu = 50f;
        static readonly Vector3 s_occhi = new Vector3(0f, 1.40f, -0.43f);

        /// <summary>Una macchina della sala.</summary>
        class Macchina
        {
            public Transform radice, leva;
            public readonly Transform[] rulli = new Transform[3];
            public SlotRulli gira;
            public readonly int[] uscita = new int[3];
            public Mesh cifre;
            public readonly List<MeshRenderer> luciA = new List<MeshRenderer>(), luciB = new List<MeshRenderer>();
            public AudioSource voce;
            public float festaFino;
            public int vinto;
            // il cliente che ci gioca
            public PosaCarte chi;
            public Ped ped;
            public Coroutine corso;
            public float vita, prossima;
            public int soldi, punta;

            public Vector3 Mondo(Vector3 p) => radice.TransformPoint(p);
            public Vector3 Pomo => leva.TransformPoint(s_pomo);

            public void Mostra()
            {
                for (int r = 0; r < 3; r++)
                    rulli[r].localRotation = Quaternion.Euler(Inclina, 0f, 0f) * Quaternion.AngleAxis(gira.giro[r] * 360f / Celle, Vector3.right);
            }

            public void Leva(float giu) => leva.localRotation = Quaternion.AngleAxis(-LevaGiu * giu, Vector3.right);

            /// <summary>Tutto fermo: i rulli sulla riga giusta, la leva su.</summary>
            public void Ferma()
            {
                gira.Ferma();
                Mostra();
                Leva(0f);
                festaFino = 0f;
                if (voce != null) voce.Stop();
            }

            static readonly Vector2[] s_uv = new Vector2[18 * 4];

            public void Scrivi(int soldi, int punta, int vince)
            {
                vinto = vince;
                for (int d = 0; d < 3; d++)
                {
                    int n = d == 0 ? soldi : d == 1 ? punta : vince;
                    n = Mathf.Clamp(n, 0, 999999);
                    for (int k = 0; k < 6; k++)
                    {
                        // da destra: le caselle oltre il numero restano spente
                        Cifra(d * 6 + k, k == 0 || n > 0 ? n % 10 : 10);
                        n /= 10;
                    }
                }
                cifre.uv = s_uv;
            }

            static void Cifra(int posto, int n)
            {
                const float x = 1810f, y = 1082f, w = 119f, h = 126f;
                float x0 = (x + n % 2 * w + 1f) / Foglio, x1 = (x + (n % 2 + 1) * w - 1f) / Foglio, y1 = 1f - (y + n / 2 * h + 1f) / Foglio, y0 = 1f - (y + (n / 2 + 1) * h - 1f) / Foglio;
                s_uv[posto * 4] = new Vector2(x0, y0); s_uv[posto * 4 + 1] = new Vector2(x1, y0); s_uv[posto * 4 + 2] = new Vector2(x1, y1); s_uv[posto * 4 + 3] = new Vector2(x0, y1);
            }
        }

        readonly List<Macchina> m_macchine = new List<Macchina>();
        static Mesh[] s_rulli;
        static Mesh s_ombra;
        static Material s_matFoglio, s_matOmbra, s_accesaA, s_spentaA, s_accesaB, s_spentaB;

        /// <summary>Mette le macchine nella stanza, una per ogni posto. Falso se manca il modello.</summary>
        public bool Costruisci(PropLibrary lib, Transform stanza, Vector3[] posti, Quaternion giro)
        {
            m_regole = SlotRegole.Leggi();
            if (!lib.Has("slot_taranta") || m_regole.rulli.Count < 3) return false;
            var tex = Resources.Load<Texture2D>("Salento/Textures/props/slot_taranta");
            if (s_rulli == null)
            {
                s_rulli = new[] { Rullo(0), Rullo(1), Rullo(2) };
                s_ombra = Ombra();
                // rulli e cifre sono illuminati da dentro: si vedono uguali con qualunque luce; il tondo lo fa l'ombra davanti
                s_matFoglio = new Material(Shader.Find("Unlit/Texture")) { mainTexture = tex, name = "slot_foglio" };
                s_matOmbra = new Material(Shader.Find("Sprites/Default")) { name = "slot_ombra" };
                Material Luce(string nome, Color c) => new Material(Shader.Find("Unlit/Color")) { color = c, name = nome };
                s_accesaA = Luce("slot_luce_a", new Color32(255, 236, 170, 255)); s_spentaA = Luce("slot_luce_a_spenta", new Color32(120, 84, 40, 255));
                s_accesaB = Luce("slot_luce_b", new Color32(255, 150, 60, 255)); s_spentaB = Luce("slot_luce_b_spenta", new Color32(110, 42, 16, 255));
            }
            var tutte = new GameObject("Slot").transform;
            tutte.SetParent(stanza, false);
            foreach (var p in posti)
            {
                var m = new Macchina { radice = new GameObject("Slot").transform, gira = new SlotRulli(m_regole) };
                m.radice.SetParent(tutte, false);
                m.radice.localPosition = p;
                m.radice.localRotation = giro;
                var mobile = lib.CreaOggetto("slot_taranta", m.radice).Value.oggetto;
                foreach (var r in mobile.GetComponentsInChildren<MeshRenderer>())
                    if (r.name.EndsWith("neon_slot_a")) m.luciA.Add(r); else if (r.name.EndsWith("neon_slot_b")) m.luciB.Add(r);
                m.leva = lib.CreaOggetto("slot_taranta_leva", m.radice).Value.oggetto;
                m.leva.localPosition = s_perno;
                for (int r = 0; r < 3; r++)
                {
                    m.rulli[r] = Pezzo(m.radice, "rullo", s_rulli[r], s_matFoglio);
                    m.rulli[r].localPosition = s_asse + Vector3.right * ((r - 1) * PassoRulli);
                }
                m.Mostra();
                Pezzo(m.radice, "ombra", s_ombra, s_matOmbra);
                m.cifre = Display();
                Pezzo(m.radice, "display", m.cifre, s_matFoglio);
                m.Scrivi(0, 0, 0);
                m.voce = m.radice.gameObject.AddComponent<AudioSource>();
                m.voce.playOnAwake = false;
                m.voce.spatialBlend = 1f;
                m.voce.minDistance = 1f;
                m.voce.maxDistance = 9f;
                m.voce.rolloffMode = AudioRolloffMode.Linear;
                m_macchine.Add(m);
            }
            SalaSlotInterno.Accendi(tutte);      // vetri e neon del modello; una volta sola, così le macchine hanno gli stessi materiali
            return true;
        }

        static Transform Pezzo(Transform padre, string nome, Mesh mesh, Material mat)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(padre, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return go.transform;
        }

        /// <summary>Un rullo: la striscia numero r avvolta su un cilindro, col punto 0 davanti (z negativa) e il resto che scende.</summary>
        static Mesh Rullo(int r)
        {
            const int Fette = Celle * 4;
            var v = new Vector3[(Fette + 1) * 2]; var n = new Vector3[v.Length]; var uv = new Vector2[v.Length];
            var t = new int[Fette * 6];
            for (int i = 0; i <= Fette; i++)
            {
                float a = -2f * Mathf.PI * i / Fette;
                var d = new Vector3(0f, Mathf.Sin(a), -Mathf.Cos(a));
                for (int k = 0; k < 2; k++)
                {
                    v[i * 2 + k] = d * Raggio + Vector3.right * ((k - 0.5f) * LargoRullo);
                    n[i * 2 + k] = d;
                    uv[i * 2 + k] = new Vector2((r * 256f + (k == 0 ? 1f : 255f)) / Foglio, 1f - i / (float)Fette);
                }
                if (i == Fette) continue;
                int b = i * 2;
                t[i * 6] = b; t[i * 6 + 1] = b + 1; t[i * 6 + 2] = b + 3;
                t[i * 6 + 3] = b; t[i * 6 + 4] = b + 3; t[i * 6 + 5] = b + 2;
            }
            var m = new Mesh { name = "rullo_" + r };
            m.vertices = v; m.normals = n; m.uv = uv; m.triangles = t;
            m.RecalculateBounds();
            return m;
        }

        /// <summary>Il buio sopra e sotto dei rulli, che li fa sembrare tondi: un velo un millimetro davanti, più scuro verso i bordi.</summary>
        static Mesh Ombra()
        {
            const int Fette = 20;
            const float Mezzo = 64f, Largo = PassoRulli * 1.5f;
            var v = new Vector3[(Fette + 1) * 2]; var colori = new Color[v.Length]; var t = new int[Fette * 6];
            Quaternion q = Quaternion.Euler(Inclina, 0f, 0f);
            for (int i = 0; i <= Fette; i++)
            {
                float k = i / (float)Fette * 2f - 1f, a = k * Mezzo * Mathf.Deg2Rad;
                var d = q * new Vector3(0f, -Mathf.Sin(a), -Mathf.Cos(a)) * (Raggio + 0.0012f);
                for (int j = 0; j < 2; j++)
                {
                    v[i * 2 + j] = s_asse + d + Vector3.right * ((j * 2 - 1) * Largo);
                    colori[i * 2 + j] = new Color(0.05f, 0.02f, 0f, Mathf.Min(0.92f, 1.15f * k * k));
                }
                if (i == Fette) continue;
                int b = i * 2;
                t[i * 6] = b; t[i * 6 + 1] = b + 1; t[i * 6 + 2] = b + 3;
                t[i * 6 + 3] = b; t[i * 6 + 4] = b + 3; t[i * 6 + 5] = b + 2;
            }
            var m = new Mesh { name = "ombra_rulli" };
            m.vertices = v; m.colors = colori; m.uv = new Vector2[v.Length]; m.triangles = t;
            m.RecalculateBounds();
            return m;
        }

        /// <summary>Le caselle dei tre display (soldi, puntata, vincita), sei cifre ciascuno, contate da destra.</summary>
        static Mesh Display()
        {
            const float Largo = 0.0236f, Alta = 0.041f;
            var v = new Vector3[18 * 4]; var n = new Vector3[v.Length]; var t = new int[18 * 6];
            Quaternion q = Quaternion.Euler(Inclina, 0f, 0f);
            Vector3 su = q * Vector3.up, fuori = q * Vector3.back, basso = new Vector3(0f, 0.93f, 0.165f);
            for (int d = 0; d < 3; d++)
                for (int k = 0; k < 6; k++)
                {
                    int i = (d * 6 + k) * 4;
                    Vector3 c = basso + su * 0.0428f + fuori * 0.0046f + Vector3.right * ((d - 1) * 0.1733f + (2.5f - k) * Largo);
                    v[i] = c - Vector3.right * Largo * 0.5f - su * Alta * 0.5f;
                    v[i + 1] = c + Vector3.right * Largo * 0.5f - su * Alta * 0.5f;
                    v[i + 2] = c + Vector3.right * Largo * 0.5f + su * Alta * 0.5f;
                    v[i + 3] = c - Vector3.right * Largo * 0.5f + su * Alta * 0.5f;
                    for (int j = 0; j < 4; j++) n[i + j] = fuori;
                    int b = (d * 6 + k) * 6;
                    t[b] = i; t[b + 1] = i + 3; t[b + 2] = i + 2; t[b + 3] = i; t[b + 4] = i + 2; t[b + 5] = i + 1;
                }
            var m = new Mesh { name = "display_slot" };
            m.vertices = v; m.normals = n; m.uv = new Vector2[v.Length]; m.triangles = t;
            m.RecalculateBounds();
            return m;
        }

        // ------------------------------------------------------------------ luci

        float m_luciProssime;
        int m_battito;

        /// <summary>Le lampadine dell'arco: metà accese e metà spente, che si scambiano; veloci sulla macchina che ha vinto.</summary>
        void Luci()
        {
            if (Time.time < m_luciProssime) return;
            m_luciProssime = Time.time + 0.12f;
            m_battito++;
            foreach (var m in m_macchine)
            {
                bool prima = Time.time < m.festaFino ? m_battito % 2 == 0 : m_battito / 5 % 2 == 0;
                foreach (var r in m.luciA) r.sharedMaterial = prima ? s_accesaA : s_spentaA;
                foreach (var r in m.luciB) r.sharedMaterial = prima ? s_spentaB : s_accesaB;
            }
        }

        // ------------------------------------------------------------------ la leva e i rulli

        static float Dolce(float t) => t * t * (3f - 2f * t);

        void Suona(Macchina m, string id, float forte)
        {
            var clip = SalentoAudio.GetClip(id);
            if (clip != null) m.voce.PlayOneShot(clip, forte * Opzioni.Effetti);
        }

        /// <summary>La mano prende il pomo, tira giù, e i rulli partono; si fermano da sinistra, l'ultimo si fa aspettare se i primi due sono uguali.</summary>
        IEnumerator Tira(Macchina m, PosaCarte mano, bool io)
        {
            if (mano != null)
            {
                mano.DalVentaglio = 0f;
                for (float t = 0f; t < 1f && mano != null; t += Time.deltaTime / 0.38f) { mano.Destra = Presa(m); mano.Tende = t; yield return null; }
            }
            Suona(m, "leva", io ? 0.9f : 0.5f);
            for (float t = 0f; t < 1f; t += Time.deltaTime / 0.26f)
            {
                m.Leva(Dolce(t));
                if (mano != null) { mano.Tende = 1f; mano.Destra = Presa(m); }
                yield return null;
            }
            m.Leva(1f);

            float forte = io ? 0.75f : 0.35f, tic = 0f;
            int fermi = 0;
            m.gira.Parte(m.uscita);
            while (m.gira.Avanza(Time.deltaTime))
            {
                m.Mostra();
                float ora = m.gira.Ora;
                // la leva torna su da sola quando la mano la lascia
                m.Leva(1f - Dolce(Mathf.Clamp01((ora - 0.12f) / 0.4f)));
                if (mano != null)
                {
                    if (ora < 0.12f) mano.Destra = Presa(m);
                    mano.Tende = Mathf.Clamp01(1f - (ora - 0.12f) / 0.45f);
                }
                if (m.gira.Fermi > fermi) { fermi = m.gira.Fermi; Suona(m, "rullo", forte); }
                else if (fermi < 3 && ora > tic) { tic = ora + 0.07f; Suona(m, "sfiora", forte * 0.7f); }
                yield return null;
            }
            m.Mostra();
            m.Leva(0f);
            if (mano != null) mano.Tende = 0f;
        }

        static Vector3 Presa(Macchina m) => m.Pomo + m.radice.up * 0.006f;

        /// <summary>Si vince: luci veloci, e i soldi che salgono sui display.</summary>
        IEnumerator Festa(Macchina m, int soldi, bool io)
        {
            int vince = io ? m_ultima : m.vinto;
            if (vince <= 0) { m.Scrivi(soldi, io ? Punta : m.punta, 0); yield break; }
            bool tre = m.uscita[0] == m.uscita[1] && m.uscita[1] == m.uscita[2];
            float dura = tre ? Mathf.Clamp(1.2f + vince / 400f, 1.4f, 3.2f) : 0.7f;
            m.festaFino = Time.time + dura + 0.8f;
            Suona(m, tre && m_regole.simboli[m.uscita[0]].paga >= 10 ? "jackpot" : "monete", io ? 0.9f : 0.35f);
            if (io && tre)
                MissionManager.Instance.ShowSubtitle(new DialogueLine { speaker = m_regole.nome, text = $"{m_regole.Esito(m.uscita)}! Hai vinto {vince} euro." });
            int prima = soldi - vince, punta = io ? Punta : m.punta;
            for (float t = 0f; t < 1f; t += Time.deltaTime / dura)
            {
                int ora = Mathf.RoundToInt(vince * t);
                m.Scrivi(prima + ora, punta, ora);
                yield return null;
            }
            m.Scrivi(soldi, punta, vince);
        }

        int m_ultima;                // quanto ha pagato l'ultima giocata del giocatore

        // ------------------------------------------------------------------ la visuale

        Vector3 m_occhiFermi;

        void ScegliCamera(Macchina m)
        {
            m_occhiFermi = m_io.Occhi;
            m_cam.fieldOfView = 50f;
            MuoviCamera(0f);
        }

        /// <summary>Gli occhi di chi gioca: fissi sui rulli, si spostano poco quando il corpo si allunga verso la leva.</summary>
        void MuoviCamera(float dt)
        {
            if (m_mia == null) return;
            Vector3 dove = m_mia.Mondo(s_occhi) + (m_io.Occhi - m_occhiFermi) * 0.4f;
            float leva = Dolce(Mathf.Clamp01(m_io.Tende));           // mentre tira, un'occhiata verso la leva
            m_cam.transform.SetPositionAndRotation(dove, Quaternion.LookRotation(m_mia.Mondo(new Vector3(0.09f * leva, 1.165f - 0.02f * leva, 0.2f)) - dove, m_mia.radice.up));
        }
    }
}
