using System.Collections.Generic;
using UnityEngine;
using Salento.Missions;

namespace Salento.Core
{
    /// <summary>
    /// Comandi a tocco, per il telefono: una leva che nasce dove si posa il pollice sinistro, la visuale che si trascina
    /// col destro, e pulsanti tondi che cambiano secondo quello che si sta facendo (a piedi, in auto, in barca, sul jet).
    ///
    /// Il resto del gioco non sa niente del tocco: chiede a <see cref="Comandi"/> come sempre. Un pulsante sullo schermo
    /// "preme" un tasto (F, Spazio...) e Comandi lo vede come quello vero; leva, gas, sparo e mira hanno la loro voce qui.
    /// Chi disegna un invito con un tasto ("F Sali su...") lo dichiara con <see cref="Zona"/> e l'invito si può toccare.
    ///
    /// Più dita insieme: Unity dà ai menu (IMGUI, Input.mousePosition) solo il primo dito, quindi tutto quello che si
    /// tocca mentre si gioca passa da qui. Nei menu a tutto schermo si usa un dito solo e vale il clic di sempre.
    /// Le misure sono in millimetri veri (da Screen.dpi), non in parti dello schermo: un pollice è grande uguale su tutti i telefoni.
    /// Sul PC, con "Prova il livello Cellulare", il dito è il mouse: serve a guardare la disposizione, non a giocarci bene.
    /// </summary>
    [DefaultExecutionOrder(-900)]      // prima di chi legge i comandi in Update
    public class Tocco : MonoBehaviour
    {
        /// <summary>Si gioca col tocco: sul telefono, o nella prova del livello Cellulare sul PC.</summary>
        public static bool Attivo => Cellulare.Attivo;
        /// <summary>I pulsanti si vedono: non quando si sta usando un pad collegato al telefono.</summary>
        public static bool Mostra => Attivo && !Comandi.UsaPad;

        // le caselle di Hud/tocco.png, nell'ordine di Tools/genera_tocco.py
        enum Icona
        {
            Disco, Anello, Pomello, Spara, Pugno, Mira, Salta, Corri, Giu, Sali, Scendi, Gas, Freno, FrenoAMano, Clacson, Visuale, Radio, Telefono, Pausa,
            Tocca, Avanti, Paracadute, Chiudi, Mappa
        }
        const int Colonne = 8, Righe = 3;

        enum Cosa { Tasto, Fuoco, Mira, Corri, Gas, Freno }
        enum Ruolo { Libera, Pulsante, Zona, Leva, Visuale, Menu }
        enum Modo { Fermo, Piedi, Auto, Barca, Jet, Scena }

        struct Pulsante
        {
            public Vector2 centro; public float raggio; public Icona icona; public Cosa cosa; public KeyCode tasto; public bool acceso;
        }

        class Presa
        {
            public int dito; public Ruolo ruolo; public int pulsante; public KeyCode tasto; public Cosa cosa;
            public Vector2 inizio, qui, passo; public int visto, nato;
        }

        struct Invito { public Rect r; public KeyCode tasto; }

        static readonly List<Pulsante> s_pulsanti = new List<Pulsante>(16);
        static readonly Presa[] s_prese = { new Presa(), new Presa(), new Presa(), new Presa(), new Presa(), new Presa() };
        static List<Invito> s_zone = new List<Invito>(8), s_zoneOra = new List<Invito>(8);
        static readonly List<KeyCode> s_tenuti = new List<KeyCode>(8), s_premuti = new List<KeyCode>(8);
        static Modo s_modo;
        static Vector2 s_leva, s_sguardo;
        static float s_pedali, s_levaFerma;
        static bool s_fuoco, s_mira, s_corri, s_mezzo;
        static int s_invitoSali = -10;      // il fotogramma dell'ultimo invito a salire
        static bool s_cambiati;             // i pulsanti di questo fotogramma non sono quelli di prima
        static Rect s_destra;

        // ------------------------------------------------------------------ quello che legge Comandi

