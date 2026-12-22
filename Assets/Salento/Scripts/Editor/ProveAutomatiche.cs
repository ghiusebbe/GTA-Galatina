using System.Collections;
using System.Collections.Generic;
using NUnit.Framework;
using Salento.Core;
using Salento.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.TestTools;

namespace Salento.EditorTools
{
    /// <summary>
    /// Prove che girano da sole, senza nessuno davanti: in Unity da Window > General > Test Runner (scheda EditMode), e in Unity
    /// Build Automation con "Run EditMode tests" (vedi Docs/Salento/PROVE_CLOUD.md). La partita è una sola, perché costruire la
    /// mappa è la parte lunga: ogni passo scrive "[Prova] OK" o "[Prova] MALE" nel log, e i guai si contano tutti alla fine.
    /// </summary>
    public class ProveAutomatiche
    {
        const string Scena = "Assets/Scenes/Salento.unity";
        const string Ascolta = "Salento.Prove.ascolta", Esito = "Salento.Prove.esito";
        const int Pandora = 410;

        static readonly List<string> s_errori = new List<string>();   // ogni errore una volta sola

        /// <summary>Entrare in Play ricarica gli script: ci si rimette in ascolto subito, prima che nasca la mappa.</summary>
        [InitializeOnLoadMethod]
        static void Orecchio()
        {
            Application.logMessageReceived -= SuLog;
            if (SessionState.GetBool(Ascolta, false)) Application.logMessageReceived += SuLog;
        }

        static void SuLog(string msg, string stack, LogType tipo)
        {
            if (tipo != LogType.Error && tipo != LogType.Exception && tipo != LogType.Assert) return;
            int riga = string.IsNullOrEmpty(stack) ? -1 : stack.IndexOf('\n');
            string e = msg + (riga > 0 ? " @ " + stack.Substring(0, riga) : "");
            if (s_errori.Count < 200 && !s_errori.Contains(e)) s_errori.Add(e);
        }

        [Test, Order(1)]
        public void Sistemi()
        {
            LogAssert.ignoreFailingMessages = true;                   // conta il rapporto, non ogni riga rossa
            bool ok = SalentoSystemsSelfTest.RunAll(out string rapporto);
            Debug.Log(rapporto);
            Assert.IsTrue(ok, rapporto);
        }

