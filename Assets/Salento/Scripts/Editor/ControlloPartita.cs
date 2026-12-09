using Salento.Core;
using Salento.Missions;
using Salento.World;
using UnityEditor;
using UnityEngine;

namespace Salento.EditorTools
{
    /// <summary>
    /// Controlli automatici in Play, dal menu Salento:
    /// - Controllo partita: aspetta la mappa, dà 3 stelle (volanti, sirene, sparatorie), gioca 30 s e controlla che
    ///   non ci siano errori in console e che la RAM resti sotto la soglia.
    /// - Controllo missioni: avvia una dopo l'altra tutte le missioni, le lascia girare 4 s (titolo + primo passo,
    ///   dove nascono personaggi e veicoli) e le annulla; segnala quelle che falliscono da sole o danno errori.
    /// Lo stato sta in SessionState perché entrare in Play ricarica gli script.
    /// </summary>
    [InitializeOnLoad]
    public static class ControlloPartita
    {
        const string Key = "Salento.ControlloPartita";
        const double Durata = 30.0;
        const double DurataMissione = 4.0;
        const long SogliaRamMB = 5500;   // con la mappa intera oggi Unity sta sui 3,8-4,4 GB

        static double s_start = -1;

        static ControlloPartita()
        {
            if (SessionState.GetBool(Key, false)) Aggancia();
        }

        [MenuItem("Salento/Controllo partita (30 s)")]
        public static void AvviaPartita() => Avvia(false);

        [MenuItem("Salento/Controllo missioni (circa 4 min)")]
        public static void AvviaMissioni() => Avvia(true);

        static void Avvia(bool missioni)
        {
            if (EditorApplication.isPlaying) { Debug.LogWarning("[Controllo] Ferma prima il Play."); return; }
            SessionState.SetBool(Key, true);
            SessionState.SetBool(Key + ".missioni", missioni);
            SessionState.SetInt(Key + ".errori", 0);
            SessionState.SetString(Key + ".primo", "");
            SessionState.SetInt(Key + ".ramMB", 0);
            SessionState.SetInt(Key + ".volanti", 0);
            Aggancia();
            EditorApplication.isPlaying = true;
        }

        static void Aggancia()
        {
            Application.logMessageReceived -= SuLog;
            Application.logMessageReceived += SuLog;
            EditorApplication.update -= Tick;
            EditorApplication.update += Tick;
        }

        static void Sgancia()
        {
            Application.logMessageReceived -= SuLog;
            EditorApplication.update -= Tick;
            SessionState.SetBool(Key, false);
            s_start = -1;
            s_idx = 0;
            s_fase = 0;
            s_guaste.Clear();
            if (s_ram.Valid) s_ram.Dispose();
        }

        static void SuLog(string msg, string stack, LogType type)
        {
            if (type != LogType.Error && type != LogType.Exception && type != LogType.Assert) return;
            if (msg.StartsWith("[Controllo]")) return;
            SessionState.SetInt(Key + ".errori", SessionState.GetInt(Key + ".errori", 0) + 1);
            if (SessionState.GetString(Key + ".primo", "") == "")
                SessionState.SetString(Key + ".primo", msg + "\n" + stack);
        }

        static Unity.Profiling.ProfilerRecorder s_ram;
        static double s_nextSample;

        static void Tick()
        {
            if (!EditorApplication.isPlaying) return;
            // memoria del processo Unity (Process.WorkingSet64 in Mono su Windows dà 0)
            if (!s_ram.Valid) s_ram = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Memory, "App Resident Memory");
            int ram = (int)(s_ram.CurrentValue / (1024 * 1024));
            if (ram > SessionState.GetInt(Key + ".ramMB", 0)) SessionState.SetInt(Key + ".ramMB", ram);

            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt || Ped.Instance == null) return;
            if (SessionState.GetBool(Key + ".missioni", false)) TickMissioni();
            else TickPartita();
        }

        static void TickPartita()
        {
            if (s_start < 0)
            {
                s_start = EditorApplication.timeSinceStartup;
                WantedSystem.ReportCrime(3);
                return;
            }
            if (EditorApplication.timeSinceStartup >= s_nextSample)
            {
                s_nextSample = EditorApplication.timeSinceStartup + 2.0;
                int v = Object.FindObjectsByType<CarabinieriLightbar>(FindObjectsSortMode.None).Length;
                if (v > SessionState.GetInt(Key + ".volanti", 0)) SessionState.SetInt(Key + ".volanti", v);
            }
            if (EditorApplication.timeSinceStartup - s_start < Durata) return;

            int volanti = SessionState.GetInt(Key + ".volanti", 0);
            // le volanti servono a provare sirene, lampeggianti e inseguimenti: se non arrivano è un guasto
            Concludi(volanti > 0, $"fino a {volanti} volanti");
        }

        // ---- missioni: una alla volta (fase 0 = avvia, 1 = attendi e annulla, 2 = pausa prima della prossima)
        static int s_idx, s_fase, s_erroriPrima;
        static double s_finoA;
        static readonly System.Collections.Generic.List<string> s_guaste = new System.Collections.Generic.List<string>();

        static void TickMissioni()
        {
            var mm = MissionManager.Instance;
            if (mm == null) return;
            var list = mm.Missions;
            var player = Ped.Instance;
            player.MaxHealth = player.Health = 100000f;   // nessuno deve morire durante la prova
            double now = EditorApplication.timeSinceStartup;
            if (now < s_finoA) return;

            if (s_idx >= list.Count)
            {
                Concludi(s_guaste.Count == 0, $"{list.Count} missioni avviate" +
                    (s_guaste.Count > 0 ? ", guaste: " + string.Join("; ", s_guaste) : ""));
                return;
            }
            var m = list[s_idx];
            int errori = SessionState.GetInt(Key + ".errori", 0);
            switch (s_fase)
            {
                case 0:
                    if (mm.ActiveMission != null) { mm.AbortMission(); s_finoA = now + 1.0; return; }
                    s_erroriPrima = errori;
                    mm.StartMission(m);
                    if (mm.ActiveMission != m) { s_guaste.Add(m.id + " (non parte)"); s_idx++; return; }
                    s_fase = 1;
                    s_finoA = now + DurataMissione;
                    break;
                case 1:
                    if (mm.ActiveMission != m) s_guaste.Add(m.id + " (fallita da sola: " + (mm.LastFailedMission == m ? "sì" : "?") + ")");
                    else if (errori > s_erroriPrima) s_guaste.Add(m.id + $" ({errori - s_erroriPrima} errori)");
                    if (mm.ActiveMission != null) mm.AbortMission();
                    s_fase = 2;
                    s_finoA = now + 1.0;
                    break;
                default:
                    s_fase = 0;
                    s_idx++;
                    break;
            }
        }

        static void Concludi(bool okParticolare, string dettaglio)
        {
            int errori = SessionState.GetInt(Key + ".errori", 0);
            int ramMB = SessionState.GetInt(Key + ".ramMB", 0);
            string primo = SessionState.GetString(Key + ".primo", "");
            Sgancia();
            EditorApplication.isPlaying = false;

            bool ok = okParticolare && errori == 0 && ramMB > 0 && ramMB <= SogliaRamMB;
            string esito = $"[Controllo] {(ok ? "OK" : "FALLITO")}: {errori} errori, RAM max {ramMB} MB (soglia {SogliaRamMB}), {dettaglio}";
            if (ok) Debug.Log(esito);
            else Debug.LogError(esito + (primo != "" ? "\nPrimo errore: " + primo : ""));
        }
    }
}
