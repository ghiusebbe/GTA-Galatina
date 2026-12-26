using System;
using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>Salvataggio della partita (missioni, soldi, attività, armi, moduli carrozzeria) in PlayerPrefs.</summary>
    [Serializable]
    public class SalentoSave
    {
        /// <summary>La Gym ha un salvataggio suo: quello che si fa lì non tocca la partita vera.</summary>
        static string Key => Salento.World.Gym.Attiva ? "salento_gym_v1" : "salento_save_v1";

        public List<string> completed = new List<string>();
        public int money = 50;

        // attività, negozi e collezionabili
        public int betsPlaced;
        public int betsWon;
        public int totalBetProfit;
        public int totalBriscolaProfit;
        public int pasticciottiEaten;
        public int maxHealthBonus;
        public int briscolaPlayed;
        public int briscolaWon;
        // patrunu: serate, soldi, bicchieri di mieru e volte che si è finiti a dormire sul tavolo
        public int patrunuPlayed, patrunuWon, totalPatrunuProfit, bicchieriMieru, sbornie;
        // elaborazioni dell'officina: le prime tre hanno il loro numero da sempre, le altre stanno in "elaborazioni" ("freni:2")
        public int carTurboLevel;
        public int carArmorLevel;
        public int carHandlingLevel;
        public List<string> elaborazioni = new List<string>();
        public int versioneOfficina;     // 0 = di quando i freni sportivi erano compresi nell'assetto
        public int carPaintIdx = -1;
        public int carWheelIdx = -1;
        public int bountiesCompleted;
        public int jobBestGara;          // corse a tempo tra paesi: tappe di fila
        public int jobBestApe;           // lavori ripetibili (SalentoJobs): livello massimo raggiunto
        // auto su commissione: la lista di Don Mimmo che si sta facendo, quante ne sono finite, auto portate e soldi presi
        public List<AutoCercata> listaAuto = new List<AutoCercata>();
        public int listeAuto, autoPortate, autoGuadagno;
        // cavallo di ritorno: auto ridate ai padroni, l'ultimo padrone capitato, l'auto nascosta in campagna
        public int autoRese;
        public string ultimoPadrone;
        public AutoNascosta nascosta = new AutoNascosta();
        public string uccioOutfit = "uccio";
        /// <summary>Con chi si gioca fuori dalle missioni: 0 = Uccio, 7 = Gino (dopo il finale).</summary>
        public int playerModel;
        public int equippedWeapon;
        public float savedHour = -1f;
        public List<int> ownedWeapons = new List<int>();
        public List<string> collectibles = new List<string>();
        // paesi e luoghi già visitati (per il logo che compare solo la prima volta)
        public List<string> visitedPlaces = new List<string>();

        // telefono: 0 suona, 1 vibra, 2 silenzioso; lo sfondo di Uccio e quello di Gino; le ultime chiamate, "chi|f o r|ora"
        public int suoneria, sfondo, sfondoGino = 1;
        public List<string> chiamate = new List<string>();

        // moduli estetici personalizzati in Officina Don Mimmo (es. "Mod_Opt_Spoiler:1", "Mod_Spoiler:0")
        public List<string> carModules = new List<string>();

        public bool IsCompleted(string id) => completed.Contains(id);
        public bool HasWeapon(int weaponId) => weaponId == 0 || (ownedWeapons != null && ownedWeapons.Contains(weaponId));
        public bool IsCollected(string id) => collectibles != null && collectibles.Contains(id);

        public void Complete(string id, int reward)
        {
            if (!completed.Contains(id)) completed.Add(id);
            money += reward;
            Store();
        }

        public bool TrySpend(int amount)
        {
            if (amount < 0 || money < amount) return false;
            money -= amount;
            Store();
            return true;
        }

        public void AddMoney(int amount)
        {
            money = Mathf.Max(0, money + amount);
            Store();
        }

        public void RecordBet(int stake, int payout)
        {
            betsPlaced++;
            if (payout > 0) betsWon++;
            totalBetProfit += payout - stake;
            if (payout > 0) money += payout;
            Store();
        }

        public void RecordBriscola(int stake, int payout, bool won)
        {
            briscolaPlayed++;
            if (won) briscolaWon++;
            totalBriscolaProfit += payout - stake;
            if (payout > 0) money += payout;
            Store();
        }

        public void RecordPatrunu(int stake, int payout, bool won, int bicchieri, bool crollato)
        {
            patrunuPlayed++;
            if (won) patrunuWon++;
            if (crollato) sbornie++;
            bicchieriMieru += bicchieri;
            totalPatrunuProfit += payout - stake;
            if (payout > 0) money += payout;
            Store();
        }

        public void OwnWeapon(int weaponId)
        {
            if (ownedWeapons == null) ownedWeapons = new List<int>();
            if (weaponId > 0 && !ownedWeapons.Contains(weaponId))
                ownedWeapons.Add(weaponId);
            Store();
        }

        public void SetEquippedWeapon(int weaponId)
        {
            if (equippedWeapon == weaponId) return;
            equippedWeapon = weaponId;
            Store();
        }

        public void SetCarModule(string moduleName, bool enabled)
        {
            if (string.IsNullOrEmpty(moduleName)) return;
            if (carModules == null) carModules = new List<string>();
            string prefix = moduleName + ":";
            carModules.RemoveAll(e => e != null && e.StartsWith(prefix, StringComparison.Ordinal));
            carModules.Add(prefix + (enabled ? "1" : "0"));
            Store();
        }

        /// <summary>A che livello si è comprata un'elaborazione (modifiche.json). 0 = di serie.</summary>
        public int Livello(string id)
        {
            switch (id)
            {
                case "motore": return carTurboLevel;
                case "rinforzo": return carArmorLevel;
                case "assetto": return carHandlingLevel;
            }
            if (elaborazioni != null)
                foreach (var e in elaborazioni)
                    if (e != null && e.Length > id.Length + 1 && e[id.Length] == ':' && e.StartsWith(id, StringComparison.Ordinal) && int.TryParse(e.Substring(id.Length + 1), out int n)) return n;
            return 0;
        }

        public void SetLivello(string id, int livello)
        {
            switch (id)
            {
                case "motore": carTurboLevel = livello; break;
                case "rinforzo": carArmorLevel = livello; break;
                case "assetto": carHandlingLevel = livello; break;
                default:
                    if (elaborazioni == null) elaborazioni = new List<string>();
                    elaborazioni.RemoveAll(e => e == null || e.StartsWith(id + ":", StringComparison.Ordinal));
                    if (livello > 0) elaborazioni.Add(id + ":" + livello);
                    break;
            }
            Store();
        }

        /// <summary>A quest'auto manca qualcosa di già comprato: le elaborazioni valgono per ogni mezzo che si porta in officina.</summary>
        public bool DaElaborare(Car car)
        {
            foreach (var e in CatalogoOfficina.Elaborazioni)
                if (e.scelta ? car.Livello(e.id) != Livello(e.id) : car.Livello(e.id) < Livello(e.id)) return true;
            return false;
        }

        /// <summary>Dà all'auto tutte le elaborazioni comprate, tranne ai mezzi di servizio.</summary>
        public void Elabora(Car car)
        {
            if (car == null || CatalogoOfficina.Vietata(car.Model)) return;
            foreach (var e in CatalogoOfficina.Elaborazioni) car.Elabora(e.id, Livello(e.id));
        }

        public void ApplySavedCarModules(Car car)
        {
            if (car == null || carModules == null || carModules.Count == 0) return;
            for (int i = 0; i < carModules.Count; i++)
            {
                string entry = carModules[i];
                if (string.IsNullOrEmpty(entry)) continue;
                int sep = entry.IndexOf(':');
                if (sep <= 0 || sep + 1 >= entry.Length) continue;
                string modName = entry.Substring(0, sep);
                bool enabled = entry[sep + 1] == '1';
                car.SetVisualModule(modName, enabled);
            }
        }

        /// <summary>Segna un paese o luogo come visitato; true solo la prima volta.</summary>
        public bool MarkVisited(string id)
        {
            if (string.IsNullOrEmpty(id)) return false;
            if (visitedPlaces == null) visitedPlaces = new List<string>();
            if (visitedPlaces.Contains(id)) return false;
            visitedPlaces.Add(id);
            Store();
            return true;
        }

        public bool Collect(string id, int reward)
        {
            if (collectibles == null) collectibles = new List<string>();
            if (collectibles.Contains(id)) return false;
            collectibles.Add(id);
            money += reward;
            Store();
            return true;
        }

        public void Store()
        {
            PlayerPrefs.SetString(Key, JsonUtility.ToJson(this));
            PlayerPrefs.Save();
        }

        public static SalentoSave Load()
        {
            var s = Leggi();
            if (!Salento.World.Gym.Attiva) return s;
            // nella Gym le missioni finte si rifanno da capo a ogni avvio, e ci sono sempre soldi e tutte le armi
            s.completed.Clear();
            s.money = Mathf.Max(s.money, 100000);
            foreach (int arma in Salento.Core.Weapons.Order) if (arma != 0 && !s.ownedWeapons.Contains(arma)) s.ownedWeapons.Add(arma);
            return s;
        }

        static SalentoSave Leggi()
        {
            var json = PlayerPrefs.GetString(Key, "");
            if (string.IsNullOrEmpty(json)) return new SalentoSave { versioneOfficina = 1 };
            try
            {
                var s = JsonUtility.FromJson<SalentoSave>(json) ?? new SalentoSave();
                if (s.completed == null) s.completed = new List<string>();
                if (s.ownedWeapons == null) s.ownedWeapons = new List<int>();
                if (s.collectibles == null) s.collectibles = new List<string>();
                if (s.carModules == null) s.carModules = new List<string>();
                if (s.visitedPlaces == null) s.visitedPlaces = new List<string>();
                if (s.listaAuto == null) s.listaAuto = new List<AutoCercata>();
                if (s.elaborazioni == null) s.elaborazioni = new List<string>();
                if (s.versioneOfficina < 1)
                {
                    s.versioneOfficina = 1;
                    if (s.carHandlingLevel > 0 && s.Livello("freni") < 2) s.elaborazioni.Add("freni:2");   // li aveva pagati insieme all'assetto
                }
                return s;
            }
            catch { return new SalentoSave { versioneOfficina = 1 }; }
        }

        public static void Reset()
        {
            PlayerPrefs.DeleteKey(Key);
            PlayerPrefs.Save();
            if (MissionManager.Instance != null)
                MissionManager.Instance.ReloadSave();
        }
    }
}
