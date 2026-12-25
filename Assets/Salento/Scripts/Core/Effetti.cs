using UnityEngine;
using UnityEngine.Rendering;

namespace Salento.Core
{
    /// <summary>
    /// Fumo, fuoco, esplosioni, scintille e lampi di sparo, alla GTA San Andreas: sbuffi disegnati (texture a 16 fotogrammi
    /// di Tools/genera_effetti.py) su pochi particellari condivisi in coordinate del mondo. Chi vuole un effetto chiama
    /// queste funzioni con una posizione: niente oggetti per auto o per colpo, e un disegno per tipo di effetto.
    /// I particellari si creano al primo uso (e di nuovo se la scena li ha distrutti).
    /// </summary>
    public static partial class Effetti
    {
        /// <summary>Oltre questa distanza dalla telecamera gli effetti continui (fumo del motore, incendi) non si emettono.</summary>
        public const float DistanzaMax = 180f;

        /// <summary>Vento leggero, uguale ovunque: il fumo piega un po' verso sud-est.</summary>
        static readonly Vector3 Vento = new Vector3(0.35f, 0f, -0.25f);

        static GameObject s_root;
        /// <summary>La colonna di fumo di un incendio grande si vede da lontano, finché la nebbia non la copre.</summary>
        public const float DistanzaColonna = 900f;

        static ParticleSystem s_fumo, s_colonna, s_fuoco, s_esplosione, s_scintille, s_lampo, s_gocce, s_cerchi, s_traccianti, s_gomme;
        static Transform s_cam;

        // ------------------------------------------------------------------ effetti continui (chiamati a ogni Update)

        /// <summary>
        /// Fumo del motore danneggiato. danno da 0 (appena rovinato: sbuffi radi, grigio chiaro) a 1 (sta per prendere fuoco:
        /// fumo fitto e scuro). acc è il contatore di chi emette: tienilo in un campo e passalo sempre lo stesso.
        /// </summary>
        public static void FumoMotore(Vector3 pos, Vector3 velocita, float danno, ref float acc)
        {
            danno = Mathf.Clamp01(danno);
            int n = Quanti(ref acc, Mathf.Lerp(4f, 14f, danno));
            if (n == 0 || !Vicino(pos)) return;
            Prepara();
            float g = Mathf.Lerp(0.62f, 0.22f, danno);
            for (int i = 0; i < n; i++)
                Fumo(pos + Random.insideUnitSphere * 0.08f, velocita * 0.4f + Vector3.up * Random.Range(0.9f, 1.4f),
                     Mathf.Lerp(1.3f, 2.0f, danno) * Random.Range(0.8f, 1.2f), Random.Range(2.0f, 2.8f),
                     new Color(g, g, g * 1.02f, Mathf.Lerp(0.55f, 0.85f, danno)));
        }

        /// <summary>Fiamme vive (auto che brucia, relitto). forza 0..1 cambia quante e quanto alte; raggio in metri.</summary>
        public static void Fiamme(Vector3 pos, Vector3 velocita, float forza, float raggio, ref float acc)
        {
            forza = Mathf.Clamp01(forza);
            int n = Quanti(ref acc, Mathf.Lerp(6f, 28f, forza));
            if (n == 0 || !Vicino(pos)) return;
            Prepara();
            for (int i = 0; i < n; i++)
            {
                var c = Random.insideUnitCircle * raggio;
                var p = new ParticleSystem.EmitParams
                {
                    position = pos + new Vector3(c.x, Random.Range(-0.05f, 0.15f), c.y),
                    velocity = velocita * 0.5f + Vector3.up * Random.Range(1.2f, 2.0f) * Mathf.Lerp(0.7f, 1.1f, forza),
                    startSize = Random.Range(0.8f, 1.3f) * Mathf.Lerp(0.7f, 1.2f, forza),
                    startLifetime = Random.Range(0.45f, 0.8f),
                    startColor = new Color(1f, Random.Range(0.85f, 1f), Random.Range(0.75f, 1f), 1f),
                    rotation = Random.Range(-12f, 12f),
                };
                s_fuoco.Emit(p, 1);
            }
            // qualche brace che sale
            if (Random.value < 0.25f * forza)
                Scintilla(pos + Vector3.up * 0.4f, velocita * 0.5f + new Vector3(Random.Range(-1f, 1f), Random.Range(2f, 4f), Random.Range(-1f, 1f)),
                          Random.Range(0.8f, 1.6f), 0.12f);
        }

