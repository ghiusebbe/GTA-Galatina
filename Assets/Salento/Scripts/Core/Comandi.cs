using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Tastiera e gamepad insieme: ogni tasto del gioco ha il suo pulsante sul pad, in un posto solo.
    /// Il codice chiede "è premuto F?" e qui F vale anche Y del pad.
    ///
    /// Pad (disposizione Xbox su Windows):
    ///   levetta sinistra  muoversi / sterzo            levetta destra   telecamera
    ///   RT                gas (auto) / sparo (a piedi)  LT               freno e retro (auto) / mira (a piedi)
    ///   A                 corsa (tenuto) / freno a mano / conferma       B   accovacciarsi / guardare indietro / indietro
    ///   X                 salto / freno a mano / salta la battuta        Y   salire e scendere
    ///   LB                arma successiva, tenuto la ruota delle armi / zoom indietro (mappa)        RB  zoom avanti (mappa)
    ///   X o A             cannone (jet)
    ///   croce su          azione vicina (missione, negozio, lavoro)      croce destra  radio (tenuta: la ruota)      croce giù  clacson
    ///   croce sinistra    telefono (aperto: la croce sceglie sullo schermo, A apre, B torna indietro)
    ///   Start             pausa (da lì anche il diario)                  Back  mappa grande (A: segnaposto al centro)
    ///   levetta destra premuta   cambia visuale in auto
    /// Sul telefono leva, visuale e pulsanti sono sullo schermo (<see cref="Tocco"/>) e arrivano qui come tasti veri.
    /// I pad PlayStation hanno assi e pulsanti in un altro ordine: stessi posti (A = croce, B = cerchio, X = quadrato,
    /// Y = triangolo, Back = Share, Start = Options), tradotti da <see cref="PlayStation"/>.
    /// Gli assi "Pad ..." (Xbox) e "PS ..." stanno in ProjectSettings/InputManager.asset.
    /// </summary>
    public static class Comandi
    {
        const float Soglia = 0.45f;
        static int s_frame = -1;
        static bool s_su, s_giu, s_dx, s_sx, s_suPrima, s_giuPrima, s_dxPrima, s_sxPrima;

        static float Asse(string nome)
        {
            // senza gli assi in InputManager (progetto vecchio) il gioco va lo stesso, solo senza pad
            try { return Input.GetAxisRaw(nome); } catch (System.ArgumentException) { return 0f; }
        }

        static bool s_ps;
        static float s_prossimoNome;
        /// <summary>Il pad collegato è di tipo PlayStation. Riletto ogni secondo: si può collegare a gioco aperto.</summary>
        // ponytail: si guarda il nome del primo pad collegato; con due pad di tipo diverso vale solo lui
        public static bool PlayStation
        {
            get
            {
                if (Time.unscaledTime < s_prossimoNome) return s_ps;
                s_prossimoNome = Time.unscaledTime + 1f;
                s_ps = false;
                foreach (var nome in Input.GetJoystickNames())
                {
                    if (string.IsNullOrEmpty(nome)) continue;   // posto di un pad staccato
                    s_ps = NomePlayStation(nome);
                    break;
                }
                return s_ps;
            }
        }

        /// <summary>"Wireless Controller" e basta è il nome del DualShock 4 vero.</summary>
        public static bool NomePlayStation(string nome)
        {
            string n = nome.Trim().ToLowerInvariant();
            return n == "wireless controller" || n.Contains("ps4") || n.Contains("ps5") || n.Contains("playstation")
                || n.Contains("dualshock") || n.Contains("dualsense");
        }

        static float AssePad(string asse) => Asse((PlayStation ? "PS " : "Pad ") + asse);

        /// <summary>Grilletto da 0 a 1. Sui PlayStation l'asse va da -1 (a riposo) a 1, e Unity dà 0 finché non si
        /// muove: si legge solo mentre il suo pulsante risulta premuto, se no sembrerebbe premuto a metà.</summary>
        static float Grilletto(string asse, KeyCode pulsantePs)
        {
            if (!PlayStation) return Mathf.Clamp01(Asse("Pad " + asse));
            return Input.GetKey(pulsantePs) ? Mathf.Clamp01((Asse("PS " + asse) + 1f) * 0.5f) : 0f;
        }

        /// <summary>Levetta destra: x verso destra, y verso l'alto.</summary>
        public static Vector2 Visuale => new Vector2(AssePad("RX"), -AssePad("RY"));
        public static float Gas => Grilletto("RT", KeyCode.JoystickButton7);
        public static float Freno => Grilletto("LT", KeyCode.JoystickButton6);
        /// <summary>Un tasto del mouse, per il gioco. Col tocco no: lì Unity fa passare ogni dito per un clic sinistro,
        /// e sparo e mira hanno i loro pulsanti sullo schermo (<see cref="Tocco"/>).</summary>
        static bool Topo(int tasto) => !Tocco.Attivo && Input.GetMouseButton(tasto);

        /// <summary>Mira a piedi: tasto destro del mouse o LT.</summary>
        public static bool Mira => Topo(1) || Freno > Soglia || Tocco.Mira;
        /// <summary>Sparo a piedi: tasto sinistro del mouse o RT.</summary>
        public static bool Fuoco => Topo(0) || Gas > Soglia || Tocco.Fuoco;
        /// <summary>Mira dal finestrino: tasto destro. Col tocco c'è un pulsante solo, che mira e spara.</summary>
        public static bool MiraDalMezzo => Topo(1) || Tocco.Fuoco;
        /// <summary>Sparo dal finestrino: tasto sinistro (mentre si mira).</summary>
        public static bool FuocoDalMezzo => Topo(0) || Tocco.Fuoco;
        /// <summary>Il clic è del gioco e non di un menu: mouse catturato, e non è il clic che ha appena chiuso un menu.
        /// Col tocco sempre: lì non si spara col clic.</summary>
        public static bool ClicDiGioco => Tocco.Attivo || (Cursor.lockState == CursorLockMode.Locked && !FollowCamera.SwallowClick);
        /// <summary>Cannone del jet: Spazio (X sul pad), A o il tasto sinistro del mouse. I grilletti in volo sono gas e freno.</summary>
        public static bool FuocoInVolo => Tasto(KeyCode.Space) || PulsanteA || (Topo(0) && ClicDiGioco) || Tocco.Fuoco;
        /// <summary>Gas meno freno, da -1 a 1: grilletti del pad, o i due pulsanti sullo schermo.</summary>
        public static float Pedali => Mathf.Clamp(Gas - Freno + Tocco.Pedali, -1f, 1f);
        /// <summary>Levetta sinistra senza ritardi (e frecce, WASD): x a destra, y avanti. Con la leva sullo schermo.</summary>
        public static Vector2 Leva
        {
            get
            {
                var v = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")) + Tocco.Passo;
                return new Vector2(Mathf.Clamp(v.x, -1f, 1f), Mathf.Clamp(v.y, -1f, 1f));
            }
        }
        /// <summary>Il giocatore sta usando il pad in questo momento (levette o grilletti).</summary>
        public static bool PadInUso
        {
            get
            {
                bool si = Visuale.sqrMagnitude > 0.04f || Gas > 0.1f || Freno > 0.1f;
                if (si) s_ultimoPad = Time.unscaledTime;
                return si;
            }
        }
        static float s_ultimoPad = -100f;
        /// <summary>Si sta giocando col pad (toccato negli ultimi secondi): la mira viene aiutata di più che col mouse.</summary>
        public static bool PadRecente => Time.unscaledTime - s_ultimoPad < 4f;

        static bool s_usaPad;
        static int s_framePad = -1;
        static readonly KeyCode[] s_tastiComuni = { KeyCode.W, KeyCode.A, KeyCode.S, KeyCode.D, KeyCode.UpArrow, KeyCode.DownArrow,
            KeyCode.LeftArrow, KeyCode.RightArrow, KeyCode.Space, KeyCode.LeftShift, KeyCode.F, KeyCode.E, KeyCode.Y, KeyCode.G, KeyCode.N, KeyCode.Tab, KeyCode.Q, KeyCode.C,
            KeyCode.Escape, KeyCode.Return };

        /// <summary>L'ultimo comando è arrivato dal pad (resta vero finché non si tocca tastiera o mouse): decide che tasti scrivere a schermo.</summary>
        public static bool UsaPad
        {
            get
            {
                if (s_framePad == Time.frameCount) return s_usaPad;
                s_framePad = Time.frameCount;
                bool tastiera = Input.GetMouseButton(0) || Input.GetMouseButton(1);
                for (int i = 0; i < s_tastiComuni.Length && !tastiera; i++) tastiera = Input.GetKey(s_tastiComuni[i]);
                if (tastiera) return s_usaPad = false;
                bool pad = PadInUso || Input.GetAxisRaw("Horizontal") != 0f || Input.GetAxisRaw("Vertical") != 0f;
                // fino al 12: sui pad PS4 il 13 è il touchpad, che su certi modelli risulta sempre premuto
                for (var k = KeyCode.JoystickButton0; k <= KeyCode.JoystickButton12 && !pad; k++) pad = Input.GetKey(k);
                if (pad) s_usaPad = true;
                return s_usaPad;
            }
        }

        /// <summary>
        /// Testo per il giocatore con i tasti scritti fra graffe ("premi {E}"): ogni {Tasto} diventa il nome giusto per
        /// tastiera o pad in uso (E, oppure "Croce su"). Le graffe con un nome che non è un tasto restano come sono.
        /// Così le missioni JSON non dicono "premi E" a chi gioca col pad.
        /// </summary>
        public static string Testo(string testo)
        {
            if (string.IsNullOrEmpty(testo) || testo.IndexOf('{') < 0) return testo;
            return System.Text.RegularExpressions.Regex.Replace(testo, @"\{([A-Za-z0-9]+)\}", m =>
                System.Enum.TryParse(m.Groups[1].Value, out KeyCode k) ? Nome(k) : m.Value);
        }

        /// <summary>Come si chiama il comando sul dispositivo in uso: "F" sulla tastiera, "Y" o "Triangolo" sul pad.
        /// Per muoversi si chiede W, per girare la visuale Mouse2, per sparare e mirare Mouse0 e Mouse1.</summary>
        public static string Nome(KeyCode tasto) => UsaPad ? NomePad(tasto) : Tocco.Attivo ? Tocco.Nome(tasto) : NomeTastiera(tasto);

        public static string NomeTastiera(KeyCode tasto)
        {
            switch (tasto)
            {
                case KeyCode.W: return "WASD";
                case KeyCode.Mouse0: return "Click sx";
                case KeyCode.Mouse1: return "Click dx";
                case KeyCode.Mouse2: return "Mouse";
                case KeyCode.Space: return "Spazio";
                case KeyCode.LeftShift: return "Shift";
                case KeyCode.Return: return "Invio";
                case KeyCode.Escape: case KeyCode.Pause: return "Esc";
                default: return tasto.ToString();
            }
        }

        /// <summary>Coi nomi del pad collegato: PlayStation, o Xbox per tutti gli altri (e se non ce n'è nessuno).</summary>
        public static string NomePad(KeyCode tasto)
        {
            bool ps = PlayStation;
            switch (tasto)
            {
                case KeyCode.W: return "Levetta sx";
                case KeyCode.Mouse2: return "Levetta dx";
                case KeyCode.Mouse0: return ps ? "R2" : "RT";
                case KeyCode.Mouse1: return ps ? "L2" : "LT";
                case KeyCode.Y: case KeyCode.E: case KeyCode.L: return "Croce su";
                case KeyCode.H: return "Croce giù";
                case KeyCode.R: return "Croce destra";
                case KeyCode.T: return "Croce sinistra";
            }
            switch (PulsanteXbox(tasto))
            {
                case KeyCode.JoystickButton0: return ps ? "X" : "A";
                case KeyCode.JoystickButton1: return ps ? "Cerchio" : "B";
                case KeyCode.JoystickButton2: return ps ? "Quadrato" : "X";
                case KeyCode.JoystickButton3: return ps ? "Triangolo" : "Y";
                case KeyCode.JoystickButton4: return ps ? "L1" : "LB";
                case KeyCode.JoystickButton5: return ps ? "R1" : "RB";
                case KeyCode.JoystickButton6: return ps ? "Share" : "Back";
                case KeyCode.JoystickButton7: return ps ? "Options" : "Start";
                case KeyCode.JoystickButton9: return ps ? "R3" : "Levetta dx premuta";
                default: return tasto.ToString();
            }
        }

        static void Croce()
        {
            if (s_frame == Time.frameCount) return;
            s_frame = Time.frameCount;
            s_suPrima = s_su; s_giuPrima = s_giu; s_dxPrima = s_dx; s_sxPrima = s_sx;
            float x = AssePad("DX"), y = AssePad("DY");
            s_su = y > Soglia; s_giu = y < -Soglia; s_dx = x > Soglia; s_sx = x < -Soglia;
        }

        /// <summary>Muoversi e sterzare: x destra, y avanti. Col telefono in mano le frecce scelgono sullo schermo: resta WASD.</summary>
        public static Vector2 Cammina
        {
            get
            {
                if (Tocco.Attivo) return Leva;       // le frecce del telefono lì si toccano: la leva resta per camminare
                if (PlayerController.TelefonoAperto && (Input.GetKey(KeyCode.UpArrow) || Input.GetKey(KeyCode.DownArrow) || Input.GetKey(KeyCode.LeftArrow) || Input.GetKey(KeyCode.RightArrow)))
                    return new Vector2((Input.GetKey(KeyCode.D) ? 1f : 0f) - (Input.GetKey(KeyCode.A) ? 1f : 0f), (Input.GetKey(KeyCode.W) ? 1f : 0f) - (Input.GetKey(KeyCode.S) ? 1f : 0f));
                return new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical"));
            }
        }

        static int s_frameMenu = -1;
        static Vector2Int s_passoMenu, s_direzioneMenu;
        static float s_ripetiMenu;

        /// <summary>
        /// Spostamento nei menu col pad, con croce o levetta sinistra: x -1/+1 sinistra/destra, y -1/+1 su/giù (come le righe
        /// sullo schermo). Un passo alla pressione; tenendo premuto riparte dopo 0,4 s e poi ogni 0,12 s. Uguale per tutto il fotogramma.
        /// </summary>
        public static Vector2Int PassoMenu()
        {
            if (s_frameMenu == Time.frameCount) return s_passoMenu;
            s_frameMenu = Time.frameCount;
            float x = AssePad("DX"), y = AssePad("DY");
            float lx = Asse("Horizontal"), ly = Asse("Vertical");
            if (Mathf.Abs(lx) > Mathf.Abs(x)) x = lx;
            if (Mathf.Abs(ly) > Mathf.Abs(y)) y = ly;
            if (Tocco.Attivo)
            {
                // frecce e WASD disegnati sullo schermo e toccati
                if (Tocco.Tenuto(KeyCode.UpArrow) || Tocco.Tenuto(KeyCode.W)) y = 1f;
                else if (Tocco.Tenuto(KeyCode.DownArrow) || Tocco.Tenuto(KeyCode.S)) y = -1f;
                if (Tocco.Tenuto(KeyCode.RightArrow) || Tocco.Tenuto(KeyCode.D)) x = 1f;
                else if (Tocco.Tenuto(KeyCode.LeftArrow) || Tocco.Tenuto(KeyCode.A)) x = -1f;
            }
            var dir = Vector2Int.zero;
            if (Mathf.Abs(x) > Soglia || Mathf.Abs(y) > Soglia)
            {
                if (Mathf.Abs(y) >= Mathf.Abs(x)) dir.y = y > 0f ? -1 : 1;   // su sul pad = riga di sopra
                else dir.x = x > 0f ? 1 : -1;
            }
            s_passoMenu = Vector2Int.zero;
            if (dir != s_direzioneMenu)
            {
                s_direzioneMenu = dir;
                s_passoMenu = dir;
                s_ripetiMenu = Time.unscaledTime + 0.4f;
            }
            else if (dir != Vector2Int.zero && Time.unscaledTime >= s_ripetiMenu)
            {
                s_passoMenu = dir;
                s_ripetiMenu = Time.unscaledTime + 0.12f;
            }
            return s_passoMenu;
        }

        /// <summary>Freno a mano col pulsante A (croce sui PlayStation), oltre a quello di Spazio.</summary>
        public static bool PulsanteA => Input.GetKey(Pulsante(KeyCode.Return));

        static KeyCode Pulsante(KeyCode tasto)
        {
            var p = PulsanteXbox(tasto);
            if (!PlayStation) return p;
            switch (p)
            {
                case KeyCode.JoystickButton0: return KeyCode.JoystickButton1;    // croce
                case KeyCode.JoystickButton1: return KeyCode.JoystickButton2;    // cerchio
                case KeyCode.JoystickButton2: return KeyCode.JoystickButton0;    // quadrato
                case KeyCode.JoystickButton6: return KeyCode.JoystickButton8;    // Share
                case KeyCode.JoystickButton7: return KeyCode.JoystickButton9;    // Options
                case KeyCode.JoystickButton9: return KeyCode.JoystickButton11;   // levetta destra
                default: return p;                                               // triangolo, L1 e R1 coincidono
            }
        }

        /// <summary>Pulsante del pad Xbox che fa lo stesso lavoro del tasto (None se non ce n'è).</summary>
        static KeyCode PulsanteXbox(KeyCode tasto)
        {
            switch (tasto)
            {
                case KeyCode.LeftShift: case KeyCode.Return: case KeyCode.KeypadEnter: return KeyCode.JoystickButton0;   // A
                case KeyCode.C: case KeyCode.Escape: case KeyCode.Backspace: return KeyCode.JoystickButton1;              // B
                case KeyCode.Space: return KeyCode.JoystickButton2;                                                       // X
                case KeyCode.F: return KeyCode.JoystickButton3;                                                           // Y
                case KeyCode.Q: case KeyCode.Minus: return KeyCode.JoystickButton4;                                       // LB
                case KeyCode.Plus: return KeyCode.JoystickButton5;                                                        // RB
                case KeyCode.Tab: return KeyCode.JoystickButton6;                                                         // Back
                case KeyCode.Pause: return KeyCode.JoystickButton7;                                                       // Start
                case KeyCode.V: return KeyCode.JoystickButton9;                                                           // levetta destra
                default: return KeyCode.None;
            }
        }

        /// <summary>Pausa: Esc (o Pausa) sulla tastiera, Start sul pad. Non B, che vale Esc solo dentro i menu.</summary>
        public static bool Pausa => Input.GetKeyDown(KeyCode.Escape) || Giu(KeyCode.Pause);

        /// <summary>Tasto (o il suo pulsante) tenuto premuto.</summary>
        public static bool Tasto(KeyCode tasto)
        {
            if (Input.GetKey(tasto) || Tocco.Tenuto(tasto)) return true;
            var p = Pulsante(tasto);
            return p != KeyCode.None && Input.GetKey(p);
        }

        /// <summary>Come <see cref="Tasto"/>, ma vale anche la croce del pad.</summary>
        public static bool Tenuto(KeyCode tasto)
        {
            if (Tasto(tasto)) return true;
            Croce();
            bool gioco = !PlayerController.TelefonoAperto;      // col telefono in mano la croce è delle frecce e basta
            switch (tasto)
            {
                case KeyCode.UpArrow: return s_su;
                case KeyCode.DownArrow: return s_giu;
                case KeyCode.RightArrow: return s_dx;
                case KeyCode.LeftArrow: return s_sx;
                case KeyCode.Y: case KeyCode.E: case KeyCode.L: return gioco && s_su;
                case KeyCode.H: return gioco && s_giu;
                case KeyCode.R: return gioco && s_dx;
                case KeyCode.T: return gioco && s_sx;
                default: return false;
            }
        }

        /// <summary>Tasto (o il suo pulsante, o la croce) premuto in questo fotogramma.</summary>
        public static bool Giu(KeyCode tasto)
        {
            if (Input.GetKeyDown(tasto) || Tocco.Giu(tasto)) return true;
            var p = Pulsante(tasto);
            if (p != KeyCode.None && Input.GetKeyDown(p)) return true;
            Croce();
            bool gioco = !PlayerController.TelefonoAperto;
            switch (tasto)
            {
                case KeyCode.UpArrow: return s_su && !s_suPrima;
                case KeyCode.DownArrow: return s_giu && !s_giuPrima;
                case KeyCode.RightArrow: return s_dx && !s_dxPrima;
                case KeyCode.LeftArrow: return s_sx && !s_sxPrima;
                case KeyCode.Y: case KeyCode.E: case KeyCode.L: return gioco && s_su && !s_suPrima;
                case KeyCode.H: return gioco && s_giu && !s_giuPrima;
                case KeyCode.R: return gioco && s_dx && !s_dxPrima;
                case KeyCode.T: return gioco && s_sx && !s_sxPrima;
                default: return false;
            }
        }
    }
}