        /// <summary>La leva, da -1 a 1: x a destra, y avanti. Su un mezzo solo lo sterzo (gas e freno sono pulsanti; sul jet è la cloche intera).</summary>
        public static Vector2 Passo => !s_mezzo || s_modo == Modo.Jet ? s_leva : new Vector2(s_leva.x, 0f);
        /// <summary>Gas meno freno, da -1 a 1.</summary>
        public static float Pedali => s_pedali;
        /// <summary>Di quanti gradi ha girato la visuale il dito in questo fotogramma: x a destra, y in su.</summary>
        public static Vector2 Sguardo => s_sguardo;
        /// <summary>Il pulsante dello sparo è giù (a piedi, dal finestrino, il cannone del jet).</summary>
        public static bool Fuoco => s_fuoco;
        /// <summary>A piedi la mira si accende e si spegne con un tocco: tenerla premuta vorrebbe un terzo pollice.</summary>
        public static bool Mira => s_mira;

        /// <summary>C'è un dito giù su un pulsante o su un invito: quel tocco è già servito, i menu non lo contino come clic
        /// (un invito che apre un menu, se no, premerebbe anche la voce che gli compare sotto).</summary>
        public static bool Preso
        {
            get
            {
                for (int i = 0; i < s_prese.Length; i++) if (s_prese[i].ruolo == Ruolo.Pulsante || s_prese[i].ruolo == Ruolo.Zona) return true;
                return false;
            }
        }

        /// <summary>Un pulsante sullo schermo, o un invito toccato, tiene giù questo tasto.</summary>
        public static bool Tenuto(KeyCode tasto) => s_tenuti.Count > 0 && s_tenuti.Contains(tasto);
        /// <summary>Lo ha premuto in questo fotogramma.</summary>
        public static bool Giu(KeyCode tasto) => s_premuti.Count > 0 && s_premuti.Contains(tasto);

        /// <summary>Come si chiama il comando per chi gioca col tocco, nelle frasi ("premi il pulsante").</summary>
        public static string Nome(KeyCode tasto) => "il pulsante";

        /// <summary>
        /// Dichiara un invito disegnato sullo schermo (il rettangolo di tasto e frase insieme): dal prossimo fotogramma un dito
        /// che ci si posa preme quel tasto. Da chiamare ogni volta che lo si disegna, nel passaggio di Repaint.
        /// Solo per quello che un clic non fa già: se no l'azione parte due volte.
        /// </summary>
        public static void Zona(Rect r, KeyCode tasto)
        {
            if (!Attivo || tasto == KeyCode.None || Event.current == null || Event.current.type != EventType.Repaint) return;
            float aria = 2f * Mm;           // un invito è una riga di testo: attorno si prende un po' di più
            s_zone.Add(new Invito { r = new Rect(r.x - aria, r.y - aria, r.width + 2f * aria, r.height + 2f * aria), tasto = tasto });
        }

        /// <summary>
        /// Dichiara un pezzo di schermo che si tocca mentre si gioca (lo schermo del telefono, la ruota): un dito che ci si posa
        /// non muove la leva e non gira la visuale. Chi lo dichiara legge poi <see cref="Toccato"/> e <see cref="Trascinato"/>.
        /// Come <see cref="Zona"/>: a ogni Repaint, vale dal fotogramma dopo.
        /// </summary>
        public static void Mio(Rect r)
        {
            if (!Attivo || Event.current == null || Event.current.type != EventType.Repaint) return;
            s_zone.Add(new Invito { r = r, tasto = KeyCode.None });
        }

        /// <summary>Di quanti pixel si è mosso in questo fotogramma un dito partito da dentro r (y in giù, come i rettangoli della HUD).</summary>
        public static Vector2 Trascinato(Rect r)
        {
            var d = Vector2.zero;
            if (!Attivo) return d;
            for (int i = 0; i < s_prese.Length; i++)
                if (s_prese[i].ruolo != Ruolo.Libera && s_prese[i].visto == Time.frameCount && r.Contains(s_prese[i].inizio)) d += s_prese[i].passo;
            return d;
        }

        /// <summary>Hud.Invito sta invitando a premere questo tasto. Per F (salire) compare il pulsante sotto il pollice destro:
        /// l'invito sta in mezzo allo schermo, dove i pollici non arrivano.</summary>
        public static void Invitato(KeyCode tasto)
        {
            if (tasto == KeyCode.F) s_invitoSali = Time.frameCount;
        }

