using Salento.Core;
using Salento.World;
using UnityEditor;
using UnityEngine;

namespace Salento.EditorTools
{
    /// <summary>
    /// Salento → Controllo partita: avvia il Play, aspetta la mappa, dà 3 stelle (volanti, sirene, sparatorie),
    /// gioca 30 s e controlla che non ci siano errori in console e che la RAM resti sotto la soglia.
    /// Lo stato sta in SessionState perché entrare in Play ricarica gli script.
    /// </summary>
    [InitializeOnLoad]
    public static class ControlloPartita
    {
        const string Key = "Salento.ControlloPartita";
        const double Durata = 30.0;
        const long SogliaRamMB = 5500;   // con la mappa intera oggi Unity sta sui 3,8 GB

        static double s_start = -1;

        static ControlloPartita()
        {
            if (SessionState.GetBool(Key, false)) Aggancia();
        }

        [MenuItem("Salento/Controllo partita (30 s)")]
        public static void Avvia()
        {
            if (EditorApplication.isPlaying) { Debug.LogWarning("[Controllo] Ferma prima il Play."); return; }
            SessionState.SetBool(Key, true);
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

            int errori = SessionState.GetInt(Key + ".errori", 0);
            int ramMB = SessionState.GetInt(Key + ".ramMB", 0);
            int volanti = SessionState.GetInt(Key + ".volanti", 0);
            string primo = SessionState.GetString(Key + ".primo", "");
            if (s_ram.Valid) s_ram.Dispose();
            Sgancia();
            EditorApplication.isPlaying = false;

            // le volanti servono a provare sirene, lampeggianti e inseguimenti: se non arrivano è un guasto
            bool ok = errori == 0 && ramMB > 0 && ramMB <= SogliaRamMB && volanti > 0;
            string esito = $"[Controllo] {(ok ? "OK" : "FALLITO")}: {errori} errori, RAM max {ramMB} MB (soglia {SogliaRamMB}), fino a {volanti} volanti";
            if (ok) Debug.Log(esito);
            else Debug.LogError(esito + (primo != "" ? "\nPrimo errore: " + primo : ""));
        }
    }
}
