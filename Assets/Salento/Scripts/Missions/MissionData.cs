using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    // Le missioni sono file JSON in Resources/Salento/missions (uno per missione).
    // Formato documentato in Docs/Salento/MISSIONI.md.

    [Serializable]
    public class DialogueLine
    {
        public string speaker;
        public string text;
        /// <summary>Traduzione in italiano quando la battuta è in dialetto (mostrata sotto, più piccola).</summary>
        public string it;
        public float duration = 0f; // 0 = calcolata dalla lunghezza del testo
        /// <summary>Inquadratura: campo, spalle, primo, alto (vuoto = si alternano da sole).</summary>
        public string shot;
        /// <summary>Umore di chi parla: felice, triste, arrabbiato, sorpreso, paura, disperato, disgusto, boh (faccia e corpo).</summary>
        public string mood;
        /// <summary>Nota di recitazione del copione ("Ride", "Supplica"...): se manca il mood, l'umore si ricava da qui.</summary>
        public string nota;
        /// <summary>Cosa fanno i personaggi mentre si dice la battuta.</summary>
        public List<SceneAction> actions = new List<SceneAction>();

        /// <summary>Quanto resta a schermo: le battute secche ("Torino.") durano poco, le lunghe al massimo 9 s.</summary>
        public float Durata => duration > 0 ? duration : Mathf.Clamp(1.1f + (text?.Length ?? 0) * 0.06f, 1.5f, 9f);

        public bool AlTelefono => speaker != null && (speaker.Contains("(al telefono)") || speaker.Contains("(alla radio)"));
    }

    /// <summary>Un'azione in una scena: who/target = tag (o "Uccio"); act = cammina, corri, guarda, colpisci, calcia, spara,
    /// arma, sale, scende, andatura, oppure uno stato animato (Fuma, Telefono, Braccia, Gesticola, Guarda, Riparati, Atterrato...).</summary>
    [Serializable]
    public class SceneAction
    {
        public string who;
        public string act;
        public string target;
        /// <summary>Per cammina/corri: luogo + offset (x est, y nord); senza luogo l'offset è dalla posizione attuale.</summary>
        public string poi;
        public Vector2 offset;
        public int weapon = -1;
        /// <summary>Come cammina e sta fermo fino alla fine della scena: un id di andature.json (con qualunque act, o da sola con act "andatura").</summary>
        public string andatura;
    }

    /// <summary>Chi è chi nelle scene: il nome che compare in "speaker" e il tag del personaggio.</summary>
    [Serializable]
    public class CastEntry
    {
        public string name;
        public string tag;
    }

    [Serializable]
    public class MissionStep
    {
        /// <summary>
        /// dialogue, goto, spawnVehicle, enterVehicle, deliver, spawnPeds, killAll, protect, escape,
        /// wait, timer, clearTimer, setHour, giveWeapon, despawn, message, bet, heal, incendio, fuochiArtificio
        /// </summary>
        public string type;
        /// <summary>Obiettivo mostrato in alto sullo schermo.</summary>
        public string text;

        public string poi;
        public Vector2 offset;
        public float radius = 6f;
        public float heading;

        /// <summary>Etichetta con cui ritrovare veicoli/personaggi creati dalla missione.</summary>
        public string tag;
        /// <summary>Id modello di San Andreas (veicolo o personaggio). -1 = casuale.</summary>
        public int model = -1;
        public List<int> models = new List<int>();
        public int count = 1;
        /// <summary>Id modello dell'arma (es. 350 = lupara, 336 = mazza). -1 = nessuna.</summary>
        public int weapon = -1;
        /// <summary>Per spawnPeds: "hostile" (attaccano), "ally" (ti seguono), "idle" (stanno fermi).</summary>
        public string behaviour = "idle";
        /// <summary>Per spawnPeds: come camminano e stanno fermi (id di andature.json). Vuoto = quello di personaggi.json.</summary>
        public string andatura;
        /// <summary>Se true e il personaggio/veicolo con questo tag viene distrutto, la missione fallisce.</summary>
        public bool mustSurvive;
        /// <summary>Per spawnVehicle: chiuso a chiave, ci si sale solo dal passo enterVehicle con lo stesso tag in poi.</summary>
        public bool locked;

        /// <summary>Per goto/deliver: bisogna arrivare a bordo del veicolo con questo tag.</summary>
        public string vehicleTag;
        /// <summary>Per goto/deliver: tappa di passaggio, ci si passa senza fermarsi e chi è a bordo non scende.</summary>
        public bool passaggio;
        /// <summary>Durata (wait), limite di tempo (timer).</summary>
        public float seconds;
        public int hour = -1;
        public int minute;
        /// <summary>Per bet: puntata minima richiesta (es. 20 €). Per heal: punti vita da ripristinare (0 = pieno).</summary>
        public int minStake;
        public int amount;

        public List<DialogueLine> lines = new List<DialogueLine>();
    }

    [Serializable]
    public class MissionData
    {
        public string id;
        public int chapter;
        public string title;
        /// <summary>Titolo in dialetto, mostrato sotto quello italiano.</summary>
        public string dialectTitle;
        /// <summary>Chi dà la missione (mostrato sulla mappa e nel diario).</summary>
        public string giver;
        /// <summary>Dove si attiva la missione.</summary>
        public string startPoi;
        public Vector2 startOffset;
        public List<string> requires = new List<string>();
        /// <summary>Breve riassunto per il diario.</summary>
        public string summary;
        public List<MissionStep> steps = new List<MissionStep>();
        public List<CastEntry> cast = new List<CastEntry>();
        public int reward;
        /// <summary>Si può rifare (consegne, gare...): torna disponibile dopo ogni completamento.</summary>
        public bool repeatable;
        /// <summary>Con chi si gioca questa missione: 0 = Uccio (tutte quelle scritte finora), 7 = Gino. A fine missione torna chi era.</summary>
        public int playAs;
        /// <summary>Capitolo 0 = missione secondaria (non fa parte della storia).</summary>
        public bool IsSide => chapter <= 0;
        /// <summary>Testo finale mostrato al completamento.</summary>
        public string outro;
    }
}
