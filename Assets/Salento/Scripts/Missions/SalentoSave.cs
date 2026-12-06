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

        public bool IsCompleted(string id) => completed.Contains(id);

        public void Complete(string id, int reward)
        {
            if (!completed.Contains(id)) completed.Add(id);
            money += reward;
            Store();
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
            try { return JsonUtility.FromJson<SalentoSave>(json) ?? new SalentoSave(); }
            catch { return new SalentoSave(); }
        }

        public static void Reset()
        {
            PlayerPrefs.DeleteKey(Key);
            PlayerPrefs.Save();
        }
    }
}
