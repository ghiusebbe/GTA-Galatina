using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// I pezzi che vende l'officina di Don Mimmo, da Resources/Salento/modifiche.json: categorie, nomi, prezzi, chi esclude chi, per quali auto.
    /// Lo leggono l'officina (OfficinaModShop), chi li monta (ModificheAuto) e chi ne fa le forme (Tools/modifiche_veicoli.py).
    /// </summary>
    public static class CatalogoOfficina
    {
        [Serializable]
        public sealed class Categoria
        {
            public string id, titolo;
            public float yaw, pitch, dist;      // telecamera: yaw 0 = dietro l'auto, 180 = davanti
            public float[] guarda;              // punto guardato, in frazioni di larghezza, altezza e lunghezza
        }

        [Serializable]
        public sealed class Pezzo
        {
            public string id, categoria, nome, dice;
            public int prezzo;
            public string gruppo;               // dello stesso gruppo se ne monta uno alla volta
            public string[] forme;              // i pezzi del file di cui è fatto; se manca, il suo id
            public float[] tinta;               // colore suo; se manca, la vernice dell'auto
            public int[] modelli;               // solo per queste auto; se manca, per tutte quelle su cui sta
            public bool ruota;                  // ruota intera, da cerchi.bytes
            public bool pellicola;              // adesivo: niente ombra, e da lontano non si disegna

            public bool HaTinta => tinta != null && tinta.Length == 3;
            public Color Tinta => new Color(tinta[0], tinta[1], tinta[2]);
            public bool Per(int model) => modelli == null || modelli.Length == 0 || Array.IndexOf(modelli, model) >= 0;
        }

        /// <summary>Una modifica standard, uguale per ogni mezzo: motore, freni, vetri... Livello 0 = di serie.</summary>
        [Serializable]
        public sealed class Elaborazione
        {
            public string id, nome;
            public bool scelta;                 // le voci sono alternative (vetri, fari, clacson); se no si comprano in fila e gli effetti si sommano
            public Livello[] livelli;
        }

        /// <summary>Gli effetti sono frazioni in più rispetto al mezzo di serie, salvo dove è scritto.</summary>
        [Serializable]
        public sealed class Livello
        {
            public string nome, dice;
            public int prezzo;
            public float coppia, velocita, presa, tenuta, frenata, molla;
            public float corsa, urti;           // frazioni in meno: corsa delle sospensioni, danno degli urti
            public float baricentro, vita;      // metri più in basso, punti in più
            public float[] vetro;               // r, g, b, metallo, lucido
            public float[] fari;                // r, g, b, forza
            public string suono;                // clip di SalentoAudio
        }

        [Serializable]
        sealed class Dati
        {
            public Elaborazione[] elaborazioni;
            public Categoria[] categorie;
            public Pezzo[] pezzi;
            public int[] vietate;
        }

        /// <summary>Gruppo degli alettoni: fra loro c'è anche quello di serie del modello, che sta nell'FBX.</summary>
        public const string Alettone = "alettone", Neon = "neon";

        static Dati s_dati;
        static Dictionary<string, Pezzo> s_perId;

        public static Categoria[] Categorie { get { Leggi(); return s_dati.categorie; } }
        public static Pezzo[] Pezzi { get { Leggi(); return s_dati.pezzi; } }
        public static Elaborazione[] Elaborazioni { get { Leggi(); return s_dati.elaborazioni; } }

        public static Elaborazione TrovaElaborazione(string id)
        {
            foreach (var e in Elaborazioni) if (e.id == id) return e;
            return null;
        }

        /// <summary>Mezzi di servizio (carabinieri, polizia, vigili del fuoco, ambulanza, taxi): in officina si riparano e basta, niente pezzi, vernice o elaborazioni.</summary>
        public static bool Vietata(int model)
        {
            Leggi();
            return Array.IndexOf(s_dati.vietate, model) >= 0;
        }

        public static Pezzo Trova(string id)
        {
            Leggi();
            return id != null && s_perId.TryGetValue(id, out var p) ? p : null;
        }

        static void Leggi()
        {
            if (s_dati != null) return;
            var ta = Resources.Load<TextAsset>("Salento/modifiche");
            var d = ta != null ? JsonUtility.FromJson<Dati>(ta.text) : null;
            if (d == null) { d = new Dati(); Debug.LogWarning("[Salento] modifiche.json non c'è: l'officina non ha pezzi da vendere"); }
            if (d.categorie == null) d.categorie = new Categoria[0];
            if (d.pezzi == null) d.pezzi = new Pezzo[0];
            if (d.vietate == null) d.vietate = new int[0];
            if (d.elaborazioni == null) d.elaborazioni = new Elaborazione[0];
            s_perId = new Dictionary<string, Pezzo>();
            foreach (var p in d.pezzi)
            {
                if (p.forme == null || p.forme.Length == 0) p.forme = new[] { p.id };
                s_perId[p.id] = p;
            }
            s_dati = d;
        }
    }
}