        /// <summary>Colonna di fumo nero sopra un incendio. forza 0..1: da un filo che si spegne a una colonna piena.</summary>
        public static void FumoNero(Vector3 pos, Vector3 velocita, float forza, ref float acc)
        {
            forza = Mathf.Clamp01(forza);
            int n = Quanti(ref acc, Mathf.Lerp(2f, 9f, forza));
            if (n == 0 || !Vicino(pos)) return;
            Prepara();
            for (int i = 0; i < n; i++)
            {
                float g = Random.Range(0.08f, 0.16f);
                Fumo(pos + Random.insideUnitSphere * 0.3f, velocita * 0.3f + Vector3.up * Random.Range(1.4f, 2.1f),
                     Random.Range(3.0f, 4.5f) * Mathf.Lerp(0.6f, 1f, forza), Random.Range(3.5f, 4.8f),
                     new Color(g, g * 0.97f, g * 0.95f, Mathf.Lerp(0.5f, 0.9f, forza)));
            }
        }

        /// <summary>Fumo di un campo che brucia, da vedere arrivando: ogni focolaio manda sbuffi grandi che salendo si stringono
        /// verso "centro" e fanno una colonna sola, alta una cinquantina di metri. Un contatore per ogni focolaio.</summary>
        public static void Colonna(Vector3 pos, Vector3 centro, float forza, ref float acc)
        {
            forza = Mathf.Clamp01(forza);
            int n = Quanti(ref acc, 2.8f * forza);
            if (n == 0 || !Vicino(pos, DistanzaColonna)) return;
            Prepara();
            for (int i = 0; i < n; i++)
            {
                float g = Random.Range(0.2f, 0.28f), vita = Random.Range(9f, 13f);
                Vector3 v = (centro - pos) * (0.75f / vita);
                v.y = Random.Range(1.9f, 2.8f);
                s_colonna.Emit(new ParticleSystem.EmitParams
                {
                    position = pos + Random.insideUnitSphere * 1.1f,
                    velocity = v + new Vector3(Random.Range(-0.25f, 0.25f), 0f, Random.Range(-0.25f, 0.25f)),
                    startSize = Random.Range(15f, 23f) * Mathf.Lerp(0.5f, 1f, forza),
                    startLifetime = vita,
                    startColor = new Color(g, g * 0.96f, g * 0.9f, Mathf.Lerp(0.15f, 0.42f, forza)),
                    rotation = Random.Range(0f, 360f),
                    angularVelocity = Random.Range(-12f, 12f),
                }, 1);
            }
        }

        /// <summary>
        /// Le ruote di un'auto in corsa: fumo bianco delle gomme che strisciano sull'asfalto, oppure la polvere che si alza da terra e
        /// sabbia. a e b = dove toccano le due ruote; colore = quello del fondo, di giorno; forza da 0 a 1.
        /// </summary>
        public static void Ruote(Vector3 a, Vector3 b, Vector3 velocita, float forza, bool polvere, Color colore, ref float acc)
        {
            forza = Mathf.Clamp01(forza);
            int n = Quanti(ref acc, polvere ? Mathf.Lerp(12f, 60f, forza) : Mathf.Lerp(20f, 75f, forza));
            if (n == 0) return;
            Prepara();
            // il particellare non sente le luci della scena: di notte il fumo bianco brillerebbe
            float luce = Mathf.Lerp(1f, 0.30f, Mathf.Clamp01(Shader.GetGlobalFloat("_SalentoLampade")));
            for (int i = 0; i < n; i++)
            {
                float g = luce * Random.Range(0.92f, 1.05f);
                s_gomme.Emit(new ParticleSystem.EmitParams
                {
                    position = (Random.value < 0.5f ? a : b) + Vector3.up * 0.12f + Random.insideUnitSphere * 0.12f,
                    velocity = velocita * 0.12f + new Vector3(Random.Range(-0.6f, 0.6f), Random.Range(0.3f, 0.9f), Random.Range(-0.6f, 0.6f)),
                    startSize = Random.Range(0.8f, 1.2f) * (polvere ? Mathf.Lerp(1.8f, 3.8f, forza) : Mathf.Lerp(1.6f, 3f, forza)),
                    startLifetime = Random.Range(0.8f, 1.2f) * (polvere ? 1.9f : 1.4f),
                    startColor = new Color(colore.r * g, colore.g * g, colore.b * g, Mathf.Lerp(0.25f, 0.62f, forza)),
                    rotation = Random.Range(0f, 360f),
                    angularVelocity = Random.Range(-30f, 30f),
                }, 1);
            }
        }

