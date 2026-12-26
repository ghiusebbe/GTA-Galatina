using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// F3 mostra in alto a sinistra i fotogrammi al secondo (media e momento peggiore degli ultimi 2 secondi) e la memoria.
    /// Giro() porta Uccio su punti fissi della mappa, misura ognuno per 8 secondi e scrive i numeri in Logs/misure_fps.txt
    /// (lo lancia il menu Salento > Giro di misura): serve a confrontare prima e dopo un cambiamento.
    /// </summary>
    public class Misure : MonoBehaviour
    {
        public static Misure Instance { get; private set; }
        public static bool InGiro { get; private set; }

        static readonly string[] Punti = { "lecce", "galatina", "masseria_li_ragni", "gallipoli_porto" };
        static readonly string[] NomiPunti = { "centro di Lecce", "Galatina (traffico)", "campagna", "mare (Gallipoli)" };
        const float Assesta = 5f, Misura = 8f;
        // da dove viene il tempo: processore (gioco e disegno), scheda video, e quanta roba si disegna
        static readonly (Unity.Profiling.ProfilerCategory cat, string nome, string corto, bool ms)[] Contatori =
        {
            (Unity.Profiling.ProfilerCategory.Internal, "CPU Main Thread Frame Time", "cpu", true),
            (Unity.Profiling.ProfilerCategory.Internal, "CPU Render Thread Frame Time", "disegno", true),
            (Unity.Profiling.ProfilerCategory.Internal, "GPU Frame Time", "gpu", true),
            (Unity.Profiling.ProfilerCategory.Render, "Batches Count", "batch", false),
            (Unity.Profiling.ProfilerCategory.Render, "SetPass Calls Count", "setpass", false),
            (Unity.Profiling.ProfilerCategory.Render, "Triangles Count", "triangoli", false),
            (Unity.Profiling.ProfilerCategory.Render, "Shadow Casters Count", "ombre", false),
        };

        bool m_visibile;
        readonly float[] m_ultimi = new float[240];
        int m_n;
        float m_prossimo;
        string m_testo = "";
        GUIStyle m_stile;

        // memoria: quella che il sistema conta al gioco (su telefono è il numero che decide se viene chiuso) e quella degli script
        Unity.Profiling.ProfilerRecorder m_memoria, m_script;

        void Awake()
        {
            Instance = this;
            // sul telefono non c'è F3, e finché è una prova i numeri servono: si vedono subito. Quattro dita sullo schermo li tolgono e li rimettono
            m_visibile = Application.isMobilePlatform;
        }

        void OnEnable()
        {
            m_memoria = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Memory, "System Used Memory");
            m_script = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Memory, "GC Reserved Memory");
        }

        void OnDisable()
        {
            m_memoria.Dispose();
            m_script.Dispose();
        }

        void Update()
        {
            if (Comandi.Giu(KeyCode.F3) || (Input.touchCount == 4 && Input.GetTouch(3).phase == TouchPhase.Began)) m_visibile = !m_visibile;
            m_ultimi[m_n++ % m_ultimi.Length] = Time.unscaledDeltaTime;
            if (!m_visibile || Time.unscaledTime < m_prossimo) return;
            m_prossimo = Time.unscaledTime + 0.5f;
            float somma = 0f, peggio = 0f;
            int quanti = 0;
            for (int i = 0; i < m_ultimi.Length && somma < 2f; i++)
            {
                float d = m_ultimi[(m_n - 1 - i + m_ultimi.Length * 4) % m_ultimi.Length];
                if (d <= 0f) break;
                somma += d; peggio = Mathf.Max(peggio, d); quanti++;
            }
            if (quanti > 0) m_testo = $"{quanti / somma:0} fps   ({somma / quanti * 1000f:0.0} ms, peggiore {peggio * 1000f:0} ms)";
            if (m_memoria.Valid && m_memoria.LastValue > 0)
                m_testo += $"   memoria {m_memoria.LastValue >> 20} MB" + (m_script.Valid ? $" (script {m_script.LastValue >> 20})" : "");
            if (Cellulare.Attivo) m_testo += "   Cellulare";
        }

        void OnGUI()
        {
            if (!m_visibile && !InGiro) return;
            // sul telefono lo schermo è piccolo e fitto: lettere più grandi
            if (m_stile == null)
                m_stile = new GUIStyle(GUI.skin.label) { fontSize = Application.isMobilePlatform ? Mathf.RoundToInt(28f * Missions.Hud.U) : 16, fontStyle = FontStyle.Bold };
            var misura = m_stile.CalcSize(new GUIContent(m_testo));
            var r = new Rect(12, 8, misura.x, Mathf.Max(26f, misura.y));
            if (!Missions.Hud.Posa(Missions.Hud.Posto.Misure, ref r, 1)) return;
            GUI.color = Color.black; GUI.Label(new Rect(r.x + 1, r.y + 1, r.width, r.height), m_testo, m_stile);
            GUI.color = Color.white; GUI.Label(r, m_testo, m_stile);
        }

        public void Giro() { if (!InGiro) StartCoroutine(FaiGiro()); }

        /// <summary>Come giocando: Uccio arriva a Lecce da sud a 90 km/h, da fuori della distanza di caricamento fino in
        /// città, mentre il paese si costruisce. Conta i fotogrammi lenti (gli scatti che si sentono).</summary>
        IEnumerator Arrivo(Salento.World.SalentoWorld mondo, List<string> righe, List<float> tempi)
        {
            var ped = Ped.Instance;
            if (ped == null || mondo == null || !mondo.TryGetPoi("lecce", out var centro, out _)) { righe.Add("arrivo a Lecce: punto non trovato"); yield break; }
            if (mondo.IsTownLoaded("lecce")) { righe.Add("arrivo a Lecce: Lecce già caricata, prova saltata"); yield break; }
            var verso = Vector3.back;   // da sud, come arrivando da Galatina
            Vector3 da = centro - verso * 2600f, a = centro - verso * 500f;
            ped.MaxHealth = ped.Health = 100000f;
            var cc = ped.GetComponent<CharacterController>();
            if (cc != null) cc.enabled = false;
            ped.transform.SetPositionAndRotation(Salento.World.Rilievo.A(da) + Vector3.up, Quaternion.LookRotation(verso));
            if (cc != null) cc.enabled = true;
            FollowCamera.Gira(Quaternion.LookRotation(verso).eulerAngles.y);
            float fino = Time.realtimeSinceStartup + Assesta;
            while (Time.realtimeSinceStartup < fino || mondo.StaCaricando) yield return null;   // prima finiscono i paesi di passaggio
            tempi.Clear();
            float percorso = 0f, lunghezza = (a - da).magnitude;
            while (percorso < lunghezza)
            {
                yield return null;
                float dt = Time.unscaledDeltaTime;
                tempi.Add(dt);
                percorso += 25f * Mathf.Min(dt, 0.1f);   // 90 km/h; dopo uno scatto non si salta avanti di colpo
                ped = Ped.Instance;
                if (ped == null) { righe.Add("arrivo a Lecce: Uccio sparito durante la prova"); yield break; }
                ped.MaxHealth = ped.Health = 100000f;     // il tragitto finto non deve finire con una caduta mortale
                cc = ped.GetComponent<CharacterController>();
                if (cc != null) cc.enabled = false;
                ped.transform.position = Salento.World.Rilievo.A(Vector3.Lerp(da, a, percorso / lunghezza)) + Vector3.up;
                if (cc != null) cc.enabled = true;
            }
            Physics.SyncTransforms();
            int lenti = 0, scatti = 0; float peggio = 0f, somma = 0f;
            foreach (var t in tempi) { somma += t; peggio = Mathf.Max(peggio, t); if (t > 0.034f) lenti++; if (t > 0.1f) scatti++; }
            righe.Add($"{"arrivo a Lecce (90 km/h)",-22} {tempi.Count / somma,5:0} fps  fotogramma peggiore {peggio * 1000f:0} ms  sopra 34 ms: {lenti} su {tempi.Count}  sopra 100 ms: {scatti}");
        }

        IEnumerator FaiGiro()
        {
            InGiro = true;
            m_visibile = true;
            var mondo = Salento.World.SalentoWorld.Instance;
            var righe = new List<string>();
            var psx = Camera.main != null ? Camera.main.GetComponent<PsxLook>() : null;
            righe.Add($"--- {System.DateTime.Now:yyyy-MM-dd HH:mm}  schermo {Screen.width}x{Screen.height}  PS2 {(psx != null && psx.enabled ? psx.Righe + " righe, bordi x" + psx.bordi : "spento")}{(Cellulare.Attivo ? "  livello Cellulare" : "")}");
            var tempi = new List<float>();
            yield return Arrivo(mondo, righe, tempi);
            for (int k = 0; k < Punti.Length; k++)
            {
                var ped = Ped.Instance;
                if (ped == null || mondo == null || !mondo.TryGetPoi(Punti[k], out var dove, out var rot)) { righe.Add(NomiPunti[k] + ": punto non trovato"); continue; }
                dove = mondo.FindFreeSpot(dove);
                ped.MaxHealth = ped.Health = 100000f;   // durante il giro nessuno deve morire
                var cc = ped.GetComponent<CharacterController>();
                if (cc != null) cc.enabled = false;
                ped.transform.SetPositionAndRotation(dove + Vector3.up * 0.1f, Quaternion.Euler(0f, rot.eulerAngles.y, 0f));
                if (cc != null) cc.enabled = true;
                Physics.SyncTransforms();
                FollowCamera.Gira(rot.eulerAngles.y);

                // prima si aspetta che il paese sia costruito: costruirlo pesa, ma è un'altra cosa da misurare
                float partito = Time.realtimeSinceStartup;
                float fino = partito + Assesta;
                while (Time.realtimeSinceStartup < fino || (mondo.StaCaricando && Time.realtimeSinceStartup < partito + 180f)) yield return null;
                float carico = Time.realtimeSinceStartup - partito;
                fino = Time.realtimeSinceStartup + 2f;
                while (Time.realtimeSinceStartup < fino) yield return null;
                tempi.Clear();
                var somme = new double[Contatori.Length];
                var reg = new Unity.Profiling.ProfilerRecorder[Contatori.Length];
                for (int i = 0; i < reg.Length; i++) reg[i] = Unity.Profiling.ProfilerRecorder.StartNew(Contatori[i].cat, Contatori[i].nome);
                fino = Time.realtimeSinceStartup + Misura;
                while (Time.realtimeSinceStartup < fino)
                {
                    yield return null;
                    tempi.Add(Time.unscaledDeltaTime);
                    for (int i = 0; i < reg.Length; i++) if (reg[i].Valid) somme[i] += reg[i].LastValue;
                }
                var dettagli = new System.Text.StringBuilder();
                for (int i = 0; i < reg.Length; i++)
                {
                    if (reg[i].Valid && somme[i] > 0) { double v = somme[i] / tempi.Count; dettagli.Append(Contatori[i].ms ? $"  {Contatori[i].corto} {v / 1e6:0.0} ms" : $"  {Contatori[i].corto} {v:0}"); }
                    reg[i].Dispose();
                }
                tempi.Sort();
                float somma = 0f;
                foreach (var t in tempi) somma += t;
                float media = somma / tempi.Count, peggio1 = tempi[Mathf.Min(tempi.Count - 1, (int)(tempi.Count * 0.99f))];
                righe.Add($"{NomiPunti[k],-22} {1f / media,5:0} fps  media {media * 1000f,6:0.0} ms  1% peggiore {peggio1 * 1000f,6:0.0} ms" + dettagli + $"  (pronto dopo {carico:0} s)");
            }
            var file = System.IO.Path.Combine(Application.dataPath, "../Logs/misure_fps.txt");
            System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(file));
            System.IO.File.AppendAllLines(file, righe);
            Debug.Log("[Misure] giro finito:\n" + string.Join("\n", righe));
            InGiro = false;
        }
    }
}