        /// <summary>In questo fotogramma un dito si è posato dentro r (per quello che si tocca mentre si gioca: lì il clic di IMGUI è del primo dito e basta).</summary>
        public static bool Toccato(Rect r)
        {
            if (!Attivo) return false;
            for (int i = 0; i < s_prese.Length; i++)
                if (s_prese[i].ruolo != Ruolo.Libera && s_prese[i].visto == Time.frameCount && s_prese[i].nato == Time.frameCount && r.Contains(s_prese[i].inizio)) return true;
            return false;
        }

        // ------------------------------------------------------------------ misure

        /// <summary>Pixel per millimetro. Senza una misura vera (PC, telefoni che non la dicono) si fa conto che lo schermo sia alto 68 mm, un telefono da 6,5 pollici.</summary>
        public static float Mm
        {
            get
            {
                float alto = Screen.height / 68f;
                if (!Application.isMobilePlatform || Screen.dpi < 50f) return alto;
                // su un telefono piccolo i pulsanti non devono mangiarsi lo schermo
                return Mathf.Min(Screen.dpi / 25.4f, Screen.height / 55f);
            }
        }

        // i bordi dentro cui si può disegnare (tacca della fotocamera, angoli tondi), in coordinate dello schermo con y in giù
        static float Sinistra => Screen.safeArea.xMin;
        static float Destra => Screen.safeArea.xMax;
        static float Cima => Screen.height - Screen.safeArea.yMax;
        static float Fondo => Screen.height - Screen.safeArea.yMin;

        /// <summary>Quanto schermo prendono i pulsanti in basso a destra, contato dal bordo destro: chi disegna lì si mette prima.</summary>
        public static float LargoADestra => s_destra.width > 0f ? Screen.width - s_destra.xMin : 0f;
        /// <summary>Il rettangolo che tiene tutti i pulsanti in basso a destra (vuoto se non ce ne sono): le scritte in mezzo allo schermo si scostano (Hud.Mezzo).</summary>
        public static Rect Ingombro => s_destra;

        /// <summary>Dove sta il radar quando si gioca col tocco: in alto a sinistra e più piccolo, perché in basso c'è il pollice.</summary>
        public static void Radar(out Vector2 centro, out float lato)
        {
            float u = Hud.U;
            lato = 250f * u;
            centro = new Vector2(Sinistra + 140f * u, Cima + 140f * u);
        }

        // ------------------------------------------------------------------ ogni fotogramma

        void Update()
        {
            s_premuti.Clear();
            s_sguardo = Vector2.zero;
            // gli inviti disegnati nel fotogramma prima sono quelli che il dito vede adesso
            var scambio = s_zoneOra; s_zoneOra = s_zone; s_zone = scambio;
            s_zone.Clear();
            if (!Attivo) { Molla(); return; }

            Disponi();
            if (s_cambiati) Riprendi();
            Dita();

            // quello che le dita tengono giù adesso
            s_tenuti.Clear();
            s_fuoco = false;
            float gas = 0f, freno = 0f;
            bool leva = false;
            for (int i = 0; i < s_prese.Length; i++)
            {
                var p = s_prese[i];
                if (p.ruolo == Ruolo.Zona) Tieni(p.tasto);
                else if (p.ruolo == Ruolo.Leva) leva = true;
                else if (p.ruolo == Ruolo.Pulsante && p.pulsante < s_pulsanti.Count)
                {
                    var b = s_pulsanti[p.pulsante];
                    if (b.cosa == Cosa.Tasto) Tieni(b.tasto);
                    else if (b.cosa == Cosa.Fuoco) s_fuoco = true;
                    else if (b.cosa == Cosa.Gas) gas = 1f;
                    else if (b.cosa == Cosa.Freno) freno = 1f;
                }
            }
            s_pedali = gas - freno;
            if (!leva) s_leva = Vector2.zero;
            // la corsa si spegne da sola quando ci si ferma
            if (s_leva.sqrMagnitude > 0.01f) s_levaFerma = Time.unscaledTime;
            else if (Time.unscaledTime - s_levaFerma > 0.6f) s_corri = false;
            if (s_modo != Modo.Piedi) { s_mira = false; s_corri = false; }
            if (s_corri) Tieni(KeyCode.LeftShift);
        }