        // ------------------------------------------------------------------ effetti istantanei

        /// <summary>Esplosione di un veicolo: palla di fuoco, scintille e una vampata di fumo nero.</summary>
        public static void Esplosione(Vector3 centro)
        {
            if (!Vicino(centro, DistanzaColonna)) return;   // dal jet si spara da lontano
            Prepara();
            for (int i = 0; i < 10; i++)
            {
                var d = Random.insideUnitSphere;
                d.y = Mathf.Abs(d.y) * 0.8f;
                var p = new ParticleSystem.EmitParams
                {
                    position = centro + d * 1.1f,
                    velocity = d * Random.Range(1.5f, 4f) + Vector3.up * Random.Range(0.5f, 2f),
                    startSize = Random.Range(3.2f, 5.2f),
                    startLifetime = Random.Range(1.1f, 1.7f),
                    startColor = Color.white,
                    rotation = Random.Range(0f, 360f),
                    angularVelocity = Random.Range(-40f, 40f),
                };
                s_esplosione.Emit(p, 1);
            }
            for (int i = 0; i < 6; i++)
            {
                float g = Random.Range(0.07f, 0.14f);
                Fumo(centro + Random.insideUnitSphere * 1.5f + Vector3.up * 0.8f,
                     Random.insideUnitSphere * 1.5f + Vector3.up * Random.Range(2f, 3.5f),
                     Random.Range(4f, 6f), Random.Range(3.5f, 5f), new Color(g, g, g, 0.9f));
            }
            for (int i = 0; i < 34; i++)
            {
                var d = Random.onUnitSphere;
                d.y = Mathf.Abs(d.y) * 0.9f + 0.1f;
                Scintilla(centro, d * Random.Range(5f, 13f), Random.Range(0.5f, 1.3f), Random.Range(0.14f, 0.24f));
            }
        }

        /// <summary>Lampo di bocca dell'arma: stella di fuoco di un istante e un filo di fumo. velocita = quella del mezzo che spara.</summary>
        public static void Lampo(Vector3 pos, Vector3 dir, float grandezza = 1f, Vector3 velocita = default)
        {
            if (!Vicino(pos, 120f)) return;
            Prepara();
            dir = dir.sqrMagnitude > 0.0001f ? dir.normalized : Vector3.forward;
            s_lampo.Emit(new ParticleSystem.EmitParams
            {
                position = pos + dir * 0.12f,
                velocity = velocita,
                startSize = Random.Range(0.32f, 0.45f) * grandezza,
                startLifetime = 0.05f,
                startColor = Color.white,
                rotation = Random.Range(0f, 360f),
            }, 1);
            Fumo(pos + dir * 0.2f, dir * 0.8f + Vector3.up * 0.3f + velocita * 0.6f, 0.35f * grandezza, 0.7f, new Color(0.8f, 0.8f, 0.78f, 0.35f));
        }

        /// <summary>Colpo di cannone in volo: una striscia di luce che va alla velocità del colpo e si spegne dopo "durata" secondi.</summary>
        public static void Tracciante(Vector3 pos, Vector3 velocita, float durata)
        {
            Prepara();
            s_traccianti.Emit(new ParticleSystem.EmitParams
            {
                position = pos,
                velocity = velocita,
                startSize = 0.3f,
                startLifetime = Mathf.Max(0.03f, durata),
                startColor = new Color(1f, 0.85f, 0.6f, 1f),
            }, 1);
        }

