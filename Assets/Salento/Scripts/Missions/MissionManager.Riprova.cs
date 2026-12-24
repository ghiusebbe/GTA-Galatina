using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// "Riprova". Quando una missione comincia si segna com'era il gioco: il posto, l'ora, l'arma in mano, il mezzo del giocatore. Se fallisce
    /// si può ricominciare subito da lì, a schermo nero, senza passare da ospedale o caserma e senza rifare la strada fino a chi la dà.
    /// La schermata è in MissionHUD.Riprova.cs.
    /// </summary>
    public partial class MissionManager
    {
        /// <summary>Perché è fallita. Le figure sono in Hud/motivi.png, in quest'ordine (Tools/genera_hud.py motivi).</summary>
        public enum Causa { Morte, Arresto, Tempo, Veicolo, Persona }

        /// <summary>Com'è andata la missione appena fallita.</summary>
        public class Esito
        {
            public MissionData missione;
            public Causa causa;
            public string motivo, obiettivo;      // l'ultima cosa che c'era da fare
            public int fatti, obiettivi, tentativo;
            public float durata, quando;
            public Vector3 inizio;                // da dove si ricomincia, e come
            public float ora;
            public bool colMezzo;
        }

        class Inizio
        {
            public MissionData missione;
            public int tentativo, visto;          // visto: il passo più avanti a cui si è arrivati
            public Vector3 p;
            public Quaternion r;
            public float ora, da;
            public int arma;
            // il mezzo con cui il giocatore era arrivato
            public bool conMezzo, aBordo;
            public Car mezzo;
            public Vector3 mezzoP;
            public Quaternion mezzoR;
            public int modello, motore, rinforzo, assetto;
            public Color tinta, cerchi;
        }

        Inizio m_inizio;
        Car m_ultimoMezzo;
        bool m_vista, m_saltaScena;
        readonly List<GameObject> m_avanzi = new List<GameObject>();

        /// <summary>La missione fallita che si può riprovare. Null quando si è scelto, o se l'ha lasciata il giocatore.</summary>
        public Esito Fallita { get; private set; }
        /// <summary>Si sta tornando all'inizio della missione: lo schermo è nero.</summary>
        public bool Riprovo { get; private set; }
        /// <summary>La scena di adesso si era già vista a un tentativo prima: con un tasto solo la si salta tutta.</summary>
        public bool ScenaGiaVista => ActiveMission != null && m_vista;

        float m_nero;

        void SegnaInizio(MissionData mission, Ped ped)
        {
            bool ancora = m_inizio != null && m_inizio.missione == mission;
            if (Riprovo && ancora) { m_inizio.tentativo++; m_inizio.da = Time.time; return; }     // l'inizio resta quello vero
            var i = new Inizio { missione = mission, tentativo = ancora ? m_inizio.tentativo + 1 : 1, visto = ancora ? m_inizio.visto : 0, da = Time.time };
            i.p = ped.transform.position;
            i.r = Quaternion.Euler(0f, ped.transform.eulerAngles.y, 0f);
            i.arma = ped.Weapon;
            i.ora = SalentoAtmosphere.Instance != null ? SalentoAtmosphere.Instance.Hours : -1f;
            if (ped.IsInBoat || ped.IsInPlane) i.p = SalentoWorld.Instance.FindFreeSpot(i.p, 0.8f);

            var car = ped.CurrentVehicle != null ? ped.CurrentVehicle : m_ultimoMezzo;
            i.aBordo = car != null && car == ped.CurrentVehicle;
            // quello lasciato lì vicino vale lo stesso; quello di una missione appena finita no, sta per sparire
            if (car != null && !car.IsWrecked && (i.aBordo || (car.Driver == null && !m_avanzi.Contains(car.gameObject)
                && (car.transform.position - i.p).sqrMagnitude < 60f * 60f)))
            {
                i.conMezzo = true;
                i.mezzo = car;
                i.mezzoP = car.transform.position;
                i.mezzoR = car.transform.rotation;
                i.modello = car.Model;
                i.motore = car.TurboLevel; i.rinforzo = car.ArmorLevel; i.assetto = car.HandlingLevel;
                i.tinta = car.CurrentPaint; i.cerchi = car.CurrentWheelPaint;
            }
            m_inizio = i;
        }

        static bool Conta(MissionStep s) => !string.IsNullOrEmpty(s.text)
            && s.type is "goto" or "deliver" or "enterVehicle" or "killAll" or "protect" or "escape" or "chase" or "bet";

        /// <summary>Va chiamato prima delle pulizie: dopo, obiettivo e missione non ci sono più.</summary>
        Esito Racconta(string motivo, Causa causa)
        {
            var e = new Esito
            {
                missione = ActiveMission, causa = causa, motivo = motivo, obiettivo = CurrentObjective, quando = Time.time, durata = Time.time - m_inizio.da,
                tentativo = m_inizio.tentativo, inizio = m_inizio.p, ora = m_inizio.ora, colMezzo = m_inizio.conMezzo
            };
            var passi = ActiveMission.steps;
            for (int i = 0; i < passi.Count; i++)
            {
                if (!Conta(passi[i])) continue;
                e.obiettivi++;
                if (i < m_stepIndex) e.fatti++;
                // in mezzo a una scena non c'è un obiettivo: vale quello che veniva dopo
                if (string.IsNullOrEmpty(e.obiettivo) && i >= m_stepIndex) e.obiettivo = passi[i].text;
            }
            return e;
        }

        /// <summary>Il giocatore ci rinuncia: tutto va avanti come prima (ospedale e caserma compresi) e la missione resta sulla mappa.</summary>
        public void LasciaStare() => Fallita = null;

        public void Riprova()
        {
            if (Fallita == null || Riprovo || m_inizio == null || m_inizio.missione != Fallita.missione) return;
            Riprovo = true;
            m_quanti = "Tentativo " + (m_inizio.tentativo + 1);
            StartCoroutine(TornaAllInizio(m_inizio));
        }

        IEnumerator TornaAllInizio(Inizio i)
        {
            for (m_nero = 0f; m_nero < 1f; m_nero += Time.unscaledDeltaTime * 4f) yield return null;
            m_nero = 1f;
            yield return null;      // lo schermo nero si vede prima che il gioco si fermi a costruire il paese

            var world = SalentoWorld.Instance;
            Fallita = null;         // da qui il tempo riparte
            foreach (var go in m_avanzi) if (go != null) Destroy(go);
            m_avanzi.Clear();
            WantedSystem.ClearWanted(subito: true);
            SalentoGame.Riparti(i.p, i.r, i.arma);
            world.LoadTownsAround(i.p, 50f);
            Physics.SyncTransforms();
            if (i.conMezzo) RimettiMezzo(i);
            Sgombra(i.p, i.mezzo);
            if (i.ora >= 0f)
            {
                int minuti = Mathf.RoundToInt(i.ora * 60f);
                SalentoGame.SetHour(minuti / 60 % 24, minuti % 60);
            }

            // il giocatore nuovo lo mette SalentoGame al prossimo fotogramma
            for (float t = 0f; Ped.Instance == null && t < 3f; t += Time.unscaledDeltaTime) yield return null;
            var ped = Ped.Instance;
            if (ped != null && i.aBordo && i.mezzo != null) ped.EnterVehicle(i.mezzo);
            FollowCamera.Gira((i.aBordo ? i.mezzoR : i.r).eulerAngles.y);
            yield return new WaitForSecondsRealtime(0.9f);      // il tempo che attorno si riempia

            StartMission(i.missione);
            Riprovo = false;
            for (; m_nero > 0f; m_nero -= Time.unscaledDeltaTime * 2.5f) yield return null;
            m_nero = 0f;
        }

        /// <summary>Il mezzo del giocatore torna dov'era, riparato. Se nel frattempo è bruciato, sparito o l'ha preso un altro, ne arriva uno uguale.</summary>
        void RimettiMezzo(Inizio i)
        {
            Sgombra(i.mezzoP, i.mezzo);
            var car = i.mezzo;
            if (car != null && car.IsWrecked) { Destroy(car.gameObject); car = null; }
            if (car != null && car.Driver == null)
            {
                car.transform.SetPositionAndRotation(i.mezzoP, i.mezzoR);
                if (car.RigidBody != null)
                {
                    car.RigidBody.position = i.mezzoP;
                    car.RigidBody.rotation = i.mezzoR;
                    car.RigidBody.linearVelocity = Vector3.zero;
                    car.RigidBody.angularVelocity = Vector3.zero;
                }
                car.accelerator = car.steering = 0f;
                car.handBrake = true;
                car.Repair();
                Physics.SyncTransforms();
                return;
            }
            car = Car.Create(i.modello, i.mezzoP, i.mezzoR);
            if (i.motore > 0 || i.rinforzo > 0 || i.assetto > 0)
            {
                car.ApplyTuning(i.motore, i.rinforzo, i.assetto);
                Save.ApplySavedCarModules(car);
            }
            car.Paint(i.tinta);
            car.PaintWheels(i.cerchi);
            ParkedVehicles.Abbandonata(car);      // se la si lascia lontano non resta nel mondo per sempre
            i.mezzo = car;
        }

        /// <summary>Via le auto del traffico che intanto passano di lì.</summary>
        static void Sgombra(Vector3 p, Car tranne)
        {
            for (int i = Car.All.Count - 1; i >= 0; i--)
            {
                var car = Car.All[i];
                if (car != null && car != tranne && (car.transform.position - p).sqrMagnitude < 6f * 6f && car.GetComponent<TrafficDriver>() != null) Destroy(car.gameObject);
            }
        }

        void OnGUI()
        {
            if (m_nero <= 0f || !Hud.Adesso) return;
            GUI.depth = -1000;      // sopra a tutto
            float u = Hud.U, W = Screen.width, H = Screen.height;
            Menu.Tinta(new Rect(0f, 0f, W, H), new Color(0f, 0f, 0f, m_nero));
            if (m_inizio == null || !Riprovo) return;
            var tufo = Hud.Tufo; tufo.a = m_nero;
            var rosso = Hud.Rosso; rosso.a = m_nero;
            var m = m_inizio.missione;
            string sopra = string.IsNullOrEmpty(m.dialectTitle) ? m.title : m.dialectTitle;
            float penna = 46f * u;
            Hud.Riga(sopra, W * 0.5f, H * 0.5f - 60f * u, Mathf.Min(penna, penna * W * 0.85f / Mathf.Max(1f, Hud.LargaRiga(sopra, penna, Hud.Mano.Penna))), rosso, 0.5f, Hud.Mano.Penna);
            Hud.Scritta(m_quanti, W * 0.5f, H * 0.5f + 52f * u, 84f * u, tufo, 0.5f);
        }

        string m_quanti;      // "Tentativo 2"
    }
}
