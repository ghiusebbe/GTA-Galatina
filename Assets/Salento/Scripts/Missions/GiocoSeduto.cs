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
        protected static bool Conferma => ConfermaTasto || (!Comandi.UsaPad && Input.GetMouseButtonDown(0));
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

        protected void Zitto() { m_invito = m_scegli = m_scegliSu = null; m_alzarsi = m_puntatore = false; }

        /// <summary>In basso a destra, una riga per comando, finché tocca a chi gioca; se c'è una battuta lunga stanno sopra.</summary>
        protected void Suggerimenti()
        {
            bool sicuro = Time.time < m_sicuroFino;
            if ((m_invito == null && !sicuro) || !PlayerController.Seduto) return;
            if (sicuro)
            {
                float yy = 50f * Hud.U, l = LargoRiga(Comandi.Nome(KeyCode.Escape), null, m_sicuro);
                var dove = new Rect(Screen.width - 60f * Hud.U - l, Screen.height - 60f * Hud.U - yy, l, yy);
                if (Hud.Posa(Hud.Posto.Comandi, ref dove, -1, Screen.height * 0.4f)) RigaTasto(Comandi.Nome(KeyCode.Escape), null, m_sicuro, dove.xMax, dove.y + yy * 0.5f, 1f);
                return;
            }
            float u = Hud.U, a = Mathf.Clamp01((Time.time - m_invitoDa) / 0.15f), passo = 50f * u, x = Screen.width - 60f * u;
            int righe = 1 + (m_scegliSu != null ? 1 : 0) + (m_scegli != null ? 1 : 0) + (m_alzarsi ? 1 : 0);
            bool pad = Comandi.UsaPad;
            string t1 = pad ? "Croce" : "A", t2 = pad ? null : "D", su = pad ? "Croce" : "W", giu = pad ? null : "S";
            string conferma = m_invitoTasto == KeyCode.None ? null : Comandi.Nome(m_invitoTasto), esc = Comandi.Nome(KeyCode.Escape);
            float largo = LargoRiga(conferma, null, m_invito);
            if (m_scegliSu != null) largo = Mathf.Max(largo, LargoRiga(su, giu, m_scegliSu));
            if (m_scegli != null) largo = Mathf.Max(largo, LargoRiga(t1, t2, m_scegli));
            if (m_alzarsi) largo = Mathf.Max(largo, LargoRiga(esc, null, Smetti));
            var r = new Rect(x - largo, Screen.height - 60f * u - righe * passo, largo, righe * passo);
            if (!Hud.Posa(Hud.Posto.Comandi, ref r, -1, Screen.height * 0.4f)) return;
            float yc = r.y + passo * 0.5f;
            if (m_scegliSu != null) { RigaTasto(su, giu, m_scegliSu, x, yc, a); yc += passo; }
            if (m_scegli != null) { RigaTasto(t1, t2, m_scegli, x, yc, a); yc += passo; }
            RigaTasto(conferma, null, m_invito, x, yc, a);
            if (m_alzarsi) RigaTasto(esc, null, Smetti, x, yc + passo, a);
        }

        const float Corpo = 32f, AltoTasto = 36f;
        static float LargoRiga(string t1, string t2, string testo) =>
            Hud.LargaRiga(testo, Corpo * Hud.U) + (t1 != null ? Hud.LargaTasto(t1, AltoTasto * Hud.U) + 14f * Hud.U : 0f) + (t2 != null ? Hud.LargaTasto(t2, AltoTasto * Hud.U) + 6f * Hud.U : 0f);

        static void RigaTasto(string t1, string t2, string testo, float destra, float yc, float a)
        {
            float u = Hud.U, x = destra - LargoRiga(t1, t2, testo);
            if (t1 != null) x += Hud.Tasto(t1, x, yc, AltoTasto * u, a) + (t2 != null ? 6f : 14f) * u;
            if (t2 != null) x += Hud.Tasto(t2, x, yc, AltoTasto * u, a) + 14f * u;
            Hud.Riga(testo, x, yc + Corpo * 0.36f * u, Corpo * u, new Color(1f, 1f, 1f, a));
        }

        protected void Buio()
        {
            GUI.color = new Color(0f, 0f, 0f, Mathf.Clamp01(m_nero));
            GUI.DrawTexture(new Rect(0f, 0f, Screen.width, Screen.height), Texture2D.whiteTexture);
            GUI.color = Color.white;
        }
    }
}
