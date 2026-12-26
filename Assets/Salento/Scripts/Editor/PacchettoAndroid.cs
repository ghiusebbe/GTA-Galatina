using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace Salento.EditorTools
{
    /// <summary>
    /// Il pacchetto di prova per telefono Android (menu Salento) e la prova del livello Cellulare sul PC.
    /// Il pacchetto è "di sviluppo": in alto a sinistra mostra fotogrammi al secondo e memoria (Core/Misure.cs), che sono i
    /// numeri che servono per decidere i tagli dopo. Quanto pesa e che cosa pesa finisce in Logs/pacchetto_android.txt.
    /// Serve il modulo Android di Unity (Unity Hub > Installs > Add modules > Android Build Support).
    /// </summary>
    public static class PacchettoAndroid
    {
        const string Uscita = "Build/Android/SalentoStories.apk";
        const string Rapporto = "Logs/pacchetto_android.txt";
        const string MenuProva = "Salento/Prova il livello Cellulare sul PC";

        [MenuItem("Salento/5. Crea pacchetto Android di prova")]
        public static void Crea()
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android, BuildTarget.Android))
            {
                EditorUtility.DisplayDialog("Salento Stories",
                    "Manca il modulo Android di Unity.\n\nUnity Hub > Installs > ingranaggio accanto a questa versione > Add modules > " +
                    "Android Build Support, con OpenJDK e Android SDK & NDK Tools. Poi riapri Unity e riprova.", "Ho capito");
                return;
            }
            if (!EditorUtility.DisplayDialog("Salento Stories",
                    "Preparo il pacchetto per telefono Android.\n\nLa prima volta Unity rifà tutte le immagini nel formato dei telefoni: " +
                    "può volerci più di un'ora, e intanto non si può usare. Alla fine torna da solo alla versione per PC.", "Vai", "Annulla"))
                return;

            var prima = EditorUserBuildSettings.activeBuildTarget;
            var gruppoDiPrima = BuildPipeline.GetBuildTargetGroup(prima);

            SalentoEditorTools.PreparaPacchetto();
            // i telefoni di oggi sono a 64 bit, e a 64 bit Unity chiede IL2CPP
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            EditorUserBuildSettings.buildAppBundle = false;   // un .apk si copia sul telefono e si installa; l'altro formato è per il negozio

            Directory.CreateDirectory(Path.GetDirectoryName(Uscita));
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = new[] { SalentoEditorTools.SalentoScene },
                locationPathName = Uscita,
                target = BuildTarget.Android,
                targetGroup = BuildTargetGroup.Android,
                options = BuildOptions.Development | BuildOptions.CompressWithLz4,
            });
            string esito = Scrivi(report);

            if (prima != BuildTarget.Android) EditorUserBuildSettings.SwitchActiveBuildTarget(gruppoDiPrima, prima);
            bool riuscito = report.summary.result == BuildResult.Succeeded;
            EditorUtility.DisplayDialog("Salento Stories", esito + (riuscito
                ? "\n\nIl file è in " + Uscita + ": copialo sul telefono e aprilo per installarlo.\nIl dettaglio di quello che pesa è in " + Rapporto + "."
                : "\n\nGli errori sono nella Console."), "Va bene");
            if (riuscito) EditorUtility.RevealInFinder(Uscita);
        }

        /// <summary>Scrive in Logs/pacchetto_android.txt quanto pesa il pacchetto, cartella per cartella e file per file.</summary>
        static string Scrivi(BuildReport report)
        {
            var s = report.summary;
            string esito = $"Pacchetto Android di prova: {(s.result == BuildResult.Succeeded ? "riuscito" : "NON riuscito (" + s.result + ")")}, " +
                           $"{s.totalErrors} errori, {s.totalSize / 1048576.0:0} MB, {s.totalTime.TotalMinutes:0} minuti";
            Directory.CreateDirectory(Path.GetDirectoryName(Rapporto));
            File.AppendAllText(Rapporto, $"--- {System.DateTime.Now:yyyy-MM-dd HH:mm}  {esito}\n" + Dettaglio(report) + "\n");
            return esito;
        }

        /// <summary>Che cosa pesa nel gioco costruito: per cartella, per tipo, e i file più grossi.</summary>
        internal static string Dettaglio(BuildReport report)
        {
            var righe = new StringBuilder();
            var cartelle = new Dictionary<string, ulong>();
            var tipi = new Dictionary<string, ulong>();
            var file = new Dictionary<string, ulong>();
            ulong tutto = 0;
            foreach (var pacco in report.packedAssets)
                foreach (var c in pacco.contents)
                {
                    Somma(cartelle, Cartella(c.sourceAssetPath), c.packedSize);
                    Somma(tipi, c.type != null ? c.type.Name : "?", c.packedSize);
                    Somma(file, string.IsNullOrEmpty(c.sourceAssetPath) ? "(Unity)" : c.sourceAssetPath, c.packedSize);
                    tutto += c.packedSize;
                }
            righe.AppendLine($"Contenuto prima della compressione: {tutto / 1048576.0:0} MB");
            Elenco(righe, "Per cartella", cartelle, 40);
            Elenco(righe, "Per tipo", tipi, 15);
            Elenco(righe, "I 40 file più pesanti", file, 40);
            return righe.ToString();
        }

        static void Somma(Dictionary<string, ulong> d, string chiave, ulong peso)
        {
            d.TryGetValue(chiave, out ulong finora);
            d[chiave] = finora + peso;
        }

        static void Elenco(StringBuilder righe, string titolo, Dictionary<string, ulong> d, int quanti)
        {
            var lista = new List<KeyValuePair<string, ulong>>(d);
            lista.Sort((a, b) => b.Value.CompareTo(a.Value));
            righe.AppendLine(titolo + ":");
            for (int i = 0; i < lista.Count && i < quanti; i++)
                righe.AppendLine($"  {lista[i].Value / 1048576.0,8:0.0} MB  {lista[i].Key}");
        }

        /// <summary>La cartella a cui si addebita un file: quelle di Resources/Salento una per una, i modelli e le loro immagini a parte.</summary>
        static string Cartella(string path)
        {
            const string R = "Assets/Salento/Resources/Salento/", S = "Assets/Salento/";
            if (string.IsNullOrEmpty(path)) return "(Unity)";
            if (path.StartsWith(R))
            {
                int fine = path.IndexOf('/', R.Length);
                return fine < 0 ? "Resources (file sciolti)" : "Resources/" + path.Substring(R.Length, fine - R.Length);
            }
            if (path.StartsWith(S))
            {
                int fine = path.IndexOf('/', S.Length);
                string nome = fine < 0 ? "(file sciolti)" : path.Substring(S.Length, fine - S.Length);
                return nome == "Modelli" && path.Contains(".fbm/") ? "Modelli (immagini)" : nome;
            }
            int taglio = path.IndexOf('/', path.IndexOf('/') + 1);
            return taglio < 0 ? path : path.Substring(0, taglio);
        }

        [MenuItem(MenuProva)]
        static void Prova()
        {
            bool acceso = PlayerPrefs.GetInt(Salento.Core.Cellulare.Chiave, 0) != 1;
            PlayerPrefs.SetInt(Salento.Core.Cellulare.Chiave, acceso ? 1 : 0);
            PlayerPrefs.Save();
            Debug.Log(acceso
                ? "[Salento] Livello Cellulare acceso: dal prossimo Play il gioco gira come sul telefono (le immagini restano quelle del PC)."
                : "[Salento] Livello Cellulare spento: dal prossimo Play il gioco torna quello del PC.");
        }

        [MenuItem(MenuProva, true)]
        static bool ProvaSpunta()
        {
            UnityEditor.Menu.SetChecked(MenuProva, PlayerPrefs.GetInt(Salento.Core.Cellulare.Chiave, 0) == 1);
            return !EditorApplication.isPlaying;
        }
    }

    /// <summary>
    /// Nel cloud di Unity (Docs/Salento/PROVE_CLOUD.md) nessuno passa dal menu: il peso finisce nel log della costruzione,
    /// nelle righe dopo "[Costruzione] peso". Vale anche per l'eseguibile Windows.
    /// </summary>
    public class PesoDelPacchetto : IPostprocessBuildWithReport
    {
        public int callbackOrder => 10;

        public void OnPostprocessBuild(BuildReport report) =>
            Debug.Log("[Costruzione] peso (" + report.summary.platform + ")\n" + PacchettoAndroid.Dettaglio(report));
    }
}
