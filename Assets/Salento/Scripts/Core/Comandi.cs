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
    /// Gli assi "Pad ..." stanno in ProjectSettings/InputManager.asset.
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

        /// <summary>Levetta destra: x verso destra, y verso l'alto.</summary>
        public static Vector2 Visuale => new Vector2(Asse("Pad RX"), -Asse("Pad RY"));
        public static float Gas => Mathf.Clamp01(Asse("Pad RT"));
        public static float Freno => Mathf.Clamp01(Asse("Pad LT"));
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
            float x = Asse("Pad DX"), y = Asse("Pad DY");
            s_su = y > Soglia; s_giu = y < -Soglia; s_dx = x > Soglia;
        }

        /// <summary>Pulsante del pad che fa lo stesso lavoro del tasto (None se non ce n'è).</summary>
        static KeyCode Pulsante(KeyCode tasto)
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
