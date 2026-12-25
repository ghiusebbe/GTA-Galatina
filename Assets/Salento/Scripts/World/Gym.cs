using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// La Gym: una piccola mappa di stanze dove si prova una cosa del gioco alla volta (Docs/Salento/GYM.md). Prende il posto del Salento
    /// per tutta la partita: ci si entra e se ne esce riavviando il gioco, così i costruttori del mondo ripartono sempre puliti.
    /// Le stanze stanno in Resources/Salento/gym.json, scritto da Tools/genera_gym.py; qui c'è come si leggono, in Gym.Costruzione.cs la
    /// geometria, in SalentoWorld.Gym.cs il mondo, in Missions/GymStanze.cs quello che nelle stanze succede.
    /// </summary>
    public static partial class Gym
    {
        /// <summary>L'argomento con cui parte il gioco compilato: "SalentoStories.exe -gym".</summary>
        public const string Argomento = "-gym";
        /// <summary>Nell'editor: la prossima volta che si preme Play si va nella Gym (SessionState, lo scrive GymEditor).</summary>
        public const string ChiaveEditor = "Salento.Gym", ChiaveRiparti = "Salento.Gym.Riparti";
        /// <summary>Il "paese" della Gym in SalentoWorldData, e il punto da cui si parte.</summary>
        public const string Id = "gym";
        /// <summary>La stanza 8: un paese vero, piccolo, nel formato degli altri (Resources/Salento/gym_paesino.json).</summary>
        public const string Paesino = "gym_paesino";

        /// <summary>Si sta giocando nella Gym. Si decide all'avvio e non cambia più.</summary>
        public static bool Attiva => s_attiva && Application.isPlaying;      // finito il Play, l'editor torna a lavorare sul Salento
        static bool s_attiva;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Decidi()
        {
#if UNITY_EDITOR
            s_attiva = UnityEditor.SessionState.GetBool(ChiaveEditor, false);
#else
            s_attiva = Array.IndexOf(Environment.GetCommandLineArgs(), Argomento) >= 0;
#endif
            s_dati = null;
            s_oggetti.Clear();
        }

        /// <summary>Chiude il gioco e lo riapre nella Gym (o nel Salento). Falso se non ci riesce: allora non si chiude niente.</summary>
        public static bool Riavvia(bool gym)
        {
            PlayerPrefs.Save();
#if UNITY_EDITOR
            UnityEditor.SessionState.SetInt(ChiaveRiparti, gym ? 1 : 2);      // se ne accorge GymEditor quando il Play è finito
            UnityEditor.EditorApplication.isPlaying = false;
            return true;
#else
            try
            {
                string exe = System.Diagnostics.Process.GetCurrentProcess().MainModule.FileName;
                System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo(exe, gym ? Argomento : "")
                {
                    UseShellExecute = false, WorkingDirectory = System.IO.Path.GetDirectoryName(exe),
                });
            }
            catch (Exception e)
            {
                Debug.LogError("[Gym] Il gioco non si riavvia da solo: " + e.Message);
                return false;
            }
            Application.Quit();
            return true;
#endif
        }

        // ------------------------------------------------------------------ gym.json: ogni campo è spiegato in cima a Tools/genera_gym.py

        [Serializable]
        public class Dati
        {
            public List<Stanza> stanze = new List<Stanza>();
            public List<Strada> strade = new List<Strada>();
            public List<Pezzo> pezzi = new List<Pezzo>();
            public List<Scritta> scritte = new List<Scritta>();
            public List<Arredo> arredi = new List<Arredo>();
            public List<Mezzo> mezzi = new List<Mezzo>();
            public List<Nemico> nemici = new List<Nemico>();
            public List<Barca> barche = new List<Barca>();
            public List<Persona> persone = new List<Persona>();
            public List<Luogo> luoghi = new List<Luogo>();
            public List<Costa> coste = new List<Costa>();
            public List<Prova> prove = new List<Prova>();
        }

        [Serializable]
        public class Stanza
        {
            public string id, nome, cosa;
            public int numero, tappa;
            /// <summary>x0, z0, x1, z1.</summary>
            public float[] riquadro;
            /// <summary>x, z, angolo: dove si compare scegliendola dal pannello.</summary>
            public float[] arrivo;

            public Vector3 Arrivo => new Vector3(arrivo[0], Pavimento, arrivo[1]);
            public Quaternion Verso => Quaternion.Euler(0f, arrivo[2], 0f);
            public bool Dentro(Vector3 p, float margine = 0f) =>
                p.x > riquadro[0] - margine && p.z > riquadro[1] - margine && p.x < riquadro[2] + margine && p.z < riquadro[3] + margine;
        }

        [Serializable]
        public class Strada { public string id, tipo; public float larghezza; public float[] punti; }

        [Serializable]
        public class Pezzo
        {
            /// <summary>stanza, forma (scatola, rampa, cilindro), materiale, gruppo (i pezzi che si muovono o cambiano colore insieme).</summary>
            public string s, f, m, g;
            /// <summary>centro della base, e misure secondo la forma.</summary>
            public float[] p, d;
            public float r;
        }

        [Serializable]
        public class Scritta { public string s, t, c; public float[] p; public float r, h; public bool terra; }

        [Serializable]
        public class Arredo { public string s, n; public float[] p; public float r; }

        [Serializable]
        public class Mezzo { public string s; public int model; public float[] p; public float r; }

        /// <summary>n = da quanti nemici in su compare (1, 3 o 5).</summary>
        [Serializable]
        public class Nemico { public string s; public float[] p; public float r; public int n; }

        [Serializable]
        public class Barca { public string s, kind; public float[] p; public float r; }

        /// <summary>Uno dei personaggi del camerino; con "v" è un manichino, cioè Uccio con quel vestito.</summary>
        [Serializable]
        public class Persona { public string s, v; public int model; public float[] p; public float r; }

        /// <summary>Un posto che le missioni finte chiamano per nome; se ha "missione" cambia quando quella lo incendia (World/CambiLuogo.cs).</summary>
        [Serializable]
        public class Luogo { public string id, missione, prima, dopo, fuochi; public float[] p; public float r; }

        /// <summary>Un pezzo di riva: il tipo è uno di quelli di Riva, i punti vanno da levante a ponente (la terra è a sinistra).</summary>
        [Serializable]
        public class Costa { public string tipo; public float[] punti; }

        /// <summary>Una misura: si passa da "da" a "a", e il gioco dice se è andata come ci si aspettava.</summary>
        [Serializable]
        public class Prova { public string id, s, tipo, unita; public float valore; public bool atteso; public float[] da, a; }

        /// <summary>Quanto è alto da terra il pavimento delle stanze.</summary>
        public const float Pavimento = 0.06f;

        static Dati s_dati;

        public static Dati Leggi()
        {
            if (s_dati != null) return s_dati;
            var ta = Resources.Load<TextAsset>("Salento/gym");
            if (ta == null) throw new Exception("Gym: manca Resources/Salento/gym.json (python3 Tools/genera_gym.py)");
            return s_dati = JsonUtility.FromJson<Dati>(ta.text);
        }

        public static Stanza Trova(string id) => Leggi().stanze.Find(s => s.id == id);
        /// <summary>Le stanze che nel gioco ci sono già; le altre nell'elenco si vedono ma non si aprono.</summary>
        public const int TappaFatta = 3;

        public static Vector3 V(float[] p) => new Vector3(p[0], p[1], p[2]);

        // ------------------------------------------------------------------ oggetti che si muovono o si accendono

        static readonly Dictionary<string, GameObject> s_oggetti = new Dictionary<string, GameObject>();
        /// <summary>I gruppi di pezzi che sono un oggetto a sé (lampade, sagome, coni), per nome del gruppo.</summary>
        public static IReadOnlyDictionary<string, GameObject> Oggetti => s_oggetti;
    }
}