        static void Tieni(KeyCode tasto)
        {
            if (!s_tenuti.Contains(tasto)) s_tenuti.Add(tasto);
        }

        /// <summary>Tutto a riposo: nessun dito, nessun tasto.</summary>
        static void Molla()
        {
            for (int i = 0; i < s_prese.Length; i++) s_prese[i].ruolo = Ruolo.Libera;
            s_tenuti.Clear();
            s_leva = Vector2.zero;
            s_pedali = 0f;
            s_fuoco = s_mira = s_corri = false;
        }

        void OnDisable() => Molla();

        // ------------------------------------------------------------------ che pulsanti ci sono

        static Vector2 DaDestra(float mmDaDestra, float mmDalFondo, float sposta) => new Vector2(Destra - mmDaDestra * Mm - sposta, Fondo - mmDalFondo * Mm);

        static void Metti(Vector2 centro, float diametroMm, Icona icona, Cosa cosa, KeyCode tasto = KeyCode.None, bool acceso = false)
        {
            s_pulsanti.Add(new Pulsante { centro = centro, raggio = diametroMm * 0.5f * Mm, icona = icona, cosa = cosa, tasto = tasto, acceso = acceso });
        }

        static Rect Attorno(int da, int a)
        {
            if (a <= da) return default;
            float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue;
            for (int i = da; i < a; i++)
            {
                var b = s_pulsanti[i];
                x0 = Mathf.Min(x0, b.centro.x - b.raggio); y0 = Mathf.Min(y0, b.centro.y - b.raggio);
                x1 = Mathf.Max(x1, b.centro.x + b.raggio); y1 = Mathf.Max(y1, b.centro.y + b.raggio);
            }
            return Rect.MinMaxRect(x0, y0, x1, y1);
        }

        /// <summary>
        /// I pulsanti sono cambiati con un dito giù (si apre la ruota, compare "sali", si sale in auto). Chi tiene un pulsante che c'è ancora
        /// lo tiene, anche se si è spostato: il gas non si molla perché l'altro pollice ha aperto la radio. Un tasto il cui pulsante è
        /// sparito resta giù finché il dito non si alza (la ruota della radio si sceglie scorrendo dal suo pulsante). Il resto si lascia.
        /// </summary>
        static void Riprendi()
        {
            s_cambiati = false;
            for (int i = 0; i < s_prese.Length; i++)
            {
                var p = s_prese[i];
                if (p.ruolo != Ruolo.Pulsante) continue;
                int dove = -1;
                for (int k = 0; k < s_pulsanti.Count && dove < 0; k++) if (s_pulsanti[k].cosa == p.cosa && s_pulsanti[k].tasto == p.tasto) dove = k;
                if (dove >= 0) p.pulsante = dove;
                else p.ruolo = p.cosa == Cosa.Tasto && p.tasto != KeyCode.None ? Ruolo.Zona : Ruolo.Menu;
            }
        }