        /// <summary>Colpo di cannone che scoppia: una fiammata piccola e uno sbuffo di polvere, da vedere anche a mezzo chilometro.</summary>
        public static void Scoppietto(Vector3 punto, Vector3 normale)
        {
            if (!Vicino(punto, DistanzaColonna)) return;
            Prepara();
            s_esplosione.Emit(new ParticleSystem.EmitParams
            {
                position = punto + normale * 0.5f,
                velocity = normale * 2f,
                startSize = Random.Range(3.4f, 4.6f),
                startLifetime = Random.Range(0.35f, 0.5f),
                startColor = Color.white,
                rotation = Random.Range(0f, 360f),
            }, 1);
            float g = Random.Range(0.34f, 0.46f);
            Fumo(punto + normale * 0.6f, normale * Random.Range(3f, 5f) + Vector3.up, Random.Range(5f, 7f), Random.Range(1.6f, 2.4f), new Color(g, g * 0.93f, g * 0.84f, 0.8f));
            for (int i = 0; i < 4; i++)
                Scintilla(punto, (normale + Random.insideUnitSphere * 0.9f).normalized * Random.Range(6f, 14f), Random.Range(0.25f, 0.5f), 0.14f);
        }

        /// <summary>Colpo di cannone in acqua: una colonnina bianca e il cerchio che si allarga.</summary>
        public static void Spruzzo(Vector3 punto)
        {
            if (!Vicino(punto, DistanzaColonna)) return;
            for (int i = 0; i < 3; i++)
            {
                Prepara();
                Fumo(punto + Vector3.up * (0.4f + i), Vector3.up * (4f + 3f * i), 2.4f - 0.5f * i, 0.9f, new Color(0.92f, 0.96f, 1f, 0.75f));
            }
            CerchioAcqua(punto + Vector3.up * 0.05f, 6f, new Color(0.9f, 0.95f, 1f, 0.8f));
        }

        /// <summary>Colpo che finisce su qualcosa: scintille sul metallo, una sbuffata di polvere sul resto.</summary>
        public static void Impatto(Vector3 punto, Vector3 normale, bool metallo)
        {
            if (!Vicino(punto, 90f)) return;
            Prepara();
            if (normale.sqrMagnitude < 0.0001f) normale = Vector3.up;
            if (metallo)
            {
                for (int i = 0; i < 5; i++)
                    Scintilla(punto, (normale + Random.insideUnitSphere * 0.7f).normalized * Random.Range(2.5f, 6f),
                              Random.Range(0.15f, 0.35f), 0.08f);
            }
            else
            {
                Fumo(punto + normale * 0.05f, normale * 0.6f + Vector3.up * 0.15f, 0.45f, 0.9f, new Color(0.78f, 0.74f, 0.66f, 0.6f));
            }
        }

        /// <summary>
        /// Una goccia che si stacca da uno zampillo e il cerchio che fa cadendo, "sotto" metri più giù, sul pelo dell'acqua.
        /// luce = colore dell'acqua a quell'ora (il particellare non sente le luci della scena).
        /// </summary>
        public static void Schizzo(Vector3 pos, Vector3 velocita, float sotto, Color luce)
        {
            Prepara();
            float g = -Physics.gravity.y;
            float volo = (velocita.y + Mathf.Sqrt(velocita.y * velocita.y + 2f * g * Mathf.Max(0f, sotto))) / g;
            s_gocce.Emit(new ParticleSystem.EmitParams
            {
                position = pos,
                velocity = velocita,
                startSize = Random.Range(0.018f, 0.04f),
                startLifetime = volo,
                startColor = luce,
            }, 1);
        }

        /// <summary>Cerchio che si allarga sull'acqua ferma dove cade qualcosa. grande = diametro finale in metri.</summary>
        public static void CerchioAcqua(Vector3 pos, float grande, Color luce)
        {
            Prepara();
            s_cerchi.Emit(new ParticleSystem.EmitParams
            {
                position = pos,
                velocity = Vector3.zero,
                startSize = grande,
                startLifetime = Random.Range(0.7f, 1.1f),
                startColor = luce,
            }, 1);
        }

        // ------------------------------------------------------------------ interni

        static void Fumo(Vector3 pos, Vector3 vel, float size, float life, Color c)
        {
            s_fumo.Emit(new ParticleSystem.EmitParams
            {
                position = pos,
                velocity = vel,
                startSize = size,
                startLifetime = life,
                startColor = c,
                rotation = Random.Range(0f, 360f),
                angularVelocity = Random.Range(-25f, 25f),
            }, 1);
        }

