using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Materiali creati a runtime (niente asset binari nel repo): palette del Salento.
    /// NB: per le build aggiungere "Standard" in Project Settings > Graphics > Always Included Shaders.
    /// </summary>
    public class SalentoMaterials
    {
        readonly Dictionary<string, Material> m_cache = new Dictionary<string, Material>();

        static Shader FindShader()
        {
            foreach (var n in new[] { "Standard", "Legacy Shaders/Diffuse", "Diffuse", "Unlit/Color" })
            {
                var s = Shader.Find(n);
                if (s != null) return s;
            }
            return null;
        }

        static Shader s_shader, s_mondo;
        static Shader Shader_ => s_shader != null ? s_shader : (s_shader = FindShader());
        /// <summary>Shader leggero per le superfici opache (stile PS2, luce dei lampioni dalla mappa vista dall'alto).</summary>
        static Shader Mondo => s_mondo != null ? s_mondo : (s_mondo = Resources.Load<Shader>("Salento/Mondo") ?? Shader_);

        static Shader s_insegna;
        /// <summary>Shader per le immagini con parti trasparenti (insegne, stemmi delle auto). Sta in Resources, così c'è anche nell'eseguibile.</summary>
        internal static Shader Insegna => s_insegna != null ? s_insegna : (s_insegna = Resources.Load<Shader>("Salento/Insegna"));

        public Material Get(string name, Color color, float smoothness = 0.1f, Texture2D tex = null, float alpha = 1f, bool cutout = false)
        {
            if (m_cache.TryGetValue(name, out var m) && m != null) return m;
            m = new Material(cutout || alpha < 1f ? Shader_ : Mondo) { name = name };
            color.a = alpha;
            m.color = color;
            if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", smoothness);
            if (tex != null) m.mainTexture = tex;
            if (tex != null && m.HasProperty("_BumpMap"))
            {
                // rilievo: <texture>_n (Tools/normal_map.py) e, sulle facciate, la grana dell'intonaco (ambientCG)
                var n = LoadTex(tex.name + "_n");
                if (n != null) { m.SetTexture("_BumpMap", n); m.SetFloat("_BumpScale", 1f); m.EnableKeyword("_NORMALMAP"); }
                bool facciata = tex.name.StartsWith("facciata");
                var d = facciata || tex.name.StartsWith("intonaco") ? LoadTex("dettaglio_intonaco_n") : null;
                if (d != null && m.HasProperty("_DetailAlbedoMap"))   // lo shader Mondo non ha la grana di dettaglio
                {
                    m.SetTexture("_DetailNormalMap", d);
                    m.SetFloat("_DetailNormalMapScale", 0.7f);
                    m.SetTextureScale("_DetailAlbedoMap", facciata ? new Vector2(4f, 2f) : new Vector2(2f, 2f));
                    m.EnableKeyword("_DETAIL_MULX2");
                }
            }
            if (cutout && m.HasProperty("_Mode"))
            {
                // Standard in modalità "Cutout": foglie ritagliate dalla texture (alberi a carte), con le ombre ritagliate
                m.SetFloat("_Mode", 1);
                m.SetFloat("_Cutoff", 0.5f);
                m.SetOverrideTag("RenderType", "TransparentCutout");
                m.EnableKeyword("_ALPHATEST_ON");
                m.renderQueue = (int)UnityEngine.Rendering.RenderQueue.AlphaTest;
            }
            if (alpha < 1f && m.HasProperty("_Mode"))
            {
                // Standard shader in modalità "Transparent"
                m.SetFloat("_Mode", 3);
                m.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
                m.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
                m.SetInt("_ZWrite", 0);
                m.DisableKeyword("_ALPHATEST_ON");
                m.EnableKeyword("_ALPHABLEND_ON");
                m.renderQueue = 3000;
            }
            m_cache[name] = m;
            return m;
        }

        static Color C(int r, int g, int b) => new Color(r / 255f, g / 255f, b / 255f);

        Texture2D LoadTex(string resName)
        {
            if (m_textures.TryGetValue("res_" + resName, out var cached)) return cached;
            var t = Resources.Load<Texture2D>("Salento/Textures/" + resName);
            if (t != null) t.wrapMode = TextureWrapMode.Repeat;
            m_textures["res_" + resName] = t;
            return t;
        }

        Material Textured(string name, string resName, Color fallback, float smoothness = 0.08f)
        {
            var t = LoadTex(resName);
            return t != null ? Get(name, Color.white, smoothness, t) : Get(name, fallback, smoothness);
        }

        // ---- palette ----
        public Material TerraRossa => Terreno() ?? TerraRossaSemplice;
        Material TerraRossaSemplice => LoadTex("terra_rossa") != null
            ? Get("terra_rossa", Color.white, 0.05f, LoadTex("terra_rossa"))
            : Get("terra_rossa", Color.white, 0.05f, NoiseTexture("terra", C(150, 78, 48), C(118, 60, 38), 6f));
        Material m_terreno;
        /// <summary>Terreno con tutti i suoli veri mescolati dallo shader Salento/Terreno (mappa di Suolo.cs); senza
        /// lo shader, la terra rossa semplice.</summary>
        Material Terreno()
        {
            if (m_terreno != null) return m_terreno;
            var sh = Resources.Load<Shader>("Salento/Terreno");
            if (sh == null) return null;
            m_terreno = new Material(sh) { name = "terra_rossa" };
            m_terreno.mainTexture = LoadTex("terra_rossa") ?? NoiseTexture("terra", C(150, 78, 48), C(118, 60, 38), 6f);
            foreach (var (prop, tex) in new[] { ("_Campo", "suolo_campo"), ("_Incolto", "suolo_incolto"), ("_Bosco", "suolo_bosco"), ("_Sabbia", "suolo_sabbia"), ("_Roccia", "suolo_roccia"), ("_Falesia", "suolo_falesia") })
                m_terreno.SetTexture(prop, (Texture)LoadTex(tex) ?? m_terreno.mainTexture);
            // rumore a tre canali indipendenti, ripetuto: macchie di tono e bordi irregolari fra i suoli
            var r = new Texture2D(128, 128, TextureFormat.RGBA32, true) { name = "rumore_terreno", wrapMode = TextureWrapMode.Repeat };
            var px = new Color32[128 * 128];
            var rng = new System.Random(7);
            for (int i = 0; i < px.Length; i++) px[i] = new Color32((byte)rng.Next(256), (byte)rng.Next(256), (byte)rng.Next(256), 255);
            r.SetPixels32(px); r.Apply(true);
            m_terreno.SetTexture("_Rumore", r);
            Shader.SetGlobalTexture("_SalentoCampi", Texture2D.blackTexture);   // la mette CountrysideGenerator (Campi.cs)
            Shader.SetGlobalVector("_SalentoCampiRect", new Vector4(0, 0, Campi.Lato, 0));
            Suolo.ImpostaMappa();
            Shader.SetGlobalTexture("_SalentoNatura", Texture2D.blackTexture);   // la mette Natura.cs, quando si costruisce un paese che ce l'ha
            Shader.SetGlobalVector("_SalentoNaturaRect", Vector4.zero);
            return m_terreno;
        }

        public Material Asfalto => ConDifetti(AsfaltoLiscio, 0.3f);
        Material AsfaltoLiscio => LoadTex("asfalto") != null
            ? Get("asfalto", Color.white, 0.18f, LoadTex("asfalto"))
            : Get("asfalto", Color.white, 0.2f, NoiseTexture("asfalto", C(58, 58, 60), C(44, 44, 46), 30f));
        // ---- varietà (Tools/genera_texture_suoli.py): se una versione manca si usa quella di base ----
        Material Versione(string resName, Material diBase, float smoothness)
            => LoadTex(resName) != null ? Textured(resName, resName, Color.white, smoothness) : diBase;

        public Material AsfaltoNuovo => ConDifetti(Versione("asfalto_nuovo", AsfaltoLiscio, 0.18f), 0.07f);
        public Material AsfaltoRattoppato => ConDifetti(Versione("asfalto_rattoppato", AsfaltoLiscio, 0.18f), 0.9f);

        static Shader s_asfalto;
        static bool s_asfaltoCercato;

        /// <summary>Buche, toppe, scavi e crepe sparsi a caso dallo shader Salento/Asfalto ('quanti' da 0 a 1), sempre
        /// uguali nello stesso punto. Senza lo shader o il foglio dei difetti resta l'asfalto liscio.</summary>
        Material ConDifetti(Material m, float quanti)
        {
            if (!s_asfaltoCercato) { s_asfaltoCercato = true; s_asfalto = Resources.Load<Shader>("Salento/Asfalto"); }
            if (s_asfalto == null || !s_asfalto.isSupported || m.shader == s_asfalto) return m;
            var foglio = LoadTex("asfalto_difetti");
            if (foglio == null) return m;
            m.shader = s_asfalto;
            m.SetTexture("_Difetti", foglio);
            m.SetFloat("_Quanti", quanti);
            return m;
        }

        /// <summary>Asfalto di una via: nuovo su superstrade e vie principali, consumato o rattoppato sulle altre (sempre lo
        /// stesso per lo stesso nome). 'sotto' = metri (pochi millimetri) di cui abbassarla: agli incroci due asfalti diversi alla
        /// stessa quota sfarfallano.</summary>
        public Material AsfaltoDi(string tipo, string nome, out float sotto)
        {
            switch (tipo)
            {
                case "superstrada": case "rampa": case "statale": case "primary": case "primary_link": case "secondary": case "secondary_link":
                    sotto = 0f;
                    return AsfaltoNuovo;
            }
            bool rotto = !string.IsNullOrEmpty(nome) && SalentoWorld.Hash(nome) % 3 == 0;
            sotto = rotto ? 0.004f : 0.002f;
            return rotto ? AsfaltoRattoppato : Asfalto;
        }

        /// <summary>Pietra a secco della zona (macchie di qualche centinaio di metri): calcare chiaro, dorato o vecchio con i licheni.</summary>
        public Material PietraSeccaDi(Vector3 p)
        {
            float n = Mathf.PerlinNoise(p.x * 0.0031f + 211.3f, p.z * 0.0031f + 97.7f);
            return n < 0.4f ? Versione("muretto_dorato", PietraSecca, 0.05f) : n > 0.6f ? Versione("muretto_vecchio", PietraSecca, 0.05f) : PietraSecca;
        }

        /// <summary>La pietra leccese più chiara: scalinate e opere pubbliche.</summary>
        public Material PietraChiara => Versione("pietra_chiara", PietraLeccese, 0.08f);

        /// <summary>Pietra leccese di una chiesa: dorata, chiara o vecchia e annerita, sempre la stessa per lo stesso posto.</summary>
        public Material PietraDi(Vector3 p)
        {
            int k = Posto(p);
            return k == 0 ? PietraChiara : k == 1 ? Versione("pietra_vecchia", PietraLeccese, 0.05f) : PietraLeccese;
        }

        /// <summary>Coppi di un tetto: misti, nuovi o vecchi, sempre gli stessi per lo stesso posto.</summary>
        public Material CoppiDi(Vector3 p)
        {
            int k = Posto(p);
            return k == 0 ? Versione("coppi_nuovi", Coppi, 0.05f) : k == 1 ? Versione("coppi_vecchi", Coppi, 0.05f) : Coppi;
        }

        /// <summary>Prato di un parco: misto, verde o secco, sempre lo stesso per lo stesso posto.</summary>
        public Material PratoDi(Vector3 p)
        {
            int k = Posto(p);
            return k == 0 ? Versione("prato_verde", Prato, 0.05f) : k == 1 ? Versione("prato_secco", Prato, 0.05f) : Prato;
        }

        // ---- siepi e fioriere: specie nell'ordine di SPECIE in Tools/genera_texture_suoli.py (e delle righe di siepe_orlo) ----
        public static readonly string[] Specie = { "siepe", "siepe_alloro", "siepe_lentisco", "siepe_rosmarino", "siepe_oleandro", "siepe_bouganvillea", "siepe_gerani", "siepe_rada" };
        static readonly int[] s_siepi = { 0, 1, 2, 4, 5, 7 }, s_fioriere = { 0, 2, 3, 5, 6, 6, 7 };

        /// <summary>Pianta di una siepe o di una fioriera, sempre la stessa per lo stesso posto.</summary>
        public static int SpecieDi(Vector3 p, bool fioriera)
        {
            var quali = fioriera ? s_fioriere : s_siepi;
            return quali[SiepiTende.Seme(p) % quali.Length];
        }
        public Material Siepe(int specie) => LoadTex(Specie[specie]) != null ? Textured(Specie[specie], Specie[specie], Color.white, 0.05f) : Pino;
        /// <summary>Ciuffi ritagliati sul bordo delle siepi; null se manca la texture.</summary>
        public Material SiepeOrlo => LoadTex("siepe_orlo") != null ? Get("siepe_orlo", Color.white, 0.05f, LoadTex("siepe_orlo"), 1f, true) : null;

        /// <summary>Tela di una tenda di negozio: pieghe, cuciture e sporco dalla texture "tenda", il colore da qui.</summary>
        public Material Tela(string nome, Color colore) => Get("tela_" + nome, colore, 0.05f, LoadTex("tenda"));
        /// <summary>Il secondo colore delle tende a righe.</summary>
        public Material TelaChiara => Tela("chiara", C(240, 232, 212));

        static int Posto(Vector3 p) => SalentoWorld.Hash(Mathf.RoundToInt(p.x) + "," + Mathf.RoundToInt(p.z)) % 3;

        public Material Sterrato => Ripetuta(Textured("sterrato", "sterrato", C(176, 140, 100), 0.05f), 2f);
        public Material Basolato => LoadTex("basolato") != null
            ? Get("basolato", Color.white, 0.12f, LoadTex("basolato"))
            : Get("basolato", Color.white, 0.12f, NoiseTexture("basolato", C(190, 174, 146), C(166, 150, 122), 18f));
        public Material Prato => LoadTex("prato") != null
            ? Get("prato", Color.white, 0.05f, LoadTex("prato"))
            : Get("prato", Color.white, 0.05f, NoiseTexture("prato", C(112, 128, 70), C(90, 105, 55), 20f));
        // la ferrovia: disegni di Tools/modelli/binario.py
        public Material Binario => Textured("binario", "binario", C(130, 122, 112), 0.05f);
        public Material Rotaia => Textured("rotaia", "rotaia", C(110, 96, 88), 0.05f);
        public Material BinarioBordo => Get("binario_bordo", Color.white, 0.05f, LoadTex("binario_bordo"), 1f, LoadTex("binario_bordo") != null);
        // i ponti: disegni di Tools/modelli/ponti.py
        public Material Cemento => Textured("cemento", "cemento", C(176, 170, 158), 0.05f);
        public Material PonteFerro => Textured("ponte_ferro", "ponte_ferro", C(88, 104, 92), 0.1f);
        public Material Rete => Get("rete", Color.white, 0.1f, LoadTex("rete"), LoadTex("rete") != null ? 0.99f : 0.25f);
        /// <summary>Sbarre delle recinzioni di ferro (Tools/modelli/ponti.py), ritagliate dalla texture.</summary>
        public Material Cancellata => Get("cancellata", Color.white, 0.3f, LoadTex("cancellata"), 1f, LoadTex("cancellata") != null);
        public Material Zinco => Get("guardrail", C(168, 174, 178), 0.35f);
        Material m_scarpata;
        /// <summary>Scarpate dei terrapieni: lo stesso terreno di sotto, che salendo si copre d'erba (Terreno.shader, _Scarpata).</summary>
        public Material Scarpata
        {
            get
            {
                if (m_scarpata != null) return m_scarpata;
                var t = Terreno();
                if (t == null) return Prato;
                m_scarpata = new Material(t) { name = "scarpata" };
                m_scarpata.SetFloat("_Scarpata", 1f);
                return m_scarpata;
            }
        }
        Material m_scogliera;
        /// <summary>Roccia della costa: lo stesso terreno di sopra (così l'orlo non si stacca), con il calcare a strati al posto della
        /// roccia di campagna e la fascia scura bagnata dal mare (Terreno.shader, SCOGLIERA).</summary>
        public Material Scogliera
        {
            get
            {
                if (m_scogliera != null) return m_scogliera;
                var t = Terreno();
                if (t == null) return Textured("scoglio", "scoglio", C(170, 156, 132), 0.08f);
                m_scogliera = new Material(t) { name = "scogliera" };
                m_scogliera.EnableKeyword("SCOGLIERA");
                return m_scogliera;
            }
        }
        Material m_spiaggia;
        /// <summary>Sabbia delle spiagge, all'asciutto e sul fondale (Spiagge.cs): lo stesso terreno di sopra, così verso la campagna
        /// sfuma, con la sabbia chiara, la battigia scura e la posidonia (Terreno.shader, SPIAGGIA).</summary>
        public Material Spiaggia
        {
            get
            {
                if (m_spiaggia != null) return m_spiaggia;
                var t = Terreno();
                if (t == null || LoadTex("arenile") == null) return Textured("sabbia", "sabbia", C(198, 178, 140), 0.05f);
                m_spiaggia = new Material(t) { name = "spiaggia" };
                m_spiaggia.EnableKeyword("SPIAGGIA");
                m_spiaggia.SetTexture("_Arenile", LoadTex("arenile"));
                return m_spiaggia;
            }
        }
        public Material Pietrisco => Ripetuta(Textured("pietrisco", "pietrisco", C(130, 122, 112), 0.05f), 3f);
        /// <summary>Guaina dei tetti piani e dei capannoni: teli da un metro scarso.</summary>
        /// <summary>Lamiera ondulata di capanni e garage, quattro tinte: zinco, verde, marrone, eternit.</summary>
        public Material Lamiera(int tinta) => Get("lamiera_" + (tinta & 3), (tinta & 3) switch { 0 => C(206, 210, 208), 1 => C(120, 146, 122), 2 => C(152, 112, 88), _ => C(176, 170, 158) },
            0.15f, LoadTex("props/aer_lamiera"));
        public Material Guaina => Textured("guaina", "guaina", C(120, 117, 112), 0.05f);

        /// <summary>Texture fitta: si ripete 'volte' volte dove le strade ne metterebbero una (10 m).</summary>
        static Material Ripetuta(Material m, float volte)
        {
            m.mainTextureScale = new Vector2(volte, volte);
            return m;
        }
        /// <summary>Copia di un materiale per la geometria che nasce già alla quota vera (i viadotti): MeshBuilder.posata vale per tutto il
        /// materiale, e l'originale lo usa anche chi costruisce in piano.</summary>
        public Material Posato(Material m)
        {
            string nome = m.name + "_posato";
            if (m_cache.TryGetValue(nome, out var p) && p != null) return p;
            return m_cache[nome] = new Material(m) { name = nome };
        }
        public Material Cordolo => Textured("cordolo", "cordolo", C(196, 192, 182), 0.06f);     // cordoli dei marciapiedi in pietra chiara
        /// <summary>Mare e fontane: shader Salento/Mare con le onde che scorrono (se manca, il vecchio piano trasparente).</summary>
        public Material Mare
        {
            get
            {
                if (m_cache.TryGetValue("mare", out var m) && m != null) return m;
                var sh = Resources.Load<Shader>("Salento/Mare");
                if (sh == null) return Get("mare", C(18, 120, 150), 0.9f, null, 0.85f);
                m = new Material(sh) { name = "mare" };
                m.SetTexture("_Onde", Onde());
                m_cache["mare"] = m;
                return m;
            }
        }

        /// <summary>Acqua bassa e chiara di una vasca: la stessa del mare, con le onde piccole e fitte.</summary>
        public Material AcquaVasca
        {
            get
            {
                if (m_cache.TryGetValue("acqua_vasca", out var m) && m != null) return m;
                m = new Material(Mare) { name = "acqua_vasca" };
                m.color = new Color(0.36f, 0.62f, 0.60f, 0.40f);
                m.SetColor("_Fondo", new Color(0.24f, 0.46f, 0.47f, 1f));
                m.SetFloat("_Forza", 0.6f);
                m.SetVector("_Passo", new Vector4(6f, 3f, 0f, 0f));
                m_cache["acqua_vasca"] = m;
                return m;
            }
        }

        /// <summary>Texture delle onde, che si ripete senza giunte: R e G sono la pendenza dell'acqua nei due versi
        /// (somma di onde sinusoidali con un numero intero di cicli per lato).</summary>
        static Texture2D Onde()
        {
            const int N = 128;
            var rng = new System.Random(7);
            var onde = new (int kx, int ky, float fase, float peso)[14];
            for (int i = 0; i < onde.Length; i++)
                onde[i] = (rng.Next(-6, 7), rng.Next(1, 7), (float)rng.NextDouble() * 6.2832f, 0.5f + (float)rng.NextDouble());
            var px = new Color32[N * N];
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float gx = 0, gy = 0, tot = 0;
                    foreach (var o in onde)
                    {
                        float c = Mathf.Cos((o.kx * x + o.ky * y) * 6.2832f / N + o.fase) * o.peso;
                        float k = Mathf.Sqrt(o.kx * o.kx + o.ky * o.ky);
                        gx += c * o.kx / k; gy += c * o.ky / k; tot += o.peso;
                    }
                    px[y * N + x] = new Color32((byte)Mathf.Clamp(128 + gx / tot * 380f, 0, 255), (byte)Mathf.Clamp(128 + gy / tot * 380f, 0, 255), 128, 255);
                }
            var tex = new Texture2D(N, N, TextureFormat.RGBA32, true, true) { name = "onde", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear };
            tex.SetPixels32(px);
            tex.Apply(true, true);
            return tex;
        }
        public Material Fondale => Get("fondale", C(200, 190, 150));
        // la riva e i porti: disegni di Tools/modelli/barche.py
        /// <summary>Il fianco della terra verso il mare: muro di banchina, sabbia che scende (Spiagge.cs), scogli (Riva.cs).</summary>
        public Material RivaDi(string tipo) => tipo == Riva.Banchina ? Textured("banchina", "banchina", C(186, 176, 158), 0.06f)
            : tipo == Riva.Spiaggia ? Spiaggia
            : Scogliera;
        /// <summary>Moli e piazzali del porto: cemento vecchio chiaro.</summary>
        public Material Piazzale => Textured("piazzale", "piazzale", C(184, 174, 154), 0.05f);
        /// <summary>Mura di città in carparo consumato (World/Mura.cs), il loro cordone e il piano delle rampe: materiali solo loro,
        /// perché la geometria nasce già alla quota giusta.</summary>
        public Material Mura => Textured("mura", "mura", C(186, 164, 122), 0.05f);
        /// <summary>Il basamento del castello di Otranto: la stessa pietra della scarpa del modello.</summary>
        public Material MuraCastello => Textured("mura_castello", "otr_scarpa", C(128, 122, 100), 0.05f);
        /// <summary>Parete di una cava di pietra leccese, coi segni orizzontali della sega (Tools/modelli/cava.py).</summary>
        public Material PareteCava => Textured("parete_cava", "cava", C(226, 210, 172), 0.05f);
        /// <summary>Blocchi di cava lasciati all'aperto da anni: la stessa pietra, ingrigita.</summary>
        public Material BlocchiVecchi => Get("blocchi_vecchi", C(172, 168, 156), 0.05f, LoadTex("cava"));
        public Material MuraCordone => LoadTex("pietra_leccese") != null ? Get("mura_cordone", C(224, 214, 200), 0.06f, LoadTex("pietra_leccese")) : Get("mura_cordone", C(196, 176, 138), 0.06f);
        public Material MuraPonte => Textured("mura_ponte", "ponte_pietra", C(196, 166, 108), 0.05f);     // ponte del Seicento a Gallipoli
        public Material MuraPilastrini => Get("mura_pilastrini", C(244, 240, 230), 0.06f, LoadTex("intonaco_calce"));
        public Material MuraCimasa => Get("mura_cimasa", C(222, 206, 172), 0.05f, LoadTex("intonaco_calce"));
        public Material MuraRinghiera => Get("mura_ringhiera", C(50, 52, 56), 0.35f);
        public Material MuraBuio => Get("mura_buio", C(17, 16, 14), 0f);          // in fondo alle arcate
        public Material MuraPiano => Textured("mura_piano", "basolato", C(190, 174, 146), 0.08f);
        public Material Pontile => Textured("pontile", "pontile", C(150, 124, 94), 0.06f);
        public Material Galleggiante => Get("galleggiante", C(92, 96, 98), 0.05f);
        /// <summary>Schiuma a pelo d'acqua lungo la riva (shader Salento/Schiuma); null se lo shader manca.</summary>
        public Material Schiuma
        {
            get
            {
                if (m_cache.TryGetValue("schiuma", out var m) && m != null) return m;
                var sh = Resources.Load<Shader>("Salento/Schiuma");
                if (sh == null) return null;
                m = new Material(sh) { name = "schiuma" };
                m.SetTexture("_Grana", LoadTex("schiuma"));
                m_cache["schiuma"] = m;
                return m;
            }
        }
        public Material Calce => Textured("calce", "intonaco_calce", C(240, 236, 226), 0.06f);
        public Material Panna => Textured("panna", "intonaco_panna", C(232, 220, 196), 0.06f);
        public Material Ocra => Textured("ocra", "intonaco_ocra", C(222, 196, 150), 0.06f);
        public Material PietraLeccese => Textured("pietra_leccese", "pietra_leccese", C(226, 190, 128), 0.08f);
        public Material Tufo => Textured("tufo", "tufo", C(205, 175, 125), 0.06f);
        public Material Coppi => Textured("coppi_tetto", "coppi_tetto", C(176, 98, 66), 0.05f);
        /// <summary>Muretti a secco e pajare: texture di pietre (Tools/genera_texture.py) se c'è, altrimenti colore pieno.</summary>
        public Material PietraSecca => PietraSeccaTinta("pietra_secca", Color.white);

        /// <summary>Pietra dei muretti a moduli (Muretto.cs), con la tinta di quel muretto.</summary>
        public Material MurettoSecco(string name, string tex, Color tinta) => Get(name, tinta, 0.05f, LoadTex(tex));

        public Material PietraSeccaTinta(string name, Color tint)
        {
            var tex = LoadTex("muretto");
            if (tex == null) return Get(name, tint == Color.white ? C(170, 160, 140) : tint);
            // la texture ha già i suoi colori: il colore dell'oggetto la schiarisce/scurisce appena
            float l = tint == Color.white ? 1f : Mathf.Clamp(tint.grayscale / 0.62f, 0.8f, 1.15f);
            return Get(name + "_tex", new Color(l, l, l), 0.05f, tex);
        }
        public Material Lastrico => LoadTex("lastrico") != null
            ? Get("lastrico", Color.white, 0.06f, LoadTex("lastrico"))
            : Get("lastrico", C(168, 164, 156), 0.06f);
        public Material Infisso => Get("infisso", C(60, 100, 90));       // porte e persiane verdi
        public Material RigaGialla => Get("riga_gialla", C(219, 178, 36));    // banchine delle stazioni
        public Material Tenda => Get("tenda", C(168, 48, 42));           // rosso bordeaux liscio (gerani, segnali)
        /// <summary>Tende di bottega: bordeaux, verde, blu mare, ocra, gialla, celeste, marrone, ruggine.</summary>
        public Material[] Tende => new[] { Tela("rossa", C(176, 52, 46)), Tela("verde", C(48, 116, 78)), Tela("blu", C(50, 92, 142)), Tela("ocra", C(204, 154, 72)),
            Tela("gialla", C(222, 186, 84)), Tela("celeste", C(112, 158, 184)), Tela("marrone", C(112, 76, 54)), Tela("ruggine", C(186, 96, 54)) };
        public Material Terracotta => Get("terracotta", C(168, 86, 54), 0.12f); // vasi e fioriere
        public Material Lanterna => Get("lanterna", C(252, 232, 168), 0.3f);    // vetro caldo lampioni
        public Material Tronco => Get("tronco", C(95, 80, 62));
        public Material Ulivo => Get("ulivo", C(110, 125, 80));           // chioma argentata
        public Material UlivoSecco => Get("ulivo_secco", C(150, 140, 120)); // ulivi colpiti dalla Xylella
        public Material Pino => Get("pino", C(55, 90, 50));
        public Material Ferro => Get("ferro", C(70, 70, 75), 0.5f);
        public Material Zincato => Get("zincato", C(150, 154, 156), 0.3f);   // pali e retro dei cartelli stradali
        public Material Segnali => Get("segnali", Color.white, 0.1f, LoadTex("segnali"));
        public Material SegnaliTerra => Get("segnali_terra", Color.white, 0.1f, LoadTex("segnali_terra"), 1f, true);
        /// <summary>Alfabeto delle targhe: nomi delle vie, direzioni, chilometri, orari (Segnaletica.Scritta).</summary>
        public Material Scritte => Get("segnali_scritte", Color.white, 0.1f, LoadTex("segnali_scritte"));
        public Material VerniceBlu => Get("vernice_blu", C(34, 92, 180), 0.2f);      // posti a pagamento
        public Material VerniceNera => Get("vernice_nera", C(26, 26, 28), 0.2f);     // delineatori, cordoli a strisce
        public Material Arancione => Get("arancione", C(232, 92, 28), 0.2f);         // coni dei cantieri
        public Material Legno => Get("legno", C(130, 95, 60));
        public Material Faro => Get("faro_bianco", C(245, 245, 245), 0.4f);
        public Material Vetro => Get("vetro", C(200, 230, 255), 0.95f, null, 0.6f);
        public Material Marker => Get("marker", new Color(1f, 0.85f, 0.1f), 0.5f, null, 0.45f);

        // ---- facciate degli edifici secondari (Tools/genera_texture_citta.py -- --varianti) ----
        public struct BuildingStyle
        {
            public Material Ground;
            public Material GroundVecchio;   // piano terra con più umidità e intonaco sbriciolato (o null)
            public Material Upper;           // 4 fasce: piano nobile, due piani normali, ultimo piano
            public Elemento[] Pt, PtVecchio;  // pezzi 3D del kit sopra il disegno del piano terra
            public Elemento[][] Su;          // ... e di ogni fascia dei piani superiori
            public Material Plain;
            public bool Storico;
            public string Zona;              // "" ovunque, "lecce", "costa" (vedi OsmTownBuilder.ZonaDi)
            public bool ACalce;              // muri quasi bianchi: si possono ridipingere (Verniciato)
        }

        static Shader s_facciata;
        static bool s_facciataCercato;

        /// <summary>Crepe, intonaco caduto, vernice sfogliata e macchie sparsi a caso dallo shader Salento/Facciata, diversi
        /// da casa a casa (vedi OsmTownBuilder.Casa). Quanti, lo dice "rovina" dello stile in facciate.json, da 0 a 1; 'piu'
        /// ne aggiunge. campate x piani = celle in una texture. Senza lo shader o il foglio il muro resta pulito.</summary>
        Material Rovinata(Material m, StileJson j, float campate, float piani, float piu, float seme, bool liscio = false)
        {
            if (!s_facciataCercato) { s_facciataCercato = true; s_facciata = Resources.Load<Shader>("Salento/Facciata"); }
            var foglio = LoadTex("muro_difetti");
            if (s_facciata == null || !s_facciata.isSupported || foglio == null || m.mainTexture == null || m.shader == s_facciata) return m;
            m.shader = s_facciata;
            m.SetTexture("_Difetti", foglio);
            var sotto = LoadTex("intonaco_muratura");
            if (sotto != null) m.SetTexture("_Sotto", sotto);
            m.SetVector("_Celle", new Vector4(campate, piani, 0f, 0f));
            m.SetFloat("_Seme", seme);
            float q = Mathf.Clamp01(j.rovina + piu);
            bool sfoglia = j.vecchie != null && j.vecchie.Count == 6 && j.muro != null && j.muro.Count == 3;
            m.SetVector("_Quanti", j.sasso
                ? new Vector4(0f, 0f, 0.05f + 0.25f * q, 0.25f + 0.45f * q)
                : new Vector4(0.02f + 0.60f * q, sfoglia ? 0.65f : 0f, 0.08f + 0.50f * q, 0.20f + 0.45f * q));
            if (sfoglia)
            {
                // sul muro liscio il colore di prima della tinta: lo shader la mette dopo
                var t = liscio && j.tinta != null && j.tinta.Count == 3 ? j.tinta : null;
                m.SetColor("_Muro", t == null ? new Color(j.muro[0], j.muro[1], j.muro[2])
                    : new Color(j.muro[0] / t[0], j.muro[1] / t[1], j.muro[2] / t[2]));
                m.SetColor("_Vecchia1", new Color(j.vecchie[0], j.vecchie[1], j.vecchie[2]));
                m.SetColor("_Vecchia2", new Color(j.vecchie[3], j.vecchie[4], j.vecchie[5]));
            }
            return m;
        }

        [System.Serializable] class StileJson { public string id; public string zona; public bool storico; public string intonaco; public bool vecchio; public List<Elemento> pt, pt_v; public List<FasciaJson> su; public List<float> tinta, muro, vecchie; public float rovina; public bool sasso; }
        [System.Serializable] class FasciaJson { public List<Elemento> e; }
        /// <summary>Finestra/porta/balcone disegnati: pezzo del kit (Props/kit_*.json) e posizione nella texture (u, v del fondo del vano).</summary>
        [System.Serializable] public class Elemento { public string k; public float u, v; }
        [System.Serializable] class StiliJson { public List<StileJson> stili = new List<StileJson>(); }
        BuildingStyle[] m_stili;

        /// <summary>Stili da Resources/Salento/facciate.json: facciata_pt_<id> (piano terra), facciata_<id> (piani sopra).</summary>
        public BuildingStyle[] CaseStili
        {
            get
            {
                if (m_stili != null) return m_stili;
                var ta = Resources.Load<TextAsset>("Salento/facciate");
                var lista = new List<BuildingStyle>();
                if (ta != null)
                    foreach (var j in JsonUtility.FromJson<StiliJson>(ta.text).stili)
                        lista.Add(new BuildingStyle
                        {
                            Ground = Rovinata(Textured("facciata_pt_" + j.id, "facciata_pt_" + j.id, C(232, 220, 196), 0.10f), j, 2f, 1f, 0f, 0.5f),
                            GroundVecchio = j.vecchio ? Rovinata(Textured("facciata_pt_" + j.id + "_v", "facciata_pt_" + j.id + "_v", C(232, 220, 196), 0.10f), j, 2f, 1f, 0.3f, 0.5f) : null,
                            Upper = Rovinata(Textured("facciata_" + j.id, "facciata_" + j.id, C(232, 220, 196), 0.10f), j, 2f, 4f, 0f, 0f),
                            // intonaco liscio (lati corti, sopra il piano terra, parapetto) tinto come il muro della facciata
                            // (la pietra ha un materiale a parte: i difetti non devono finire su chiese e monumenti)
                            Plain = Rovinata(j.intonaco == "pietra" ? Get("pietra_leccese_case", Color.white, 0.08f, LoadTex("pietra_leccese"))
                                : j.tinta != null && j.tinta.Count == 3 && LoadTex(j.intonaco) != null
                                    ? Get(j.intonaco + "_" + j.id, new Color(j.tinta[0], j.tinta[1], j.tinta[2]), 0.06f, LoadTex(j.intonaco))
                                    : Textured(j.intonaco, j.intonaco, C(232, 220, 196), 0.06f), j, 1f, 1f, 0f, 0.25f, true),
                            Storico = j.storico,
                            Zona = j.zona ?? "",
                            ACalce = j.intonaco == "intonaco_calce",
                            Pt = j.pt != null ? j.pt.ToArray() : new Elemento[0],
                            PtVecchio = j.pt_v != null ? j.pt_v.ToArray() : null,
                            Su = j.su != null ? j.su.ConvertAll(f => f.e.ToArray()).ToArray() : new Elemento[0][],
                        });
                if (lista.Count == 0) lista.Add(new BuildingStyle { Ground = Calce, Upper = Calce, Plain = Calce, Storico = true });
                return m_stili = lista.ToArray();
            }
        }

        readonly Dictionary<string, BuildingStyle?> m_verniciati = new Dictionary<string, BuildingStyle?>();

        /// <summary>Uno stile a calce ridipinto, per le case che dal vero hanno un colore preciso (OsmBuilding.vernice, "#rrggbb").
        /// Le texture sono le stesse: cambia solo la vernice sull'intonaco, non pietra, porte e finestre.</summary>
        public BuildingStyle? Verniciato(string colore, bool storico)
        {
            string chiave = colore + storico;
            if (m_verniciati.TryGetValue(chiave, out var v)) return v;
            var base_ = System.Array.FindAll(CaseStili, s => s.ACalce && s.Storico == storico && s.Zona == "");
            if (base_.Length == 0 || !ColorUtility.TryParseHtmlString(colore, out var c)) return null;
            Material Dipinto(Material m)
            {
                if (m == null) return null;
                var d = new Material(m) { name = m.name + colore };
                if (d.HasProperty("_Vernice")) d.SetColor("_Vernice", c); else d.color = m.color * c;
                return d;
            }
            var b = base_[m_verniciati.Count % base_.Length];
            v = new BuildingStyle
            {
                Ground = Dipinto(b.Ground), GroundVecchio = Dipinto(b.GroundVecchio), Upper = Dipinto(b.Upper), Plain = Dipinto(b.Plain),
                Storico = b.Storico, Zona = b.Zona, Pt = b.Pt, PtVecchio = b.PtVecchio, Su = b.Su,
            };
            return m_verniciati[chiave] = v;
        }

        static Shader s_palazzo;
        static bool s_palazzoCercato;
        /// <summary>Facciata di condominio (palazzo_&lt;tipo&gt;.png, sedici riquadri): di notte lo shader Salento/Palazzo accende
        /// una parte delle finestre. Senza lo shader resta una facciata normale, buia.</summary>
        public Material Palazzo(string tipo, Color tinta, float accese)
        {
            string nome = "palazzo_" + tipo + "_" + ColorUtility.ToHtmlStringRGB(tinta);
            if (m_cache.TryGetValue(nome, out var m) && m != null) return m;
            m = Get(nome, tinta, 0.1f, LoadTex("palazzo_" + tipo));
            ConFinestre(m, tipo == "terra" ? "palazzo_terra_luci" : "palazzo_luci", 4, 4, accese);
            return m;
        }

        /// <summary>Dà a un materiale le finestre che si accendono di notte: 'dove' = disegno in bianco dei vetri, celle = riquadri
        /// (stanze) in una texture, accese = quante, da 0 a 1.</summary>
        public void ConFinestre(Material m, string dove, float celleU, float celleV, float accese)
        {
            if (!s_palazzoCercato) { s_palazzoCercato = true; s_palazzo = Resources.Load<Shader>("Salento/Palazzo"); }
            var luci = LoadTex(dove);
            if (s_palazzo == null || !s_palazzo.isSupported || luci == null || m.mainTexture == null || m.shader == s_palazzo) return;
            m.shader = s_palazzo;
            m.SetTexture("_Luci", luci);
            m.SetVector("_Celle", new Vector4(celleU, celleV, 0f, 0f));
            m.SetFloat("_Accese", accese);
        }

        /// <summary>Le insegne delle botteghe sotto i condomini.</summary>
        public Material InsegnePalazzi => Textured("palazzo_insegne", "palazzo_insegne", C(90, 88, 84), 0.1f);

        public Material[] CaseColori => new[] { Calce, Calce, Calce, Panna, Ocra, Lastrico };

        readonly Dictionary<string, Texture2D> m_textures = new Dictionary<string, Texture2D>();

        Texture2D NoiseTexture(string key, Color a, Color b, float freq)
        {
            if (m_textures.TryGetValue(key, out var t)) return t;
            const int size = 128;
            t = new Texture2D(size, size, TextureFormat.RGB24, true) { name = key, wrapMode = TextureWrapMode.Repeat };
            var px = new Color[size * size];
            for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                // rumore periodico (seamless) sommando due ottave
                float u = (float)x / size, v = (float)y / size;
                float n = 0.65f * Mathf.PerlinNoise(Mathf.Sin(u * Mathf.PI * 2) * freq * 0.15f + 10, Mathf.Sin(v * Mathf.PI * 2) * freq * 0.15f + 10)
                        + 0.35f * Mathf.PerlinNoise(u * freq, v * freq);
                n += (Random.value - 0.5f) * 0.12f;
                px[y * size + x] = Color.Lerp(a, b, Mathf.Clamp01(n));
            }
            t.SetPixels(px);
            t.Apply(true);
            m_textures[key] = t;
            return t;
        }
    }
}