        /// <summary>Decide il modo e mette in fila i pulsanti di questo fotogramma. Un dito già posato su un pulsante lo tiene per posizione nell'elenco:
        /// se l'elenco cambia ci pensa <see cref="Riprendi"/>.</summary>
        static void Disponi()
        {
            var io = Ped.Instance;
            Modo modo;
            if (io == null || io.IsDead || PlayerController.Seduto || SalentoGame.InArresto) modo = Modo.Fermo;
            else if (PlayerController.CutsceneActive) modo = Modo.Scena;
            else if (PlayerController.UiOpen) modo = Modo.Fermo;
            else if (io.IsInPlane) modo = Modo.Jet;
            else if (io.IsInBoat) modo = Modo.Barca;
            else if (io.IsInVehicle) modo = Modo.Auto;
            else modo = Modo.Piedi;

            bool mani = !PlayerController.RuotaAperta && !PlayerController.TelefonoAperto;       // se no niente spari, salti, corsa
            bool arma = io != null && Weapons.IsFirearm(io.Weapon);
            bool finestrino = modo == Modo.Auto && Weapons.CanDriveBy(io.Weapon) && !io.CurrentVehicle.ShowsDriver;
            bool sali = Time.frameCount - s_invitoSali <= 1;
            int firma = (int)modo | (mani ? 8 : 0) | (arma ? 16 : 0) | (finestrino ? 32 : 0) | (sali ? 64 : 0) | (io != null && io.IsSwimming ? 128 : 0)
                | (modo == Modo.Jet && !io.CurrentPlane.ATerra ? 256 : 0) | (PlayerController.TelefonoAperto ? 512 : 0);
            if (firma != s_firma || modo != s_modo)
            {
                s_cambiati = true;
                if (modo != s_modo) { s_leva = Vector2.zero; for (int i = 0; i < s_prese.Length; i++) if (s_prese[i].ruolo == Ruolo.Leva || s_prese[i].ruolo == Ruolo.Visuale) s_prese[i].ruolo = Ruolo.Menu; }
            }
            s_firma = firma;
            s_modo = modo;
            s_mezzo = modo == Modo.Auto || modo == Modo.Barca || modo == Modo.Jet;

            s_pulsanti.Clear();
            s_destra = default;
            if (modo == Modo.Fermo) return;

            // --- in basso a destra, sotto il pollice destro. Col telefono in mano (sta lì) restano gas e freno, più in là
            float sposta = PlayerController.TelefonoAperto ? 400f * Hud.U : 0f;
            if (modo == Modo.Scena)
                Metti(DaDestra(15f, 13f, 0f), 12f, Icona.Avanti, Cosa.Tasto, KeyCode.Return);
            else if (modo == Modo.Piedi)
            {
                if (mani)
                {
                    bool nuota = io.IsSwimming;
                    if (!nuota) Metti(DaDestra(17f, 19f, 0f), 15f, arma ? Icona.Spara : Icona.Pugno, Cosa.Fuoco);
                    Metti(DaDestra(36f, 12f, 0f), 12f, Icona.Salta, Cosa.Tasto, KeyCode.Space);
                    Metti(DaDestra(34f, 29f, 0f), 12f, Icona.Corri, Cosa.Corri, KeyCode.None, s_corri);
                    if (arma && !nuota) Metti(DaDestra(14f, 39f, 0f), 12f, Icona.Mira, Cosa.Mira, KeyCode.None, s_mira);
                    if (!nuota) Metti(DaDestra(51f, 11f, 0f), 10f, Icona.Giu, Cosa.Tasto, KeyCode.C, io.IsCrouching);
                }
                if (sali && !PlayerController.TelefonoAperto) Metti(DaDestra(50f, 26f, 0f), 11f, Icona.Sali, Cosa.Tasto, KeyCode.F);
            }
            else
            {
                Metti(DaDestra(17f, 19f, sposta), 15f, Icona.Gas, Cosa.Gas);
                Metti(DaDestra(37f, 13f, sposta), 13f, Icona.Freno, Cosa.Freno);
                if (mani)
                {
                    bool inVolo = modo == Modo.Jet && !io.CurrentPlane.ATerra;
                    Metti(DaDestra(34f, 31f, 0f), 10f, inVolo ? Icona.Paracadute : Icona.Scendi, Cosa.Tasto, KeyCode.F);
                    if (modo == Modo.Auto)
                    {
                        Metti(DaDestra(14f, 39f, 0f), 11f, Icona.FrenoAMano, Cosa.Tasto, KeyCode.Space);
                        Metti(DaDestra(52f, 25f, 0f), 10f, Icona.Clacson, Cosa.Tasto, KeyCode.H);
                        if (finestrino) Metti(DaDestra(33f, 47f, 0f), 11f, Icona.Spara, Cosa.Fuoco);
                    }
                    else if (modo == Modo.Jet) Metti(DaDestra(14f, 39f, 0f), 12f, Icona.Spara, Cosa.Fuoco);
                }
            }
            int n = s_pulsanti.Count;
            s_destra = Attorno(0, n);
            if (modo == Modo.Scena) return;

            // --- in alto, accanto al radar: pausa e telefono
            Radar(out Vector2 c, out float lato);
            float d = 9f, passo = (d + 1.5f) * Mm, x = c.x + lato * 0.5f + 1f * Mm + d * 0.5f * Mm, y = Cima + (1.5f + d * 0.5f) * Mm;
            Metti(new Vector2(x, y), d, Icona.Pausa, Cosa.Tasto, KeyCode.Pause);
            if (modo != Modo.Jet) Metti(new Vector2(x + passo, y), d, Icona.Telefono, Cosa.Tasto, KeyCode.T, PlayerController.TelefonoAperto);

            // --- sotto il radar, sul bordo: radio e visuale, solo su un mezzo
            if (s_mezzo && mani)
            {
                float xl = Sinistra + (2f + d * 0.5f) * Mm, yl = c.y + lato * 0.5f + (1.5f + d * 0.5f) * Mm;
                Metti(new Vector2(xl, yl), d, Icona.Visuale, Cosa.Tasto, KeyCode.V);
                if (modo != Modo.Jet) Metti(new Vector2(xl + passo, yl), d, Icona.Radio, Cosa.Tasto, KeyCode.R);
            }
        }
        static int s_firma = -1;