        static void Scintilla(Vector3 pos, Vector3 vel, float life, float size)
        {
            s_scintille.Emit(new ParticleSystem.EmitParams
            {
                position = pos,
                velocity = vel,
                startSize = size,
                startLifetime = life,
                startColor = Color.white,
            }, 1);
        }

        /// <summary>Quante particelle emettere in questo fotogramma per averne "alSecondo" in media.</summary>
        static int Quanti(ref float acc, float alSecondo)
        {
            acc += alSecondo * Time.deltaTime;
            int n = (int)acc;
            acc -= n;
            return Mathf.Min(n, 4);   // dopo uno scatto lungo non sparare una raffica
        }

        public static bool Vicino(Vector3 p, float max = DistanzaMax)
        {
            if (s_cam == null)
            {
                var cam = Camera.main;
                if (cam == null) return true;
                s_cam = cam.transform;
            }
            return (s_cam.position - p).sqrMagnitude < max * max;
        }

        static void Prepara()
        {
            if (s_root != null) return;
            s_root = new GameObject("Effetti");

            s_fumo = Crea("Fumo", "fumo", false, 1200, true);
            Crescita(s_fumo, 0.35f, 1f);
            Dissolvenza(s_fumo, 0.12f, 0.6f);
            Frena(s_fumo, 0.9f);
            Spinta(s_fumo, Vento + Vector3.up * 0.35f);

            s_gomme = Crea("Gomme", "fumo", false, 900, true);
            Crescita(s_gomme, 0.42f, 1f);
            Dissolvenza(s_gomme, 0.05f, 0.3f);
            Frena(s_gomme, 0.9f);
            Spinta(s_gomme, Vento * 0.8f + Vector3.up * 0.12f);

            s_colonna = Crea("Colonna", "fumo", false, 400, true);
            Crescita(s_colonna, 0.36f, 1f);
            Dissolvenza(s_colonna, 0.14f, 0.4f);
            Spinta(s_colonna, Vento * 0.6f + Vector3.up * 0.35f);

            s_fuoco = Crea("Fuoco", "fuoco", true, 500, true);
            Crescita(s_fuoco, 1f, 0.45f);
            Dissolvenza(s_fuoco, 0.08f, 0.45f);
            Frena(s_fuoco, 0.6f);
            Spinta(s_fuoco, Vento * 0.5f + Vector3.up * 1.2f);
            var tsa = s_fuoco.textureSheetAnimation;
            tsa.cycleCount = 2;   // la fiamma tremola per tutta la sua vita breve

            s_esplosione = Crea("Esplosione", "esplosione", false, 120, true);
            Crescita(s_esplosione, 0.55f, 1f);
            Frena(s_esplosione, 2.2f);
            Spinta(s_esplosione, Vector3.up * 0.8f);

            s_scintille = Crea("Scintille", "scintilla", true, 400, false);
            var main = s_scintille.main;
            main.gravityModifier = 1f;
            Dissolvenza(s_scintille, 0f, 0.5f);
            var r = s_scintille.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Stretch;
            r.velocityScale = 0.045f;
            r.lengthScale = 1.5f;

            s_lampo = Crea("Lampo", "lampo", true, 40, false);

            s_traccianti = Crea("Traccianti", "scintilla", true, 40, false);
            r = s_traccianti.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Stretch;
            r.velocityScale = 0.012f;            // circa 11 m di striscia
            r.lengthScale = 1f;
            r.minParticleSize = 0.003f;          // due pixel anche in fondo: da dietro si vede solo la punta

            s_gocce = Crea("Gocce", "goccia", false, 300, false);
            main = s_gocce.main;
            main.gravityModifier = 1f;
            r = s_gocce.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Stretch;
            r.velocityScale = 0.02f;
            r.lengthScale = 1.2f;
            r.sharedMaterial.renderQueue = 3007;   // davanti ai veli d'acqua delle fontane

            s_cerchi = Crea("Cerchi", "cerchio", false, 200, false);
            Crescita(s_cerchi, 0.12f, 1f);
            Dissolvenza(s_cerchi, 0.1f, 0.25f);
            r = s_cerchi.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.HorizontalBillboard;
            r.sharedMaterial.renderQueue = 3004;   // sopra il pelo dell'acqua
        }

        static ParticleSystem Crea(string nome, string texture, bool additivo, int max, bool foglio)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(s_root.transform, false);
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);

