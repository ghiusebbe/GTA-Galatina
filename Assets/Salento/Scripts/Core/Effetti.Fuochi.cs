using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// I fuochi d'artificio: stelle che partono di scatto, rallentano e cadono spegnendosi. Quando e dove si spara lo decide
    /// World/FuochiArtificio.cs. Di notte la nebbia chiude a 360 m e oltre non si disegna: questi si vedono lo stesso, perché il
    /// loro materiale non la sente e chi spara li tiene dentro la distanza di disegno.
    /// </summary>
    public static partial class Effetti
    {
        /// <summary>Peonia = palla di stelle, Doppia = con un cuore di un altro colore, Anello, Salice = pioggia d'oro che scende
        /// piano, Colpo = solo lampo e botto (le batterie delle feste di paese).</summary>
        public enum Fuoco { Peonia, Doppia, Anello, Salice, Colpo }

        static ParticleSystem s_stelle, s_salici, s_aloni;

        // Quanta della velocità iniziale resta lungo la vita della stella: l'aria la frena subito. La somma (0,242) dice quanta
        // strada fa: raggio = velocità x vita x 0,242. Se cambiano questi numeri va rifatto anche quello.
        static readonly float[] s_frenoT = { 0f, 0.10f, 0.25f, 0.50f, 1f }, s_frenoV = { 1f, 0.55f, 0.28f, 0.14f, 0.06f };
        const float Strada = 0.242f;

        /// <summary>Uno scoppio in cielo. raggio in metri; scala = quanto è stato avvicinato alla telecamera (1 = al suo posto).</summary>
        public static void ScoppioInCielo(Vector3 centro, float raggio, Fuoco tipo, Color a, Color b, float scala)
        {
            PreparaFuochi();
            if (tipo == Fuoco.Colpo)
            {
                Alone(centro, 30f * scala, 0.16f, new Color(1f, 0.97f, 0.9f, 1f));
                for (int i = 0; i < 12; i++)
                    Stella(s_stelle, centro, Random.onUnitSphere, raggio * 0.35f, 0.5f, 2.2f, Color.white, scala);
                return;
            }

            Alone(centro, raggio * 0.8f * scala, 0.12f, new Color(1f, 0.96f, 0.88f, 0.9f));                        // lo scoppio
            Alone(centro, raggio * 2.6f * scala, 0.7f, new Color(a.r, a.g, a.b, 0.34f));                           // il chiarore attorno
            switch (tipo)
            {
                case Fuoco.Anello:
                    // un cerchio inclinato a caso, e un po' di stelle in mezzo
                    var giro = Quaternion.Euler(Random.Range(-60f, 60f), Random.Range(0f, 360f), 0f);
                    for (int i = 0; i < 44; i++)
                    {
                        float ang = i / 44f * Mathf.PI * 2f;
                        Stella(s_stelle, centro, giro * new Vector3(Mathf.Cos(ang), 0f, Mathf.Sin(ang)), raggio, 1.9f, 3.6f, a, scala);
                    }
                    Palla(30, centro, raggio * 0.42f, 1.6f, b, scala);
                    break;
                case Fuoco.Salice:
                    for (int i = 0; i < 46; i++)
                        Stella(s_salici, centro, Random.onUnitSphere, raggio * Random.Range(0.85f, 1.05f), Random.Range(3f, 3.8f), 2.8f, a, scala);
                    break;
                case Fuoco.Doppia:
                    Palla(100, centro, raggio, 2.1f, a, scala);
                    Palla(42, centro, raggio * 0.48f, 1.8f, b, scala);
                    break;
                default:
                    Palla(120, centro, raggio, 2.1f, a, scala);
                    break;
            }
        }

        /// <summary>La scia d'oro del razzo che sale: da chiamare a ogni fotogramma con dov'era e dov'è.</summary>
        public static void Scia(Vector3 da, Vector3 a, float scala, ref float acc)
        {
            PreparaFuochi();
            for (int n = Quanti(ref acc, 110f); n > 0; n--)
                s_stelle.Emit(new ParticleSystem.EmitParams
                {
                    position = Vector3.Lerp(da, a, Random.value),
                    velocity = Random.insideUnitSphere * 1.5f,
                    startSize = Random.Range(1.4f, 2.2f) * scala,
                    startLifetime = Random.Range(0.25f, 0.5f),
                    startColor = new Color(1f, 0.72f, 0.36f, 0.8f),
                }, 1);
        }

        /// <summary>Le stelle che finiscono scoppiettando: puntini bianchi sparsi dentro la palla, a ogni fotogramma.</summary>
        public static void Crepitio(Vector3 centro, float raggio, float scala, ref float acc)
        {
            PreparaFuochi();
            for (int n = Quanti(ref acc, 90f); n > 0; n--)
                Alone(centro + Random.insideUnitSphere * raggio, Random.Range(3f, 5f) * scala, 0.07f, new Color(1f, 0.95f, 0.82f, 1f));
        }

        static void Palla(int quante, Vector3 centro, float raggio, float vita, Color c, float scala)
        {
            for (int i = 0; i < quante; i++)
                Stella(s_stelle, centro, Random.onUnitSphere, raggio * Random.Range(0.9f, 1.04f), vita * Random.Range(0.85f, 1.12f), 3.4f, c, scala);
        }

        static void Stella(ParticleSystem ps, Vector3 centro, Vector3 dir, float raggio, float vita, float grande, Color c, float scala)
        {
            ps.Emit(new ParticleSystem.EmitParams
            {
                position = centro,
                velocity = dir * (raggio * scala / (vita * Strada)),
                startSize = grande * scala,
                startLifetime = vita,
                startColor = c,
            }, 1);
        }

        static void Alone(Vector3 pos, float grande, float vita, Color c)
        {
            s_aloni.Emit(new ParticleSystem.EmitParams { position = pos, velocity = Vector3.zero, startSize = grande, startLifetime = vita, startColor = c }, 1);
        }

        static void PreparaFuochi()
        {
            Prepara();
            if (s_aloni != null) return;

            s_stelle = CreaStelle("Stelle", 2600);
            var r = s_stelle.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Stretch;
            r.velocityScale = 0.03f;
            r.lengthScale = 1f;

            // i salici lasciano la scia: sono pochi, le altre stelle no
            s_salici = CreaStelle("Salici", 700);
            r = s_salici.GetComponent<ParticleSystemRenderer>();
            r.trailMaterial = r.sharedMaterial;
            var scie = s_salici.trails;
            scie.enabled = true;
            scie.mode = ParticleSystemTrailMode.PerParticle;
            scie.ratio = 1f;
            scie.lifetime = 0.22f;
            scie.minVertexDistance = 0.6f;
            scie.dieWithParticles = false;
            scie.inheritParticleColor = true;
            scie.widthOverTrail = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, 0.7f, 1f, 0.1f));

            s_aloni = Crea("Aloni", "alone", true, 200, false);
            Dissolvenza(s_aloni, 0f, 0.1f);
            SenzaNebbia(s_aloni);
        }

        static ParticleSystem CreaStelle(string nome, int max)
        {
            var ps = Crea(nome, "alone", true, max, false);
            var main = ps.main;
            main.gravityModifier = 3f;           // la frenata qui sotto rallenta anche la caduta: con 1 non scenderebbero affatto
            Dissolvenza(ps, 0f, 0.62f);

            var k = new Keyframe[s_frenoT.Length];
            for (int i = 0; i < k.Length; i++)   // tratti dritti, sennò la strada fatta non sarebbe più quella calcolata
            {
                float prima = i > 0 ? (s_frenoV[i] - s_frenoV[i - 1]) / (s_frenoT[i] - s_frenoT[i - 1]) : 0f;
                float dopo = i < k.Length - 1 ? (s_frenoV[i + 1] - s_frenoV[i]) / (s_frenoT[i + 1] - s_frenoT[i]) : 0f;
                k[i] = new Keyframe(s_frenoT[i], s_frenoV[i], prima, dopo);
            }
            var v = ps.velocityOverLifetime;
            v.enabled = true;
            v.speedModifier = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(k));

            SenzaNebbia(ps);
            var r = ps.GetComponent<ParticleSystemRenderer>();
            r.minParticleSize = 0.003f;          // due pixel anche da lontano
            return ps;
        }

        static void SenzaNebbia(ParticleSystem ps) => ps.GetComponent<ParticleSystemRenderer>().sharedMaterial.SetFloat("_Nebbia", 0f);
    }
}