        // ------------------------------------------------------------------ le dita

        static Presa Di(int dito)
        {
            for (int i = 0; i < s_prese.Length; i++) if (s_prese[i].ruolo != Ruolo.Libera && s_prese[i].dito == dito) return s_prese[i];
            return null;
        }

        static void Dita()
        {
            int quante = Input.touchCount;
            if (quante > 0)
            {
                for (int i = 0; i < quante; i++)
                {
                    var t = Input.GetTouch(i);
                    var qui = new Vector2(t.position.x, Screen.height - t.position.y);
                    if (t.phase == TouchPhase.Began) Posa(t.fingerId, qui);
                    else if (t.phase == TouchPhase.Ended || t.phase == TouchPhase.Canceled) { var p = Di(t.fingerId); if (p != null) p.ruolo = Ruolo.Libera; }
                    else Muovi(t.fingerId, qui);
                }
            }
            else if (!Application.isMobilePlatform)
            {
                // prova sul PC: il tasto sinistro del mouse è un dito
                var qui = new Vector2(Input.mousePosition.x, Screen.height - Input.mousePosition.y);
                if (Input.GetMouseButtonDown(0)) Posa(0, qui);
                else if (Input.GetMouseButton(0)) Muovi(0, qui);
            }
            // un dito sparito senza dirlo (la finestra ha perso il fuoco) non resta giù per sempre
            for (int i = 0; i < s_prese.Length; i++) if (s_prese[i].ruolo != Ruolo.Libera && s_prese[i].visto != Time.frameCount) s_prese[i].ruolo = Ruolo.Libera;
        }