            var main = ps.main;
            main.loop = true;
            main.playOnAwake = false;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.maxParticles = max;
            main.startSpeed = 0f;
            main.startLifetime = 1f;
            main.startSize = 1f;
            main.gravityModifier = 0f;
            main.cullingMode = ParticleSystemCullingMode.AlwaysSimulate;   // le particelle sono sparse ovunque nel mondo
            main.scalingMode = ParticleSystemScalingMode.Hierarchy;

            var em = ps.emission;
            em.enabled = false;   // si emette solo dal codice, con Emit
            var sh = ps.shape;
            sh.enabled = false;

            if (foglio)
            {
                var tsa = ps.textureSheetAnimation;
                tsa.enabled = true;
                tsa.mode = ParticleSystemAnimationMode.Grid;
                tsa.numTilesX = 4;
                tsa.numTilesY = 4;
                tsa.animation = ParticleSystemAnimationType.WholeSheet;
                tsa.frameOverTime = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, 0f, 1f, 1f));
                tsa.cycleCount = 1;
            }

            var r = ps.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Billboard;
            r.sortMode = ParticleSystemSortMode.Distance;
            r.minParticleSize = 0f;
            r.maxParticleSize = 3f;   // l'esplosione vista da vicino può coprire lo schermo
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.sharedMaterial = Materiale(texture, additivo);

            ps.Play();
            return ps;
        }

        /// <summary>Materiale delle particelle, buono anche per veli d'acqua e aloni disegnati con una mesh.</summary>
        public static Material Materiale(string texture, bool additivo)
        {
            var sh = Resources.Load<Shader>("Salento/Particella");
            if (sh == null) sh = Shader.Find("Sprites/Default");
            var m = new Material(sh) { name = "Effetto_" + texture };
            var tex = Resources.Load<Texture2D>("Salento/Effetti/" + texture);
            if (tex != null)
            {
                tex.wrapMode = TextureWrapMode.Clamp;   // i fotogrammi vicini non sbavano sui bordi
                m.mainTexture = tex;
            }
            else Debug.LogWarning("[Effetti] Manca la texture Salento/Effetti/" + texture + ": lancia Tools/genera_effetti.py");
            m.SetFloat("_Src", (float)(additivo ? BlendMode.One : BlendMode.SrcAlpha));
            m.SetFloat("_Dst", (float)(additivo ? BlendMode.One : BlendMode.OneMinusSrcAlpha));
            m.SetFloat("_Additivo", additivo ? 1f : 0f);
            m.renderQueue = additivo ? 3010 : 3000;   // le fiamme sopra il fumo
            return m;
        }

        /// <summary>Grandezza lungo la vita, in proporzione alla grandezza iniziale.</summary>
        static void Crescita(ParticleSystem ps, float da, float a)
        {
            var sol = ps.sizeOverLifetime;
            sol.enabled = true;
            sol.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.EaseInOut(0f, da, 1f, a));
        }

        /// <summary>Compare in fretta (fino a "entrata") e sparisce piano dopo "uscita" (frazioni della vita).</summary>
        static void Dissolvenza(ParticleSystem ps, float entrata, float uscita)
        {
            var col = ps.colorOverLifetime;
            col.enabled = true;
            var g = new Gradient();
            var alpha = entrata > 0f
                ? new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, entrata), new GradientAlphaKey(1f, uscita), new GradientAlphaKey(0f, 1f) }
                : new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(1f, uscita), new GradientAlphaKey(0f, 1f) };
            g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, alpha);
            col.color = new ParticleSystem.MinMaxGradient(g);
        }

        /// <summary>Attrito dell'aria: lo slancio iniziale si spegne.</summary>
        static void Frena(ParticleSystem ps, float attrito)
        {
            var lv = ps.limitVelocityOverLifetime;
            lv.enabled = true;
            lv.limit = 1000f;
            lv.drag = attrito;
        }

        /// <summary>Spinta costante in m/s² (aria calda che sale, vento).</summary>
        static void Spinta(ParticleSystem ps, Vector3 f)
        {
            var fo = ps.forceOverLifetime;
            fo.enabled = true;
            fo.space = ParticleSystemSimulationSpace.World;
            fo.x = f.x;
            fo.y = f.y;
            fo.z = f.z;
        }
    }
}
