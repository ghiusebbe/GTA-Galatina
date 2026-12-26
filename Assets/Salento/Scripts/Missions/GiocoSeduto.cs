using System.Collections;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Quello che hanno in comune i giochi che si fanno senza pannello, coi propri occhi (briscola, slot, corsa in TV): ci si mette al
    /// proprio posto al buio, la visuale passa negli occhi del giocatore, sullo schermo restano le righe dei tasti, e alla fine tutto torna com'era.
    /// </summary>
    public abstract class GiocoSeduto : MonoBehaviour
    {
        protected PosaCarte m_io;                 // il giocatore da seduto
        protected Camera m_cam;                   // la telecamera, finché è qui
        protected bool m_seduto, m_puntatore;     // al suo posto (o ci sta andando); la freccia del mouse si vede
        protected float m_nero, m_neroMeta;       // quanto è scuro lo schermo, e dove deve arrivare
        protected string m_invito;                // la frase accanto al tasto; null = niente
        protected float m_invitoDa;

        KeyCode m_invitoTasto;
        string m_scegli, m_scegliSu;              // le righe di sopra: come si cambia carta o puntata, e quello che si sceglie con su e giù
        bool m_alzarsi;                           // la riga per alzarsi
        protected Coroutine m_corso;
        float m_vitaIo, m_vicinoPrima, m_campoPrima;
        Vector3 m_prima;                          // dov'era il giocatore prima di sedersi
        Quaternion m_primaGiro;

        protected static bool Ricercato => WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0;

        protected static bool ConfermaTasto => Comandi.Giu(KeyCode.Return) || (!Comandi.UsaPad && Comandi.Giu(KeyCode.E));
        protected bool Conferma => ConfermaTasto || (!Comandi.UsaPad && Clic);
        /// <summary>Il clic che vale in qualunque punto dello schermo. Col tocco non quello caduto sulle righe dei tasti: lì il dito ha già fatto la sua parte.</summary>
        protected bool Clic => Input.GetMouseButtonDown(0) && !SulleRighe;
        /// <summary>Col tocco, dove con la tastiera c'è solo il tasto e nessuna riga da toccare (mandare avanti il mazziere): un dito in qualunque punto.</summary>
        protected bool ToccoOvunque => Tocco.Mostra && Clic;

        Rect m_righe;                             // col tocco: dove stanno le righe dei tasti, con un po' d'aria attorno
        int m_righeQuando = -9;                   // il fotogramma in cui si sono disegnate

        /// <summary>Col tocco: il dito sta sulle righe dei tasti (o su un altro pulsante dello schermo). Quello che c'è lì dietro, una carta o una faccia, non lo sceglie.</summary>
        protected bool SulleRighe
        {
            get
            {
                if (!Tocco.Attivo) return false;
                if (Tocco.Preso) return true;
                Vector3 f = Input.mousePosition;
                return m_righeQuando >= Time.frameCount - 1 && m_righe.Contains(new Vector2(f.x, Screen.height - f.y));
            }
        }
        protected static KeyCode TastoConferma => Comandi.UsaPad ? KeyCode.Return : KeyCode.E;

        protected static int Rotella()
        {
            float r = Input.GetAxisRaw("Mouse ScrollWheel");
            return r > 0.01f ? 1 : r < -0.01f ? -1 : 0;
        }

        protected static IEnumerator Aspetta(float s) { for (float t = 0f; t < s; t += Time.deltaTime) yield return null; }

        // ------------------------------------------------------------------ sedersi e alzarsi

        /// <summary>Si comincia: da qui comandi e visuale sono del gioco. 'corso' è tutto quello che succede finché non ci si alza.</summary>
        protected void Comincia(Ped ped, IEnumerator corso)
        {
            ped.TriggerInteract();
            m_prima = ped.transform.position;
            m_primaGiro = ped.transform.rotation;
            m_vitaIo = ped.Health;
            m_seduto = true;
            PlayerController.Seduto = true;
            PlayerController.UiOpen = true;
            ped.Movement = Vector3.zero;
            Zitto();
            m_corso = StartCoroutine(corso);
        }

        /// <summary>A schermo nero: il giocatore al suo posto e la telecamera nei suoi occhi. Falso se non si può.</summary>
        protected bool AlPosto(Ped ped, Vector3 sedile, Quaternion giro)
        {
            m_io = PosaCarte.Siedi(ped, sedile, giro);
            m_cam = Camera.main;
            if (m_io == null || m_cam == null) { if (m_io != null) m_io.Alzati(true); m_io = null; m_cam = null; return false; }
            m_vicinoPrima = m_cam.nearClipPlane;
            m_campoPrima = m_cam.fieldOfView;
            m_cam.nearClipPlane = 0.06f;
            return true;
        }

        Renderer[] m_corpo;

        /// <summary>A schermo nero, senza sedersi: chi gioca resta dov'è, ma non si vede, e la telecamera la muove il gioco. Falso se non si può.</summary>
        protected bool DaInPiedi(Ped ped)
        {
            m_cam = Camera.main;
            if (m_cam == null) return false;
            m_vicinoPrima = m_cam.nearClipPlane;
            m_campoPrima = m_cam.fieldOfView;
            m_corpo = ped.GetComponentsInChildren<Renderer>();
            foreach (var r in m_corpo) r.forceRenderingOff = true;
            return true;
        }

        /// <summary>Fine: tutto com'era prima di sedersi.</summary>
        protected void TornaInPiedi(Ped ped)
        {
            if (m_corso != null) StopCoroutine(m_corso);
            m_corso = null;
            if (m_io != null)
            {
                m_io.Alzati(true);
                m_io = null;
                ped.transform.SetPositionAndRotation(m_prima, m_primaGiro);
                Physics.SyncTransforms();
            }
            if (m_corpo != null) foreach (var r in m_corpo) if (r != null) r.forceRenderingOff = false;
            m_corpo = null;
            if (m_cam != null) { m_cam.nearClipPlane = m_vicinoPrima; m_cam.fieldOfView = m_campoPrima; }
            m_cam = null;
            m_seduto = false;
            Zitto();
            m_nero = m_neroMeta = 0f;
            PlayerController.Seduto = false;
            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
            FollowCamera.SwallowClick = Input.GetMouseButton(0);     // il clic di adesso non deve sparare
        }

        /// <summary>Qualcosa interrompe il gioco: ci sparano, ci arrestano, comincia una scena.</summary>
        protected bool Disturbato(Ped ped) =>
            ped == null || ped.IsDead || ped.Health < m_vitaIo - 0.5f || SalentoGame.InArresto || Ricercato || PlayerController.CutsceneActive
            || (MissionHUD.Instance != null && MissionHUD.Instance.FermoAFineMissione);

        /// <summary>Ogni fotogramma da seduti: lo schermo che si scurisce o si riapre.</summary>
        protected void Sfuma() => m_nero = Mathf.MoveTowards(m_nero, m_neroMeta, Time.deltaTime * 4f);

        protected void TieniMouse()
        {
            Cursor.lockState = CursorLockMode.Confined;                 // la freccia si vede solo quando serve a scegliere
            Cursor.visible = m_puntatore && !Comandi.UsaPad;
        }

        // ------------------------------------------------------------------ le righe dei tasti

        /// <summary>Che cosa si può fare adesso: come si sceglie, che cosa fa il tasto di conferma, e come ci si alza.</summary>
        protected void Invito(string testo, KeyCode tasto, string scegli = null, bool alzarsi = false, string scegliSu = null)
        {
            if (m_invito == null) m_invitoDa = Time.time;
            m_invito = testo;
            m_invitoTasto = tasto;
            m_scegli = scegli;
            m_scegliSu = scegliSu;
            m_alzarsi = alzarsi;
        }

        /// <summary>Che cosa fa Esc.</summary>
        protected virtual string Smetti => "Ti alzi";

        /// <summary>Finché dura, al posto delle righe c'è solo questa, con Esc: chi si alza a gioco cominciato deve volerlo.</summary>
        protected string m_sicuro;
        protected float m_sicuroFino;

        /// <summary>Col tocco Esc non c'è: se ci si può alzare anche quando non tocca a chi gioca (il patrunu a serata cominciata),
        /// la riga per farlo resta sullo schermo tutto il tempo.</summary>
        protected virtual bool SiAlzaSempre => false;

        protected void Zitto() { m_invito = m_scegli = m_scegliSu = null; m_alzarsi = m_puntatore = false; }

        /// <summary>In basso a destra, una riga per comando, finché tocca a chi gioca; se c'è una battuta lunga stanno sopra.
        /// Col tocco ogni riga è un pulsante: più alte, coi tasti più grandi, e le due frecce per scegliere si toccano una per una.</summary>
        protected void Suggerimenti()
        {
            bool sicuro = Time.time < m_sicuroFino, tocco = Tocco.Mostra;
            bool sempre = tocco && SiAlzaSempre;
            if ((m_invito == null && !sicuro && !sempre) || !PlayerController.Seduto) return;
            float u = Hud.U, passo = 50f * u, x = Screen.width - 60f * u, fondo = Screen.height - 60f * u, dallAlto = Screen.height * 0.4f;
            if (tocco)
            {
                passo = Mathf.Max(passo, 8f * Tocco.Mm);
                // dentro i bordi buoni dello schermo (tacca, angoli tondi); più alte, possono salire di più per far posto a una battuta
                x = Mathf.Min(x, Screen.safeArea.xMax - 24f * u);
                fondo = Mathf.Min(fondo, Screen.height - Screen.safeArea.yMin - 24f * u);
                dallAlto = Screen.height * 0.15f;
            }
            string esc = Comandi.Nome(KeyCode.Escape);
            if (sicuro)
            {
                float l = LargoRiga(esc, null, m_sicuro);
                var dove = new Rect(x - l, fondo - passo, l, passo);
                if (!Hud.Posa(Hud.Posto.Comandi, ref dove, -1, dallAlto)) return;
                Righe(dove);
                RigaTasto(esc, null, m_sicuro, dove.xMax, dove.y + passo * 0.5f, 1f, passo, KeyCode.Escape);
                return;
            }
            bool invito = m_invito != null, alzarsi = m_alzarsi || sempre;
            float a = invito ? Mathf.Clamp01((Time.time - m_invitoDa) / 0.15f) : 1f;
            int righe = (invito ? 1 : 0) + (m_scegliSu != null ? 1 : 0) + (m_scegli != null ? 1 : 0) + (alzarsi ? 1 : 0);
            bool pad = Comandi.UsaPad;
            string t1 = pad ? "Croce" : "A", t2 = pad ? null : "D", su = pad ? "Croce" : "W", giu = pad ? null : "S";
            if (tocco) { t1 = "<"; t2 = ">"; su = "Freccia su"; giu = "Freccia giù"; }      // col dito: due frecce da toccare
            string conferma = m_invitoTasto == KeyCode.None ? null : Comandi.Nome(m_invitoTasto);
            float largo = invito ? LargoRiga(conferma, null, m_invito) : 0f;
            if (m_scegliSu != null) largo = Mathf.Max(largo, LargoRiga(su, giu, m_scegliSu));
            if (m_scegli != null) largo = Mathf.Max(largo, LargoRiga(t1, t2, m_scegli));
            if (alzarsi) largo = Mathf.Max(largo, LargoRiga(esc, null, Smetti));
            var r = new Rect(x - largo, fondo - righe * passo, largo, righe * passo);
            if (!Hud.Posa(Hud.Posto.Comandi, ref r, -1, dallAlto)) return;
            Righe(r);
            float yc = r.y + passo * 0.5f;
            if (m_scegliSu != null) { RigaTasto(su, giu, m_scegliSu, x, yc, a, passo, KeyCode.W, KeyCode.S); yc += passo; }
            if (m_scegli != null) { RigaTasto(t1, t2, m_scegli, x, yc, a, passo, KeyCode.A, KeyCode.D); yc += passo; }
            if (invito) { RigaTasto(conferma, null, m_invito, x, yc, a, passo, m_invitoTasto); yc += passo; }
            if (alzarsi) RigaTasto(esc, null, Smetti, x, yc, a, passo, KeyCode.Escape);
        }

        /// <summary>Col tocco: si segna dove stanno le righe, fino ai bordi dello schermo. Un dito che cade lì e manca la riga non deve valere come "avanti".</summary>
        void Righe(Rect r)
        {
            if (!Tocco.Mostra) return;
            m_righe = Rect.MinMaxRect(r.x - 2f * Tocco.Mm, r.y - Tocco.Mm, Screen.width, Screen.height);
            m_righeQuando = Time.frameCount;
        }

        const float Corpo = 32f, AltoTasto = 36f;

        // col tocco un tasto è largo quanto un dito, e fra le due frecce c'è più aria
        static float AltoTastoOra => Tocco.Mostra ? Mathf.Max(AltoTasto * Hud.U, 5f * Tocco.Mm) : AltoTasto * Hud.U;
        static float FraTasti => Tocco.Mostra ? 2f * Tocco.Mm : 6f * Hud.U;
        /// <summary>Col tocco le due frecce per scegliere si disegnano come tasti veri: col simbolo "tocca" sarebbero due uguali, e non si capirebbe quale va dove.</summary>
        static bool? Disegnati(string t2) => t2 != null && Tocco.Mostra ? false : (bool?)null;

        static float LargoRiga(string t1, string t2, string testo)
        {
            float alto = AltoTastoOra;
            bool? pad = Disegnati(t2);
            return Hud.LargaRiga(testo, Corpo * Hud.U) + (t1 != null ? Hud.LargaTasto(t1, alto, pad) + 14f * Hud.U : 0f) + (t2 != null ? Hud.LargaTasto(t2, alto, pad) + FraTasti : 0f);
        }

        /// <summary>Una riga: uno o due tasti e la frase, allineata a destra. passo = quanto è alta; k1 e k2 = i tasti veri, per chi tocca.</summary>
        static void RigaTasto(string t1, string t2, string testo, float destra, float yc, float a, float passo, KeyCode k1, KeyCode k2 = KeyCode.None)
        {
            float u = Hud.U, alto = AltoTastoOra, largo = LargoRiga(t1, t2, testo), x = destra - largo;
            bool? pad = Disegnati(t2);
            if (Tocco.Mostra && t1 != null)
            {
                float aria = 2f * Tocco.Mm, cima = yc - passo * 0.5f;
                if (t2 == null) Premibile(new Rect(x - aria, cima, largo + 2f * aria, passo), k1);      // un tasto solo: si tocca tutta la riga
                else
                {
                    // due frecce: ognuna il suo pezzo, fino a metà dello spazio che le separa
                    float mezzo = x + Hud.LargaTasto(t1, alto, pad) + FraTasti * 0.5f;
                    Premibile(Rect.MinMaxRect(x - aria, cima, mezzo, cima + passo), k1);
                    Premibile(Rect.MinMaxRect(mezzo, cima, mezzo + FraTasti * 0.5f + Hud.LargaTasto(t2, alto, pad) + aria, cima + passo), k2);
                }
            }
            if (t1 != null) x += Hud.Tasto(t1, x, yc, alto, a, pad) + (t2 != null ? FraTasti : 14f * u);
            if (t2 != null) x += Hud.Tasto(t2, x, yc, alto, a, pad) + 14f * u;
            Hud.Riga(testo, x, yc + Corpo * 0.36f * u, Corpo * u, new Color(1f, 1f, 1f, a));
        }

        /// <summary>Un pezzo di riga che si tocca. Tocco.Zona si prende da sé 2 mm in più tutto attorno: qui si tolgono prima,
        /// così il pezzo è proprio r e due righe vicine non si pestano.</summary>
        static void Premibile(Rect r, KeyCode tasto)
        {
            float aria = 2f * Tocco.Mm, dx = Mathf.Min(aria, r.width * 0.5f - 1f), dy = Mathf.Min(aria, r.height * 0.5f - 1f);
            Tocco.Zona(new Rect(r.x + dx, r.y + dy, r.width - 2f * dx, r.height - 2f * dy), tasto);
        }

        protected void Buio()
        {
            GUI.color = new Color(0f, 0f, 0f, Mathf.Clamp01(m_nero));
            GUI.DrawTexture(new Rect(0f, 0f, Screen.width, Screen.height), Texture2D.whiteTexture);
            GUI.color = Color.white;
        }
    }
}