        static void Posa(int dito, Vector2 qui)
        {
            Presa p = Di(dito);
            for (int i = 0; i < s_prese.Length && p == null; i++) if (s_prese[i].ruolo == Ruolo.Libera) p = s_prese[i];
            if (p == null) return;
            p.dito = dito; p.inizio = p.qui = qui; p.passo = Vector2.zero; p.visto = p.nato = Time.frameCount; p.ruolo = Ruolo.Menu;

            // 1. un pulsante: vale anche un po' fuori dal bordo, e fra due vicini vince il centro più vicino
            int scelto = -1;
            float meglio = float.MaxValue;
            for (int i = 0; i < s_pulsanti.Count; i++)
            {
                float lontano = (qui - s_pulsanti[i].centro).magnitude - s_pulsanti[i].raggio;
                if (lontano < 1.2f * Mm && lontano < meglio) { meglio = lontano; scelto = i; }
            }
            if (scelto >= 0)
            {
                p.ruolo = Ruolo.Pulsante; p.pulsante = scelto;
                var b = s_pulsanti[scelto];
                p.cosa = b.cosa; p.tasto = b.tasto;
                if (b.cosa == Cosa.Tasto) s_premuti.Add(b.tasto);
                else if (b.cosa == Cosa.Mira) s_mira = !s_mira;
                else if (b.cosa == Cosa.Corri) { s_corri = !s_corri; s_levaFerma = Time.unscaledTime; }
                return;
            }
            // 2. un invito disegnato da qualcun altro. Le righe vicine si accavallano (ognuna prende un po' d'aria attorno): vince quella
            //    col centro più vicino al dito, contando soprattutto l'altezza perché di solito stanno una sotto l'altra.
            //    Una zona piccola disegnata dentro una grande (una scritta sopra un pannello) vince sempre lei
            int zona = -1, mia = -1;
            float distMeglio = 0f;
            for (int i = s_zoneOra.Count - 1; i >= 0; i--)
            {
                Rect r = s_zoneOra[i].r;
                if (!r.Contains(qui)) continue;
                if (s_zoneOra[i].tasto == KeyCode.None) { if (mia < 0) mia = i; continue; }
                float dist = Mathf.Abs(qui.y - r.center.y) / Mathf.Max(1f, r.height) + 0.25f * Mathf.Abs(qui.x - r.center.x) / Mathf.Max(1f, r.width);
                bool vince = zona < 0 || Dentro(r, s_zoneOra[zona].r) || (!Dentro(s_zoneOra[zona].r, r) && dist < distMeglio);
                if (vince) { zona = i; distMeglio = dist; }
            }
            if (mia > zona) return;        // un pezzo che si tocca da sé (Mio), disegnato sopra: resta Ruolo.Menu
            if (zona >= 0)
            {
                p.ruolo = Ruolo.Zona; p.tasto = s_zoneOra[zona].tasto;
                s_premuti.Add(p.tasto);
                return;
            }
            // 3. la leva a sinistra in basso, la visuale dappertutto altrove. Nei menu e nelle scene niente: lì vale il clic
            if (s_modo == Modo.Fermo || s_modo == Modo.Scena) return;
            bool cè = false;
            for (int i = 0; i < s_prese.Length; i++) cè |= s_prese[i].ruolo == Ruolo.Leva;
            if (!cè && qui.x < Screen.width * 0.42f && qui.y > Screen.height * 0.32f) { p.ruolo = Ruolo.Leva; s_leva = Vector2.zero; }
            else p.ruolo = Ruolo.Visuale;
        }

        /// <summary>'piccola' sta tutta dentro 'grande' (con un filo di tolleranza) ed è davvero più piccola.</summary>
        static bool Dentro(Rect piccola, Rect grande)
        {
            const float filo = 2f;
            return piccola.width * piccola.height < grande.width * grande.height * 0.9f
                && piccola.xMin >= grande.xMin - filo && piccola.xMax <= grande.xMax + filo && piccola.yMin >= grande.yMin - filo && piccola.yMax <= grande.yMax + filo;
        }

        const float LevaMm = 9f;            // quanto si sposta il pollice per andare a fondo corsa
        const float GradiPerSchermo = 200f; // un dito da un bordo all'altro gira la visuale di tanto

        static void Muovi(int dito, Vector2 qui)
        {
            var p = Di(dito);
            if (p == null) return;
            Vector2 prima = p.qui;
            p.qui = qui; p.passo = qui - prima; p.visto = Time.frameCount;
            if (p.ruolo == Ruolo.Leva)
            {
                float corsa = LevaMm * Mm;
                Vector2 v = qui - p.inizio;
                float lungo = v.magnitude;
                // oltre il fondo corsa la base segue il pollice: per tornare indietro basta un piccolo gesto
                if (lungo > corsa) { p.inizio += v * ((lungo - corsa) / lungo); v = qui - p.inizio; lungo = corsa; }
                const float morta = 0.18f;
                float quanto = Mathf.Clamp01((lungo / corsa - morta) / (1f - morta));
                s_leva = lungo > 0.001f ? new Vector2(v.x, -v.y) / lungo * quanto : Vector2.zero;
            }
            else if (p.ruolo == Ruolo.Visuale)
            {
                Vector2 d = (qui - prima) * (GradiPerSchermo / Mathf.Max(1, Screen.width));
                s_sguardo += new Vector2(d.x, -d.y);
            }
        }

