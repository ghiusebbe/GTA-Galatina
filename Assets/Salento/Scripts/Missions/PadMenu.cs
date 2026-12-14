using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Pulsanti dei pannelli in OnGUI usabili anche col pad, come i menu di GTA: un pulsante è illuminato di giallo,
    /// croce o levetta sinistra spostano la luce sul pulsante più vicino in quella direzione, A (croce sui PlayStation)
    /// lo preme. B/cerchio resta "indietro" come Esc, gestito da ogni pannello. Col mouse non cambia niente: la luce
    /// compare solo mentre si usa il pad.
    ///
    /// Uso: all'inizio del pannello PadMenu.Inizio(chiave), poi PadMenu.Pulsante(...) al posto di GUILayout.Button,
    /// alla fine PadMenu.Fine(). La chiave cambia quando cambia il pannello (la luce torna sul primo pulsante).
    ///
    /// Il pulsante scelto col pad "scatta" nel passaggio Repaint, dopo essere stato disegnato; subito dopo il pannello
    /// si interrompe per quel fotogramma (GUIUtility.ExitGUI) e si ridisegna pulito nel successivo, così il resto della
    /// pagina non viene disegnato con lo stato già cambiato da un'impaginazione vecchia.
    /// </summary>
    public static class PadMenu
    {
        static object s_chiave;
        static int s_sel, s_indice, s_totale;
        static bool s_conferma, s_scattato, s_scorri;
        static int s_frameInput = -1;
        static readonly List<Rect> s_rect = new List<Rect>();      // posizione sullo schermo di ogni pulsante (ultimo Repaint)
        static readonly List<Rect> s_rectNuovi = new List<Rect>();

        static readonly Color Giallo = new Color(1f, 0.82f, 0.25f);

        /// <summary>Si sta usando il pad: la luce sui pulsanti si vede.</summary>
        public static bool Attivo => Comandi.UsaPad;

        public static void Inizio(object chiave)
        {
            if (!Equals(chiave, s_chiave))
            {
                s_chiave = chiave;
                s_sel = 0;
                s_rect.Clear();
                s_conferma = false;
            }
            s_indice = 0;
            s_scattato = false;
            var e = Event.current;
            if (e.type == EventType.Repaint) s_rectNuovi.Clear();
            // l'input si legge una volta per fotogramma, prima dell'impaginazione: così Layout e Repaint vedono la stessa scelta
            if (e.type == EventType.Layout && s_frameInput != Time.frameCount)
            {
                s_frameInput = Time.frameCount;
                if (Attivo)
                {
                    var passo = Comandi.PassoMenu();
                    if (passo != Vector2Int.zero) { Sposta(passo); s_scorri = true; }
                    if (Comandi.Giu(KeyCode.Return)) s_conferma = true;
                }
                else s_conferma = false;
            }
        }

        public static void Fine()
        {
            var e = Event.current;
            if (e.type != EventType.Repaint) return;
            s_totale = s_indice;
            s_rect.Clear();
            s_rect.AddRange(s_rectNuovi);
            if (s_totale > 0 && s_sel >= s_totale) s_sel = s_totale - 1;
            if (s_totale == 0) s_conferma = false;
        }

        public static bool Pulsante(string testo, GUIStyle stile, params GUILayoutOption[] opzioni) =>
            Disegna(testo, stile, opzioni);

        public static bool Pulsante(string testo, params GUILayoutOption[] opzioni) =>
            Disegna(testo, GUI.skin.button, opzioni);

        static bool Disegna(string testo, GUIStyle stile, GUILayoutOption[] opzioni)
        {
            // un pulsante è già scattato in questo passaggio: il resto non si disegna (vedi sopra)
            if (s_scattato) GUIUtility.ExitGUI();

            int i = s_indice++;
            bool scelto = Attivo && i == s_sel && GUI.enabled;
            var bg = GUI.backgroundColor;
            if (scelto) GUI.backgroundColor = Giallo;
            bool premuto = GUILayout.Button(scelto ? "▶ " + testo : testo, stile, opzioni);
            GUI.backgroundColor = bg;

            var e = Event.current;
            if (e.type == EventType.Repaint)
            {
                var r = GUILayoutUtility.GetLastRect();
                var p = GUIUtility.GUIToScreenPoint(r.position);
                s_rectNuovi.Add(new Rect(p, r.size));
                if (scelto && s_scorri)
                {
                    s_scorri = false;
                    GUI.ScrollTo(r);   // nei pannelli con la barra di scorrimento il pulsante scelto resta in vista
                }
                if (scelto && s_conferma)
                {
                    s_conferma = false;
                    s_scattato = true;
                    SalentoAudio.PlayUi("hit");
                    return true;
                }
            }
            if (i == s_sel && !GUI.enabled && s_conferma && e.type == EventType.Repaint) s_conferma = false;   // pulsante spento: niente
            return premuto;
        }

        /// <summary>Sposta la luce sul pulsante più vicino nella direzione data (sulla stessa riga per destra/sinistra).</summary>
        static void Sposta(Vector2Int passo)
        {
            int n = s_rect.Count;
            if (n == 0) return;
            if (s_sel >= n) s_sel = n - 1;
            var da = s_rect[s_sel].center;
            int migliore = -1;
            float punti = float.MaxValue;
            for (int i = 0; i < n; i++)
            {
                if (i == s_sel) continue;
                var d = s_rect[i].center - da;
                float avanti = passo.x != 0 ? d.x * passo.x : d.y * passo.y;     // quanto è nella direzione giusta
                float lato = passo.x != 0 ? Mathf.Abs(d.y) : Mathf.Abs(d.x);
                if (avanti < 4f) continue;
                if (passo.x != 0 && lato > s_rect[s_sel].height) continue;       // destra/sinistra: solo sulla stessa riga
                float p = avanti + lato * (passo.x != 0 ? 4f : 0.35f);
                if (p < punti) { punti = p; migliore = i; }
            }
            if (migliore >= 0) s_sel = migliore;
            else if (passo.y != 0) s_sel = passo.y > 0 ? 0 : n - 1;            // in fondo si riparte dall'altra parte
        }
    }
}