        [UnityTest, Order(2), Timeout(40 * 60 * 1000)]
        public IEnumerator PartitaJetECannone()
        {
            LogAssert.ignoreFailingMessages = true;
            SessionState.SetString(Esito, "la prova si è fermata a metà");
            SessionState.SetBool(Ascolta, true);
            Orecchio();
            EditorSceneManager.OpenScene(Scena);
            yield return new EnterPlayMode();

            // da qui gli script sono stati ricaricati: le variabili di prima sono vuote, si comincia adesso
            LogAssert.ignoreFailingMessages = true;
            var guai = new List<string>();
            double inizio = EditorApplication.timeSinceStartup, limite = inizio + 20 * 60;
            while (EditorApplication.timeSinceStartup < limite && !Pronta()) yield return null;
            bool pronta = Pronta();
            Verifica(guai, pronta, $"la mappa si costruisce ({EditorApplication.timeSinceStartup - inizio:0} s, scheda grafica: {SystemInfo.graphicsDeviceType})");
            if (pronta)
            {
                var eroe = Ped.Instance;
                eroe.MaxHealth = eroe.Health = 100000f;                // gli avieri sparano: qui si provano i jet, non la mira loro
                var comandi = Object.FindAnyObjectByType<PlayerController>();
                if (comandi != null) comandi.enabled = false;          // la cloche la tiene la prova
                Verifica(guai, Aereo.All.Count == Aeroporto.Dati.aerei.Count, $"jet parcheggiati: {Aereo.All.Count} su {Aeroporto.Dati.aerei.Count}");

                // ---- in testa alla pista, con un'auto di traverso davanti
                var pista = Aeroporto.Dati.pista;
                Vector3 testa = Aeroporto.InGioco(pista.a[0], pista.a[1]), lungo = Aeroporto.InGioco(pista.b[0], pista.b[1]) - testa;
                lungo.y = 0f;
                lungo.Normalize();
                var jet = Aereo.Create(Rilievo.A(testa + lungo * 30f), Quaternion.LookRotation(lungo));
                var auto = Car.Create(Pandora, Rilievo.A(testa + lungo * 130f), Quaternion.LookRotation(Vector3.Cross(Vector3.up, lungo)));
                eroe.EnterPlane(jet);
                Verifica(guai, eroe.CurrentPlane == jet, "Uccio sale sul jet");
                float t0 = Time.time;
                while (Continua(limite) && Time.time < t0 + 2f) yield return null;

                t0 = Time.time;
                while (Continua(limite) && Time.time < t0 + 5f && !auto.IsWrecked && !auto.IsBurning)
                {
                    jet.Cannone.fuoco = true;
                    yield return null;
                }
                Verifica(guai, auto.IsWrecked || auto.IsBurning, $"il cannone incendia un'auto a 100 m ({Time.time - t0:0.0} s, vita rimasta {auto.Health:0})");
                Verifica(guai, !jet.IsWrecked, "il jet non si colpisce da solo");
                Verifica(guai, WantedSystem.Instance != null && WantedSystem.Instance.Stars >= ZonaMilitare.Stelle, $"stelle dentro la base: {(WantedSystem.Instance != null ? WantedSystem.Instance.Stars : 0)}");
                Object.Destroy(auto.gameObject);

                // ---- decollo e salita
                t0 = Time.time;
                while (Continua(limite) && Time.time < t0 + 30f && jet.ATerra && !jet.IsWrecked)
                {
                    jet.gas = 1f;
                    jet.cabra = jet.Speed > Aereo.VDecollo ? 1f : 0f;
                    yield return null;
                }
                Verifica(guai, !jet.ATerra && !jet.IsWrecked, $"il jet decolla ({Time.time - t0:0.0} s, {jet.Speed * 3.6f:0} km/h)");
                t0 = Time.time;
                while (Continua(limite) && Time.time < t0 + 25f && jet.Altezza < 150f && !jet.IsWrecked)
                {
                    jet.cabra = 0.4f;
                    yield return null;
                }
                Verifica(guai, jet.Altezza > 100f && !jet.IsWrecked, $"sale ({jet.Altezza:0} m in {Time.time - t0:0.0} s)");

                // ---- virata, poi una raffica in volo
                float rotta = jet.transform.eulerAngles.y;
                jet.cabra = 0f;
                t0 = Time.time;
                while (Continua(limite) && Time.time < t0 + 5f && !jet.IsWrecked)
                {
                    jet.vira = 1f;
                    yield return null;
                }
                float girato = Mathf.Abs(Mathf.DeltaAngle(rotta, jet.transform.eulerAngles.y));
                Verifica(guai, girato > 40f && !jet.IsWrecked, $"vira ({girato:0} gradi in 5 s)");
                jet.vira = 0f;
                t0 = Time.time;
                int f0 = Time.frameCount;
                while (Continua(limite) && Time.time < t0 + 4f && !jet.IsWrecked)
                {
                    jet.Cannone.fuoco = true;
                    yield return null;
                }
                Verifica(guai, !jet.IsWrecked, $"spara in volo e resta in volo ({(Time.frameCount - f0) / Mathf.Max(0.1f, Time.time - t0):0} fotogrammi al secondo, qui non contano)");

                // ---- seggiolino e paracadute
                float quota = jet.Altezza;
                eroe.ExitPlane();
                t0 = Time.time;
                float y = eroe.transform.position.y, ty = Time.time, scende = 0f, alto = quota;
                while (Continua(limite) && Time.time < t0 + 120f && alto > 1f)
                {
                    yield return null;
                    if (Time.time < ty + 0.5f) continue;
                    scende = (y - eroe.transform.position.y) / (Time.time - ty);
                    y = eroe.transform.position.y;
                    ty = Time.time;
                    alto = Physics.Raycast(eroe.transform.position + Vector3.up * 0.2f, Vector3.down, out var sotto, 600f, ~0, QueryTriggerInteraction.Ignore) ? sotto.distance : 600f;
                }
                Verifica(guai, alto <= 1f && scende < 8f && !eroe.IsDead, $"si lancia da {quota:0} m e tocca terra piano ({Time.time - t0:0} s, {scende:0.0} m/s)");

                // ---- ancora un po' di gioco normale: errori che escono solo col tempo
                t0 = Time.time;
                while (Continua(limite) && Time.time < t0 + 15f) yield return null;
                Verifica(guai, EditorApplication.timeSinceStartup < limite, "la prova finisce nei tempi");
            }
            for (int i = 0; i < s_errori.Count; i++) Debug.Log($"[Prova] errore {i + 1}: {s_errori[i]}");
            Verifica(guai, s_errori.Count == 0, $"errori in console: {s_errori.Count}" + (s_errori.Count > 0 ? ", il primo: " + s_errori[0] : ""));
            SessionState.SetString(Esito, string.Join("\n", guai));
            yield return new ExitPlayMode();

            string esito = SessionState.GetString(Esito, "esito perso");
            Assert.IsTrue(esito.Length == 0, esito);
        }

        /// <summary>Anche se la prova si rompe a metà, l'editor torna fermo.</summary>
        [UnityTearDown]
        public IEnumerator Fine()
        {
            SessionState.SetBool(Ascolta, false);
            Orecchio();
            if (EditorApplication.isPlaying) yield return new ExitPlayMode();
        }

        static bool Pronta() => SalentoWorld.Instance != null && SalentoWorld.Instance.IsBuilt && Ped.Instance != null
            && Aeroporto.Dati != null && Aereo.All.Count > 0;

        static bool Continua(double limite) => EditorApplication.isPlaying && EditorApplication.timeSinceStartup < limite;

        static void Verifica(List<string> guai, bool ok, string cosa)
        {
            Debug.Log($"[Prova] {(ok ? "OK" : "MALE")}: {cosa}");
            if (!ok) guai.Add(cosa);
        }
    }
}
