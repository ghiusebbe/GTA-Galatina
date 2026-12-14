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
    ///   LB                arma successiva / zoom indietro (mappa)        RB  zoom avanti (mappa)
    ///   croce su          azione vicina (missione, negozio, lavoro)      croce destra  radio      croce giù  clacson
    ///   Start             mappa grande                                   Back  diario
    ///   levetta destra premuta   cambia visuale in auto
    /// I pad PlayStation hanno assi e pulsanti in un altro ordine: stessi posti (A = croce, B = cerchio, X = quadrato,
    /// Y = triangolo, Back = Share, Start = Options), tradotti da <see cref="PlayStation"/>.
    /// Gli assi "Pad ..." (Xbox) e "PS ..." stanno in ProjectSettings/InputManager.asset.
    /// </summary>
    public static class Comandi
    {
        const float Soglia = 0.45f;
        static int s_frame = -1;
        static bool s_su, s_giu, s_dx, s_suPrima, s_giuPrima, s_dxPrima;

        static float Asse(string nome)
        {
            // senza gli assi in InputManager (progetto vecchio) il gioco va lo stesso, solo senza pad
            try { return Input.GetAxisRaw(nome); } catch (System.ArgumentException) { return 0f; }
        }

        static bool s_ps;
        static float s_prossimoNome;
        /// <summary>Il pad collegato è di tipo PlayStation. Riletto ogni secondo: si può collegare a gioco aperto.</summary>
        // ponytail: si guarda il nome del primo pad collegato; con due pad di tipo diverso vale solo lui
        static bool PlayStation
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
        /// <summary>Mira a piedi: tasto destro del mouse o LT.</summary>
        public static bool Mira => Input.GetMouseButton(1) || Freno > Soglia;
        /// <summary>Sparo a piedi: tasto sinistro del mouse o RT.</summary>
        public static bool Fuoco => Input.GetMouseButton(0) || Gas > Soglia;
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

        static void Croce()
        {
            if (s_frame == Time.frameCount) return;
            s_frame = Time.frameCount;
            s_suPrima = s_su; s_giuPrima = s_giu; s_dxPrima = s_dx;
            float x = AssePad("DX"), y = AssePad("DY");
            s_su = y > Soglia; s_giu = y < -Soglia; s_dx = x > Soglia;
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
                case KeyCode.J: return KeyCode.JoystickButton6;                                                           // Back
                case KeyCode.Tab: return KeyCode.JoystickButton7;                                                         // Start
                case KeyCode.V: return KeyCode.JoystickButton9;                                                           // levetta destra
                default: return KeyCode.None;
            }
        }

        /// <summary>Tasto (o il suo pulsante) tenuto premuto.</summary>
        public static bool Tasto(KeyCode tasto)
        {
            if (Input.GetKey(tasto)) return true;
            var p = Pulsante(tasto);
            return p != KeyCode.None && Input.GetKey(p);
        }

        /// <summary>Tasto (o il suo pulsante, o la croce) premuto in questo fotogramma.</summary>
        public static bool Giu(KeyCode tasto)
        {
            if (Input.GetKeyDown(tasto)) return true;
            var p = Pulsante(tasto);
            if (p != KeyCode.None && Input.GetKeyDown(p)) return true;
            Croce();
            switch (tasto)
            {
                case KeyCode.Y: case KeyCode.E: case KeyCode.L: case KeyCode.UpArrow: return s_su && !s_suPrima;
                case KeyCode.H: case KeyCode.DownArrow: return s_giu && !s_giuPrima;
                case KeyCode.R: return s_dx && !s_dxPrima;
                default: return false;
            }
        }
    }
}
