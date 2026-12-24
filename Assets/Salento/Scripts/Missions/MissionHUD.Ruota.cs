using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La ruota delle armi (Q, L1) e della radio (R, croce destra): un tocco passa all'arma o alla stazione dopo, tenendo premuto il gioco
    /// rallenta e si sceglie con la levetta destra, col mouse o con la rotellina; lasciando il tasto si prende. Uno spicchio per arma, o per
    /// stazione di radio.json. Il disegno è Hud/ruota_N.png, uno per numero di spicchi (Tools/genera_hud.py ruota).
    /// </summary>
    public partial class MissionHUD
    {
        enum Giro { Niente, Armi, Radio }

        public KeyCode weaponKey = KeyCode.Q, radioKey = KeyCode.R;
        const float Tieni = 0.18f, Lento = 0.25f;       // da quanto si tiene il tasto prima che si apra, in secondi veri; quanto rallenta il tempo
        const float BordoPelle = 0.842f, BordoDisco = 0.396f;       // in parti del raggio dell'immagine: li scrive genera_hud.py

        Giro m_giro;                // il tasto premuto adesso
        bool m_ruota;               // e la ruota è aperta
        float m_giroDa, m_ruotaDa;
        int m_spicchio, m_spicchi, m_inUso;
        Vector2 m_puntatore;        // dove ha portato il mouse, da quando è aperta
        SalentoRadio m_radio;
        string m_ruotaNome, m_ruotaSotto, m_ruotaStato;
        Color m_ruotaColore;
        float m_danno, m_gittata, m_ritmo;

        /// <param name="libero">Nessun pannello e nessuna pausa sullo schermo.</param>
        void GuardaRuota(Ped ped, bool libero)
        {
            libero = libero && PausaPossibile(ped) && !PlayerController.CutsceneActive && FollowCamera.ShowroomTarget == null;
            bool armi = libero && !ped.IsInBoat && !ped.IsInPlane, radio = libero && ped.IsInCraft;
            if (m_giro == Giro.Niente)
            {
                m_giro = armi && Comandi.Giu(weaponKey) ? Giro.Armi : radio && Comandi.Giu(radioKey) ? Giro.Radio : Giro.Niente;
                m_giroDa = Time.unscaledTime;
                return;
            }
            // morto, sceso dal mezzo, una scena che comincia: si chiude senza prendere niente
            if (!(m_giro == Giro.Armi ? armi : radio) || (m_ruota && Comandi.Giu(KeyCode.Escape))) { ChiudiRuota(); return; }

            bool tenuto = Comandi.Tenuto(m_giro == Giro.Armi ? weaponKey : radioKey);
            if (m_ruota)
            {
                int s = Puntato();
                if (s != m_spicchio) { m_spicchio = s; LeggiSpicchio(ped); SalentoAudio.PlayUi("hit"); }
                if (tenuto) return;
                if (m_giro == Giro.Radio) { if (m_spicchio != m_radio.Accesa) m_radio.Accendi(m_spicchio); }
                else if (PlayerController.HaArma(ped, Weapons.Order[m_spicchio])) ped.Weapon = Weapons.Order[m_spicchio];
                ChiudiRuota();
            }
            else if (!tenuto)
            {
                if (m_giro == Giro.Radio) m_radio.Accendi((m_radio.Accesa + 1) % SalentoRadio.Stazioni.Length);
                else PlayerController.CambiaArma(ped, 1);
                ChiudiRuota();
            }
            else if (Time.unscaledTime - m_giroDa >= Tieni) ApriRuota(ped);
        }

        void ApriRuota(Ped ped)
        {
            m_ruota = true;
            m_ruotaDa = Time.unscaledTime;
            m_spicchi = m_giro == Giro.Armi ? Weapons.Order.Length : SalentoRadio.Stazioni.Length;
            m_inUso = m_spicchio = m_giro == Giro.Armi ? Mathf.Max(0, System.Array.IndexOf(Weapons.Order, ped.Weapon)) : m_radio.Accesa;
            m_puntatore = Vector2.zero;
            Time.timeScale = Lento;
            LeggiSpicchio(ped);
            SalentoAudio.PlayUi("hit");
        }

        void ChiudiRuota()
        {
            if (m_ruota && Time.timeScale == Lento) Time.timeScale = 1f;       // se intanto l'ha fermato la fine della missione, resta fermo
            m_ruota = false;
            m_giro = Giro.Niente;
        }

        /// <summary>Lo spicchio verso cui si spinge; al centro resta l'ultimo.</summary>
        int Puntato()
        {
            float rotella = Input.mouseScrollDelta.y, passo = 360f / m_spicchi;
            if (Mathf.Abs(rotella) > 0.1f)
            {
                m_puntatore = Vector2.zero;
                return (m_spicchio + (rotella > 0f ? m_spicchi - 1 : 1)) % m_spicchi;
            }
            Vector2 v = Comandi.Visuale;
            if (v.sqrMagnitude > 0.25f) m_puntatore = Vector2.zero;
            else
            {
                m_puntatore = Vector2.ClampMagnitude(m_puntatore + new Vector2(Input.GetAxis("Mouse X"), Input.GetAxis("Mouse Y")) * (0.16f * Opzioni.Mouse), 1f);
                v = m_puntatore;
                if (v.sqrMagnitude < 0.25f) return m_spicchio;
            }
            float gradi = Mathf.Atan2(v.x, v.y) * Mathf.Rad2Deg;
            // sul filo fra due spicchi non salta avanti e indietro
            if (Mathf.Abs(Mathf.DeltaAngle(gradi, m_spicchio * passo)) < passo * 0.5f + 4f) return m_spicchio;
            return Mathf.RoundToInt(Mathf.Repeat(gradi, 360f) / passo) % m_spicchi;
        }

        /// <summary>Le scritte in mezzo: si preparano quando cambia lo spicchio, non a ogni fotogramma.</summary>
        void LeggiSpicchio(Ped ped)
        {
            m_ruotaSotto = m_ruotaStato = null;
            m_ruotaColore = Hud.Verde;
            if (m_giro == Giro.Radio)
            {
                var s = SalentoRadio.Stazioni[m_spicchio];
                m_ruotaNome = s.nome;
                m_ruotaSotto = s.genere;
                if (m_spicchio == m_inUso && m_spicchio > 0) m_ruotaStato = m_radio.Brano ?? "In onda";
                return;
            }
            int id = Weapons.Order[m_spicchio];
            var a = Weapons.Get(id);
            m_ruotaNome = a.name;
            if (!PlayerController.HaArma(ped, id))
            {
                m_ruotaSotto = "Non ce l'hai";
                m_ruotaStato = "In ferramenta: " + Hud.Euro(SalentoActivities.PrezzoArma(id));
                m_ruotaColore = Hud.Tufo;
                return;
            }
            // radice: se no accanto al fucile da caccia pugni e mazza non avrebbero barra
            m_danno = Mathf.Sqrt(a.damage * a.pellets / 80f);
            m_gittata = Mathf.Sqrt(a.range / 150f);
            m_ritmo = Mathf.Sqrt(0.09f / a.interval);
            if (id != 0 && ped.IsInVehicle && (ped.CurrentVehicle.ShowsDriver || !Weapons.CanDriveBy(id))) { m_ruotaStato = "Non mentre guidi"; m_ruotaColore = Hud.Rosso; }
            else if (m_spicchio == m_inUso) m_ruotaStato = "In mano";
        }

        void DisegnaRuota(Ped me, float W, float H)
        {
            var foglio = Hud.Immagine("ruota_" + Hud.Numero(m_spicchi));
            if (foglio == null || !Hud.Adesso) return;
            // fra il radar e il quadrante; k al posto di u, così su uno schermo stretto rimpicciolisce tutta insieme
            float raggio = Mathf.Min(350f * Hud.U, W * 0.5f - 404f * Hud.U), k = raggio / 350f, passo = 360f / m_spicchi;
            var c = new Vector2(W * 0.5f, H * 0.46f);
            var r = new Rect(c.x - raggio, c.y - raggio, raggio * 2f, raggio * 2f);
            if (!Hud.Occupa(Hud.Posto.Ruota, r)) return;
            float a = Mathf.Clamp01((Time.unscaledTime - m_ruotaDa) / 0.12f);

            var bianco = new Color(1f, 1f, 1f, a);
            var velo = Hud.Immagine("velo");
            GUI.color = bianco;
            if (velo != null) GUI.DrawTexture(new Rect(c.x - raggio * 1.5f, c.y - raggio * 1.35f, raggio * 3f, raggio * 2.7f), velo);
            Casella(r, foglio, 0);
            var m0 = GUI.matrix;
            GUIUtility.RotateAroundPivot(m_spicchio * passo, c);
            Casella(r, foglio, 1);
            GUI.matrix = m0;

            float giro = raggio * (BordoPelle + BordoDisco) * 0.5f, lato = Mathf.Min(raggio * 0.35f, 2f * giro * Mathf.Sin(Mathf.PI / m_spicchi) - 34f * k);
            for (int i = 0; i < m_spicchi; i++)
            {
                float rad = i * passo * Mathf.Deg2Rad, l = i == m_spicchio ? lato * 1.12f : lato;
                var p = new Rect(c.x + giro * Mathf.Sin(rad) - l * 0.5f, c.y - giro * Mathf.Cos(rad) - l * 0.5f, l, l);
                if (m_giro == Giro.Radio) { Stemma(SalentoRadio.Stazioni[i], p, a, k); continue; }
                int id = Weapons.Order[i];
                var figura = Hud.Arma(id);
                // quelle che non ha: solo l'impronta sulla pelle
                GUI.color = PlayerController.HaArma(me, id) ? bianco : new Color(0.24f, 0.13f, 0.07f, 0.5f * a);
                if (figura != null) GUI.DrawTexture(p, figura, ScaleMode.ScaleToFit, true);
            }
            GUI.color = bianco;
            Casella(r, foglio, 2);
            GUI.color = Color.white;

            InMezzo(c, k, a);
            ComandiRuota(W, H, a);
        }

        /// <summary>Una delle tre caselle del foglio: 0 la pelle, 1 lo spicchio acceso, 2 il cerchio di legno.</summary>
        static void Casella(Rect r, Texture2D foglio, int quale) => GUI.DrawTextureWithTexCoords(r, foglio, new Rect(quale / 3f, 0f, 1f / 3f, 1f));

        /// <summary>Il logo di una stazione; se non è ancora fatto, un tondo col suo nome.</summary>
        static void Stemma(SalentoRadio.Stazione s, Rect r, float a, float k)
        {
            var logo = string.IsNullOrEmpty(s.logo) ? null : Hud.Immagine(s.logo);
            GUI.color = new Color(1f, 1f, 1f, a);
            if (logo != null) { GUI.DrawTexture(r, logo, ScaleMode.ScaleToFit, true); return; }
            GUI.color = Color.white;
            float b = 5f * k;
            Hud.Arrotondato(r, Con(Hud.Tufo, a), r.width * 0.5f);
            Hud.Arrotondato(new Rect(r.x + b, r.y + b, r.width - 2f * b, r.height - 2f * b), new Color(0.13f, 0.09f, 0.07f, a), r.width * 0.5f - b);
            float d = r.width * 0.16f;
            Hud.Testo(s.nome, new Rect(r.x + d, r.y + d, r.width - 2f * d, r.height - 2f * d), 25f * k, Con(Hud.Panna, a), TextAnchor.MiddleCenter, Hud.Mano.Forte, true);
        }

        /// <summary>Nel disco: il nome, com'è l'arma o che cosa trasmette la stazione, e se la si sta usando.</summary>
        void InMezzo(Vector2 c, float k, float a)
        {
            float mezza = 104f * k, cap = 27f * k;
            Color panna = Con(Hud.Panna, a);
            float larga = Hud.LargaScritta(m_ruotaNome, cap);
            Hud.Scritta(m_ruotaNome, c.x, c.y - 42f * k, cap * Mathf.Min(1f, 2f * mezza / Mathf.Max(1f, larga)), Con(Hud.Tufo, a), 0.5f);
            if (m_ruotaSotto != null)
                Hud.Testo(m_ruotaSotto, new Rect(c.x - mezza, c.y - 26f * k, 2f * mezza, 56f * k), 25f * k, panna, TextAnchor.MiddleCenter, Hud.Mano.Forte, true);
            else if (m_giro == Giro.Armi)
            {
                Dote("Danno", m_danno, 0);
                Dote("Gittata", m_gittata, 1);
                Dote("Velocità", m_ritmo, 2);
            }
            if (m_ruotaStato != null)
                Hud.Testo(m_ruotaStato, new Rect(c.x - 80f * k, c.y + 45f * k, 160f * k, 48f * k), 22f * k, Con(m_ruotaColore, a), TextAnchor.UpperCenter, Hud.Mano.Forte, true);

            void Dote(string nome, float quanto, int riga)
            {
                float y = c.y + (-28f + 23f * riga) * k;
                Hud.Testo(nome, new Rect(c.x - mezza, y, 74f * k, 22f * k), 20f * k, panna);
                if (a >= 1f) Hud.Barra(new Rect(c.x - mezza + 82f * k, y + 4f * k, 2f * mezza - 82f * k, 15f * k), quanto, 0f, new Color32(226, 160, 62, 255), k * 0.6f);
            }
        }

        /// <summary>Come si usa, in fondo allo schermo al posto degli altri comandi.</summary>
        void ComandiRuota(float W, float H, float a)
        {
            float u = Hud.U, alto = 26f * u, larga = 0f;
            string scegli = Comandi.Nome(KeyCode.Mouse2), prendi = Comandi.Nome(m_giro == Giro.Armi ? weaponKey : radioKey), annulla = Comandi.Nome(KeyCode.Escape);
            for (int giri = 0; giri < 2; giri++)        // prima si misura, poi si disegna
            {
                float x = (W - larga) * 0.5f, x0 = x;
                if (giri == 1)
                {
                    var r = new Rect(x, H - 51f * u, larga, 42f * u);
                    if (!Hud.Posa(Hud.Posto.Comandi, ref r, 0)) return;
                }
                Voce(scegli, "Scegli");
                Voce(prendi, m_giro == Giro.Armi ? "Lascia per prenderla" : "Lascia per ascoltarla");
                Voce(annulla, "Annulla");
                larga = x - x0 - 26f * u;

                void Voce(string tasto, string testo)
                {
                    float w = giri == 0 ? Hud.LargaTasto(tasto, alto) : Hud.Tasto(tasto, x, H - 30f * u, alto, a);
                    x += w + 8f * u;
                    x += (giri == 0 ? Hud.LargaRiga(testo, 22f * u) : Hud.Riga(testo, x, H - 22f * u, 22f * u, Con(Color.white, a))) + 26f * u;
                }
            }
        }
    }
}