        // ------------------------------------------------------------------ disegno

        void OnGUI()
        {
            if (!Hud.Adesso || !Mostra) return;
            GUI.depth = -50;
            if (s_pulsanti.Count == 0) return;
            var foglio = Hud.Immagine("tocco");
            if (foglio == null) return;

            for (int i = 0; i < s_pulsanti.Count; i++)
            {
                var b = s_pulsanti[i];
                bool giu = false;
                for (int k = 0; k < s_prese.Length; k++) giu |= s_prese[k].ruolo == Ruolo.Pulsante && s_prese[k].pulsante == i;
                var r = new Rect(b.centro.x - b.raggio, b.centro.y - b.raggio, 2f * b.raggio, 2f * b.raggio);
                // ognuno tiene il suo posto: scritte e inviti della HUD gli girano attorno invece di finirci sotto
                if (i <= Hud.Posto.Tasto11 - Hud.Posto.Tasto0) Hud.Occupa(Hud.Posto.Tasto0 + i, r);
                Casella(foglio, r, Icona.Disco, b.acceso ? new Color(0.86f, 0.55f, 0.16f, 0.62f) : giu ? new Color(1f, 1f, 1f, 0.34f) : new Color(0.05f, 0.04f, 0.03f, 0.42f));
                Casella(foglio, r, Icona.Anello, new Color(1f, 0.96f, 0.88f, giu || b.acceso ? 0.95f : 0.6f));
                Casella(foglio, r, b.icona, new Color(1f, 0.97f, 0.9f, giu || b.acceso ? 1f : 0.85f));
            }

            // la leva: dove sta il pollice, o appena accennata dove di solito si posa
            if (s_modo == Modo.Scena) { GUI.color = Color.white; return; }
            float corsa = LevaMm * Mm;
            Vector2 centro = new Vector2(Sinistra + 24f * Mm, Fondo - 22f * Mm), pomello = centro;
            float forza = 0.3f;
            for (int i = 0; i < s_prese.Length; i++)
            {
                if (s_prese[i].ruolo != Ruolo.Leva) continue;
                centro = s_prese[i].inizio;
                pomello = centro + Vector2.ClampMagnitude(s_prese[i].qui - centro, corsa);
                forza = 1f;
            }
            float lato = 2f * corsa * 1.45f;
            Casella(foglio, new Rect(centro.x - lato * 0.5f, centro.y - lato * 0.5f, lato, lato), Icona.Disco, new Color(0.05f, 0.04f, 0.03f, 0.3f * forza));
            Casella(foglio, new Rect(centro.x - lato * 0.5f, centro.y - lato * 0.5f, lato, lato), Icona.Anello, new Color(1f, 0.96f, 0.88f, 0.55f * forza));
            float lp = corsa * 1.5f;
            Casella(foglio, new Rect(pomello.x - lp * 0.5f, pomello.y - lp * 0.5f, lp, lp), Icona.Pomello, new Color(1f, 0.96f, 0.88f, 0.6f * forza));
            GUI.color = Color.white;
        }

        static void Casella(Texture2D foglio, Rect dove, Icona quale, Color colore)
        {
            int i = (int)quale;
            GUI.color = colore;
            GUI.DrawTextureWithTexCoords(dove, foglio, new Rect(i % Colonne / (float)Colonne, 1f - (i / Colonne + 1) / (float)Righe, 1f / Colonne, 1f / Righe));
        }

        /// <summary>Il simbolo "tocca qui" al posto del tasto, negli inviti: lo disegna Hud.Tasto quando si gioca col tocco.</summary>
        public static void SimboloTocca(Rect dove, float alfa)
        {
            var foglio = Hud.Immagine("tocco");
            if (foglio == null) return;
            Casella(foglio, dove, Icona.Disco, new Color(0.05f, 0.04f, 0.03f, 0.55f * alfa));
            Casella(foglio, dove, Icona.Anello, new Color(1f, 0.96f, 0.88f, 0.8f * alfa));
            Casella(foglio, dove, Icona.Tocca, new Color(1f, 0.97f, 0.9f, alfa));
            GUI.color = Color.white;
        }
    }
}
