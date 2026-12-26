using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Il livello "Cellulare": lo stesso gioco e gli stessi dati, più leggero da disegnare. Si accende da solo su telefono e
    /// tablet; sul PC si prova dal menu Salento > Prova il livello Cellulare, o avviando il gioco con -cellulare.
    /// Si decide una volta, prima che nasca il mondo: cambiarlo a partita avviata non rifà le case già costruite.
    /// Le regole stanno qui e nel livello di qualità "Cellulare" (Project Settings > Quality): ombre corte e dure, niente
    /// filtro anisotropo. Chi ha un numero che sul telefono deve essere più basso lo chiede qui, come <see cref="Vista"/>.
    /// Le immagini più piccole sono un'altra cosa: le fa Editor/ImmaginiCellulare.cs quando si prepara il pacchetto.
    /// </summary>
    public static class Cellulare
    {
        /// <summary>PlayerPrefs: 1 = livello Cellulare anche sul PC (lo scrive il menu Salento).</summary>
        public const string Chiave = "salento_cellulare";
        /// <summary>Nome del livello in Project Settings > Quality.</summary>
        public const string Livello = "Cellulare";

        public static bool Attivo { get; private set; }

        /// <summary>Righe dell'immagine del mondo (PsxLook): 480 come la PS2. Il primo Fortnite per telefoni stava fra 450 e 720.</summary>
        public const int Righe = 480;
        /// <summary>Campioni della lisciatura dei bordi sul telefono (sul PC 4).</summary>
        public const int Bordi = 2;
        /// <summary>Fotogrammi al secondo sul telefono: fermi a 30 scalda meno e la batteria dura.</summary>
        public const int Fotogrammi = 30;

        /// <summary>Quanto si accorcia la nebbia, e con lei la distanza a cui si disegna (di giorno da 900 a 600 m).</summary>
        public static float Vista => Attivo ? 0.67f : 1f;
        /// <summary>Fin dove si disegnano i dettagli delle case (balconi, cornici, insegne): oltre resta il pezzo a tinte piatte.</summary>
        public static float Dettagli => Attivo ? 200f : 320f;
        /// <summary>Lampioni che fanno luce vera attorno a chi gioca (gli altri restano accesi ma non illuminano).</summary>
        public static int Lampioni => Attivo ? 3 : 6;

        static int s_livelloDiPrima = -1;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Avvia()
        {
            bool telefono = Application.isMobilePlatform;
            Attivo = telefono || PlayerPrefs.GetInt(Chiave, 0) == 1
                || System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-cellulare") >= 0;
            if (!Attivo) return;

            int livello = System.Array.IndexOf(QualitySettings.names, Livello);
            if (livello < 0) Debug.LogWarning("[Salento] Manca il livello di qualità \"" + Livello + "\": resta quello di adesso");
            else if (livello != QualitySettings.GetQualityLevel())
            {
                s_livelloDiPrima = QualitySettings.GetQualityLevel();
                QualitySettings.SetQualityLevel(livello, true);
            }
            if (telefono)
            {
                QualitySettings.vSyncCount = 0;
                Application.targetFrameRate = Fotogrammi;
                Screen.sleepTimeout = SleepTimeout.NeverSleep;   // guidando col pad non si tocca lo schermo: non deve spegnersi
            }
            else
            {
                // prova sul PC: nell'editor il livello scelto resterebbe anche dopo il Play
                Application.quitting -= RimettiLivello;
                Application.quitting += RimettiLivello;
            }
            Debug.Log("[Salento] Livello Cellulare acceso");
        }

        static void RimettiLivello()
        {
            if (s_livelloDiPrima >= 0) QualitySettings.SetQualityLevel(s_livelloDiPrima, true);
            s_livelloDiPrima = -1;
        }
    }
}
