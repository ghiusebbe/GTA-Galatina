using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Geo
{
    // Strutture dati lette da Resources/Salento/world.json con JsonUtility.
    // JsonUtility non supporta dizionari né polimorfismo: per questo tutto è "piatto".

    [Serializable]
    public class LatLon
    {
        public double lat;
        public double lon;
    }

    /// <summary>
    /// Quanto è grande un paese: un cerchio attorno al centro, più eventuali "lobi" (x, y, raggio) dove il paese vero ne
    /// esce e attorno c'è solo mare. Un lobo è tutto centro storico. Stessi conti di Tools/zona.py.
    /// </summary>
    public static class Zona
    {
        /// <summary>Metri fuori dal paese (negativo = dentro) di un punto misurato dal centro.</summary>
        public static float Fuori(float raggio, List<float> lobi, Vector2 p)
        {
            float f = p.magnitude - raggio;
            for (int i = 0; lobi != null && i + 2 < lobi.Count; i += 3) f = Mathf.Min(f, (p - new Vector2(lobi[i], lobi[i + 1])).magnitude - lobi[i + 2]);
            return f;
        }

        /// <summary>0 al centro, 1 al bordo del cerchio; sotto 0,45-0,52 è centro storico, e un lobo lo è tutto, tranne con "lobiModerni" (il quartiere
        /// della stazione: lì il bordo del cerchio non conta). "moderno": niente centro storico.</summary>
        public static float Norma(float raggio, List<float> lobi, Vector2 p, bool moderno = false, bool lobiModerni = false)
        {
            float n = p.magnitude / raggio;
            for (int i = 0; lobi != null && i + 2 < lobi.Count; i += 3)
            {
                float d = (p - new Vector2(lobi[i], lobi[i + 1])).magnitude;
                if (d < lobi[i + 2]) n = Mathf.Min(n, lobiModerni ? 0.75f + 0.25f * d / lobi[i + 2] : 0.5f * d / lobi[i + 2]);
            }
            return moderno ? Mathf.Max(0.6f, n) : n;
        }

        /// <summary>Quanto è lontano dal centro il punto più lontano del paese.</summary>
        public static float Massimo(float raggio, List<float> lobi)
        {
            for (int i = 0; lobi != null && i + 2 < lobi.Count; i += 3) raggio = Mathf.Max(raggio, new Vector2(lobi[i], lobi[i + 1]).magnitude + lobi[i + 2]);
            return raggio;
        }
    }

    [Serializable]
    public class TownData
    {
        public string id;
        public string name;          // nome italiano
        public string dialectName;   // nome in dialetto salentino (facoltativo)
        public double lat;
        public double lon;
        /// <summary>Raggio dell'abitato in metri (scala reale, non scalata).</summary>
        public float radius = 200f;
        /// <summary>Altri cerchi (x, y, raggio in metri dal centro) dove il paese vero esce dal primo: Gallipoli vecchia.</summary>
        public List<float> lobi = new List<float>();
        /// <summary>true = i lobi sono quartieri moderni, non centro storico (stazioni di Tuglie e Salice).</summary>
        public bool lobiModerni;
        /// <summary>0..1: quanto è fitto il centro storico.</summary>
        public float density = 0.7f;
        /// <summary>true se la città si affaccia sul mare (genera un porticciolo).</summary>
        public bool coastal;
        /// <summary>Una marina senza centro antico: vie d'asfalto con le strisce dappertutto, niente chianche.</summary>
        public bool moderno;
        /// <summary>Località con un nome proprio dentro la stessa zona (Santa Maria al Bagno e Santa Caterina); vuoto = il paese è uno solo.</summary>
        public List<FrazioneData> frazioni = new List<FrazioneData>();

        /// <summary>La località più vicina a un punto (metri dal centro del paese), o null se il paese è uno solo.</summary>
        public FrazioneData Frazione(Vector2 dalCentro)
        {
            FrazioneData vicina = null;
            float min = float.MaxValue;
            for (int i = 0; frazioni != null && i < frazioni.Count; i++)
            {
                float d = (dalCentro - new Vector2(frazioni[i].x, frazioni[i].y)).sqrMagnitude;
                if (d < min) { min = d; vicina = frazioni[i]; }
            }
            return vicina;
        }
    }

    /// <summary>Una località dentro un paese: nome sullo schermo, sulla mappa e sui cartelli d'ingresso (Cartelli/paese_[id].png).</summary>
    [Serializable]
    public class FrazioneData
    {
        public string id;
        public string name;
        public string dialectName;
        /// <summary>Centro (est, nord) e raggio in metri veri, dal centro del paese.</summary>
        public float x, y, radius = 200f;
    }

    [Serializable]
    public class RoadData
    {
        public string id;
        public string name;
        /// <summary>"superstrada" (due carreggiate), "statale", "provinciale", "litoranea", "sterrata"</summary>
        public string kind = "provinciale";
        public float width = 9f;
        /// <summary>Sequenza di città (id) attraversate dalla strada.</summary>
        public List<string> towns = new List<string>();
    }

    [Serializable]
    public class PoiData
    {
        public string id;
        public string name;
        /// <summary>Città di riferimento. Se impostata, la posizione è relativa al centro della città a scala reale.</summary>
        public string town;
        /// <summary>Se lat/lon != 0 vengono usate (relative alla città se 'town' è impostata).</summary>
        public double lat;
        public double lon;
        /// <summary>Spostamento in metri (x = est, y = nord) rispetto al centro città o alla posizione lat/lon.</summary>
        public Vector2 offset;
        /// <summary>Tipo di edificio speciale: chiesa, basilica, guglia, castello, faro, stazione, pasticceria, masseria, porto, piazza, frantoio, cava, ""</summary>
        public string landmark;
        /// <summary>Modello 3D condiviso fra più luoghi (Resources/Salento/Landmarks/&lt;modello&gt;); vuoto = quello con l'id del luogo.</summary>
        public string modello;
        public string NomeModello => string.IsNullOrEmpty(modello) ? id : modello;
        /// <summary>Raggio lasciato libero da edifici procedurali.</summary>
        public float clearRadius = 14f;
        /// <summary>Colore principale (es. tenda del negozio), formato "#rrggbb".</summary>
        public string color;
        // Insegna composta dal gioco (locali generati da Tools/genera_negozi.py senza immagine PNG)
        /// <summary>Negozio in cui si entra con l'auto dalla serranda (officine): vedi OfficinaGarage.</summary>
        public bool garage;
        public string signNome;
        public string signTitolo;
        public string signMotto;
        /// <summary>Colore del testo dell'insegna, "#rrggbb".</summary>
        public string signTesto;
        /// <summary>Indice dell'icona in Resources/Salento/Insegne/_icone.png (griglia 8x4).</summary>
        public int icon;
        /// <summary>Rotazione in più per il modello 3D, se in Unity risulta girato (gradi).</summary>
        public float modelYaw;
        /// <summary>Attorno al modello il terreno è già quello misurato, coi suoi muri (il porto di Castro): non lo si spiana.</summary>
        public bool terrenoVero;
        /// <summary>Verso della facciata: 0 = sud, 90 = ovest, 180 = nord, 270 = est.</summary>
        public float heading;
        /// <summary>Alberi e arredi della libreria (Resources/Salento/Props) messi attorno al modello 3D:
        /// "nome:x,z[,scala[,giro[,su]]]" separati da ';' (x = est, z = nord, in metri dal punto del luogo; giro in gradi, a caso se
        /// manca; su = metri sopra il terreno, per un'aiuola o una roccia del modello). Es. "pino_1:7.4,7.4;leccio_2:-6,3,0.9".</summary>
        public string arredi;
        /// <summary>Muretti a secco attorno al luogo: spezzate "x,z;x,z;..." separate da '|', nelle stesse coordinate di 'arredi'.
        /// Sono quelli delle strade (Muretto): pietre vere da vicino, collisione, si scavalcano.</summary>
        public string muretti;
        /// <summary>Come cambia il luogo con la storia (World/CambiLuogo.cs): cose che ci sono solo prima o solo dopo una missione.</summary>
        public List<CambioLuogo> cambi = new List<CambioLuogo>();
        /// <summary>Sagoma da tenere libera oltre al cerchio di clearRadius, per i luoghi larghi e non tondi (un parco):
        /// "x,z;x,z;..." in metri dal punto del luogo (x = est, z = nord). Dentro niente alberi, arredi o edifici automatici.</summary>
        public string clearArea;
        /// <summary>Solo modelli della libreria (Props): il modello sta tutto alla quota del suo punto e solo i piedi seguono il terreno,
        /// come i palazzi. Senza, ogni pezzo segue il terreno per conto suo: giusto per una tettoia lunga, non per una torre.</summary>
        public bool rigido;
        /// <summary>Pianta che i pedoni aggirano, "x,z;x,z;..." come clearArea. Senza, vale il riquadro che contiene il modello: per una
        /// pianta a L (una scalinata lungo due lati di una piazza) chiuderebbe tutta la piazza. Più pezzi si separano con "|" (le due spalle di una porta: in mezzo si cammina).</summary>
        public string ingombro;
        /// <summary>Scavo nel terreno (fossato di un castello): sagoma "x,z;x,z;..." in metri dal punto del luogo (x = est, z = nord).
        /// Dentro la sagoma la terra e la pavimentazione del paese non vengono stese: fondo e pareti li porta il modello 3D,
        /// che deve anche coprire con un bordo di 3,5 m lo scalino irregolare (fino a 3 m) che resta attorno al buco.</summary>
        public string scavo;
        /// <summary>Faro acceso di notte: la luce che gira in cima al modello 3D (LuceFaro).</summary>
        public FaroData faro;
        /// <summary>Acqua che si muove dentro la vasca di un modello (zampilli, spruzzi, suono, fari di notte): vedi World/Fontana.cs.</summary>
        public FontanaData fontana;
        /// <summary>Locale in cui si entra a piedi: la stanza, le lampade, la gente, il banco (vedi World/Interno.cs).</summary>
        public InternoData interno;
        /// <summary>Cascata che si apre a orari fissi, con l'acqua in un pezzo della libreria: vedi World/Cascata.cs.</summary>
        public CascataData cascata;
        /// <summary>Laghetto a quota sua, dove si nuota (World/Laghi.cs). Il fondo e le rive li porta il modello 3D.</summary>
        public LagoData lago;
    }

    [Serializable]
    public class LagoData
    {
        /// <summary>Riva, "x,z;x,z;..." in metri dal punto del luogo, come "scavo".</summary>
        public string giro;
        /// <summary>Quota dell'acqua in metri rispetto al terreno nel punto del luogo (negativa = più in basso).</summary>
        public float quota;
    }

    /// <summary>Un cambiamento del luogo legato a una missione. "prima" e "dopo" si scrivono come "arredi"; "fuochi" sono i punti
    /// "x,z[,forza]" separati da ';' che il passo "incendio" della missione accende (forza 0-1).</summary>
    [Serializable]
    public class CambioLuogo
    {
        public string missione;
        public string prima;
        public string dopo;
        public string fuochi;
    }

    [Serializable]
    public class FaroData
    {
        /// <summary>Centro della lanterna nelle coordinate del modello, in metri (x = destra guardando la facciata, y = altezza, z = dietro).</summary>
        public Vector3 luce;
        /// <summary>Secondi dopo cui il ritmo ricomincia, come nel faro vero; 0 = nessuna luce.</summary>
        public float periodo;
        /// <summary>Quanti lampi in ogni periodo (Leuca: 3 ogni 15 secondi).</summary>
        public int lampi = 1;
        /// <summary>Luce fissa, che non gira: secondi in cui resta accesa in ogni periodo. 0 = gira.</summary>
        public float acceso;
    }

    /// <summary>Acqua che scorre solo a certe ore. Punti in metri nel modello: x = est, y = altezza, z = nord.</summary>
    [Serializable]
    public class CascataData
    {
        /// <summary>Pezzo della libreria (Resources/Salento/Props) con le forme dell'acqua: materiali "ferma", "schiuma", "velo" e "bolle".</summary>
        public string acqua;
        /// <summary>Ora di apertura e di chiusura, da 0 a 24 (20.5 = le otto e mezza di sera).</summary>
        public float dalle, alle;
        /// <summary>Fari colorati, accesi di notte quando l'acqua scorre: "x,y,z;...", dalla sorgente in giù. Il rumore segue questa linea.</summary>
        public string fari;
        /// <summary>Dove l'acqua batte e schizza: "x,y,z,larghezza;...".</summary>
        public string tonfi;
    }

    /// <summary>L'interno di un locale. Coordinate di 'arredi': x = a destra guardando la facciata, z = verso il fondo, in metri dal punto del luogo;
    /// altezze dal terreno. Muri e mobili li porta il modello 3D.</summary>
    [Serializable]
    public class InternoData
    {
        /// <summary>"x0,x1,z0,z1,pavimento,soffitto": con la telecamera qui dentro il sole si abbassa. Vuoto = il luogo non ha un interno.
        /// Più stanze separate da ';': la gente e il banco stanno sul pavimento della prima che li contiene.</summary>
        public string stanza;
        /// <summary>Lampade: "x,altezza,z" separate da ';'. Una o due per stanza: ne restano accese quattro alla volta, le più vicine.</summary>
        public string luci;
        /// <summary>Quanto arriva la luce di ogni lampada, in metri.</summary>
        public float raggio = 6.5f;
        /// <summary>Chi ci sta: "modello[/riserva]:x,z,giro[,seduto]" separati da ';'. giro: 0 = guarda verso il fondo, 180 = verso la strada.
        /// riserva = chi lo sostituisce se il giocatore è lui. Seduto: il punto è quello dei piedi, la sedia sta 33 cm più dietro.</summary>
        public string persone;
        /// <summary>Missioni (id separati da ',') durante le quali non c'è nessuno di 'persone'.</summary>
        public string vuoto;
        /// <summary>Dove ci si mette per ordinare, "x,z": il cerchio del locale sta qui e non fuori dalla porta.</summary>
        public string banco;
        /// <summary>Dove ci si mette per sedersi a briscola, "x,z".</summary>
        public string briscola;
    }

    /// <summary>Misure in metri nel modello del luogo: x = a destra guardando la facciata, d = verso chi guarda, altezze da terra.</summary>
    [Serializable]
    public class FontanaData
    {
        /// <summary>Raggio della vasca tonda, al filo interno del muro. 0 = il luogo non ha una fontana.</summary>
        public float raggio;
        /// <summary>Contorno dell'acqua per le vasche non tonde: "x,d;x,d;..." in giro, visto dal centro senza angoli nascosti. Vuoto = disco di "raggio".</summary>
        public string specchio;
        /// <summary>Altezza del pelo dell'acqua.</summary>
        public float acqua;
        /// <summary>Punti degli ugelli: "x,d;x,d;...".</summary>
        public string getti;
        /// <summary>Altezza della bocca degli ugelli.</summary>
        public float ugello;
        /// <summary>Quanto sale il getto sopra la bocca.</summary>
        public float alto = 0.3f;
        /// <summary>Raggio del cerchio in cui il getto, aprendosi a calice, ricade nell'acqua.</summary>
        public float largo = 0.35f;
        /// <summary>Fari sott'acqua, accesi di notte: "x,d,raggio dell'alone;...". Il primo fa anche luce sulla statua.</summary>
        public string fari;
    }

    [Serializable]
    public class SalentoWorldData
    {
        public string name;
        /// <summary>Origine della proiezione (centro di Galatina).</summary>
        public LatLon origin;
        /// <summary>Scala geografica: 1 = dimensioni reali. Le città sono comunque generate a scala reale.</summary>
        public float mapScale = 0.25f;
        /// <summary>Mappa stirata attorno all'origine (Galatina): vedi GeoProjection.Accorcia.</summary>
        public float mapPush;
        public float mapPushRadius = 1f;
        public string startPoi;
        public List<LatLon> coastline = new List<LatLon>();
        public List<TownData> towns = new List<TownData>();
        public List<RoadData> roads = new List<RoadData>();
        public List<PoiData> pois = new List<PoiData>();

        public TownData GetTown(string id) => towns.Find(t => t.id == id);
        public PoiData GetPoi(string id) => pois.Find(p => p.id == id);

        public static SalentoWorldData LoadFromResources(string path = "Salento/world")
        {
            var textAsset = Resources.Load<TextAsset>(path);
            if (textAsset == null)
                throw new Exception($"Salento: file '{path}' non trovato in Resources");
            var data = JsonUtility.FromJson<SalentoWorldData>(textAsset.text);

            // locali inventati generati da Tools/genera_negozi.py
            var shops = Resources.Load<TextAsset>("Salento/negozi");
            if (shops != null)
            {
                var list = JsonUtility.FromJson<PoiList>(shops.text);
                if (list?.pois != null)
                    foreach (var p in list.pois)
                        if (data.GetPoi(p.id) == null)
                            data.pois.Add(p);
            }
            return data;
        }
    }

    [Serializable]
    public class PoiList
    {
        public List<PoiData> pois = new List<PoiData>();
    }
}
