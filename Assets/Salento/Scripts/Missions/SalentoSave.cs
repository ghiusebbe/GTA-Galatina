using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>Salvataggio della partita (missioni completate e soldi) in PlayerPrefs.</summary>
    [Serializable]
    public class SalentoSave
    {
        const string Key = "salento_save_v1";

        public List<string> completed = new List<string>();
        public int money = 50;

        // attività, negozi e collezionabili
        public int betsPlaced;
        public int betsWon;
        public int totalBetProfit;
        public int pasticciottiEaten;
        public int maxHealthBonus;
        public int briscolaPlayed;
        public int briscolaWon;
        public int carTurboLevel;
        public int carArmorLevel;
        public int carHandlingLevel;
        public int carPaintIdx = -1;
        public int carWheelIdx = -1;
        public int bountiesCompleted;
        public string uccioOutfit = "uccio";
        public List<int> ownedWeapons = new List<int>();
        public List<string> collectibles = new List<string>();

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
            totalBetProfit += payout - stake;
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
            var json = PlayerPrefs.GetString(Key, "");
            if (string.IsNullOrEmpty(json)) return new SalentoSave();
            try
            {
                var s = JsonUtility.FromJson<SalentoSave>(json) ?? new SalentoSave();
                if (s.completed == null) s.completed = new List<string>();
                if (s.ownedWeapons == null) s.ownedWeapons = new List<int>();
                if (s.collectibles == null) s.collectibles = new List<string>();
                return s;
            }
            catch { return new SalentoSave(); }
        }

        public static void Reset()
        {
            PlayerPrefs.DeleteKey(Key);
            PlayerPrefs.Save();
        }
    }
}
