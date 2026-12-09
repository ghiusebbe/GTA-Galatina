using System.Collections.Generic;
using System.IO;
using System.Text;
using Salento.Missions;
using Salento.World;
using UnityEditor;
using UnityEngine;

namespace Salento.EditorTools
{
    /// <summary>
    /// Salento → Foto dei luoghi delle missioni (in Play): fotografa dall'alto, di tre quarti, ogni luogo usato dalle
    /// missioni (partenza e tappe con "poi") e compone fogli 4×4 in Temp/FotoLuoghi con un elenco numerato.
    /// Serve a scovare in un colpo solo modelli fuori posto, texture rotte e segnali che coprono la scena.
    /// </summary>
    public static class FotoLuoghi
    {
        const int Cella = 480, Alt = 270, Col = 4, Righe = 4;

        [MenuItem("Salento/Foto dei luoghi delle missioni (in Play)")]
        public static void Esegui()
        {
            var w = SalentoWorld.Instance;
            var mm = MissionManager.Instance;
            if (!EditorApplication.isPlaying || w == null || !w.IsBuilt || mm == null)
            {
                Debug.LogWarning("[FotoLuoghi] Avvia il Play e aspetta la mappa.");
                return;
            }

            // luoghi unici (entro 15 m conta come lo stesso posto)
            var luoghi = new List<(Vector3 pos, string nome)>();
            void Aggiungi(string poi, Vector2 offset, string chi)
            {
                if (string.IsNullOrEmpty(poi) || !w.TryGetPoi(poi, out var p, out _)) return;
                p += new Vector3(offset.x, 0, offset.y);   // come MissionManager.StepPosition
                foreach (var l in luoghi) if ((l.pos - p).sqrMagnitude < 15f * 15f) return;
                luoghi.Add((p, $"{chi}: {poi}"));
            }
            foreach (var m in mm.Missions)
            {
                Aggiungi(m.startPoi, m.startOffset, m.id + " (partenza)");
                foreach (var s in m.steps) Aggiungi(s.poi, s.offset, $"{m.id} {s.type}");
            }

            string dir = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "FotoLuoghi"));
            Directory.CreateDirectory(dir);
            foreach (var f in Directory.GetFiles(dir, "foglio_*.png")) File.Delete(f);

            bool fog = RenderSettings.fog;
            RenderSettings.fog = false;
            var go = new GameObject("FotoLuoghiCam");
            var cam = go.AddComponent<Camera>();
            if (Camera.main != null) cam.CopyFrom(Camera.main);
            cam.fieldOfView = 60f; cam.nearClipPlane = 0.3f; cam.farClipPlane = 1500f;
            var rt = new RenderTexture(Cella, Alt, 24);
            cam.targetTexture = rt;
            var shot = new Texture2D(Cella, Alt, TextureFormat.RGB24, false);
            var elenco = new StringBuilder();
            Texture2D foglio = null;
            int perFoglio = Col * Righe, nFogli = 0;

            for (int i = 0; i < luoghi.Count; i++)
            {
                var (p, nome) = luoghi[i];
                w.LoadTownsAround(p, 100f);
                // telecamera dove dal luogo la si vede davvero (nessun muro in mezzo); altrimenti dall'alto
                Vector3 occhio = p + Vector3.up * 1.5f, camPos = p + Vector3.up * 30f + Vector3.back * 6f;
                for (int a = 0; a < 360; a += 20)
                {
                    Vector3 c = p + Quaternion.Euler(0, a, 0) * Vector3.forward * 11f + Vector3.up * 7f;
                    Vector3 v = c - occhio;
                    if (!Physics.SphereCast(occhio, 0.4f, v.normalized, out _, v.magnitude, ~0, QueryTriggerInteraction.Ignore))
                    { camPos = c; break; }
                }
                go.transform.position = camPos;
                go.transform.LookAt(p + Vector3.up * 1f);
                cam.Render();
                RenderTexture.active = rt;
                shot.ReadPixels(new Rect(0, 0, Cella, Alt), 0, 0);
                shot.Apply();

                int k = i % perFoglio;
                if (k == 0)
                {
                    if (foglio != null) Salva(foglio, dir, nFogli++);
                    foglio = new Texture2D(Cella * Col, Alt * Righe, TextureFormat.RGB24, false);
                }
                int cx = k % Col, cy = Righe - 1 - k / Col;   // dall'alto a sinistra
                foglio.SetPixels(cx * Cella, cy * Alt, Cella, Alt, shot.GetPixels());
                elenco.AppendLine($"foglio {nFogli + 1}, n. {k + 1}: {nome}  ({p.x:0}, {p.z:0})");
            }
            if (foglio != null) Salva(foglio, dir, nFogli++);

            RenderTexture.active = null;
            cam.targetTexture = null;
            Object.DestroyImmediate(rt);
            Object.DestroyImmediate(shot);
            Object.DestroyImmediate(go);
            RenderSettings.fog = fog;
            File.WriteAllText(Path.Combine(dir, "elenco.txt"), elenco.ToString());
            Debug.Log($"[FotoLuoghi] {luoghi.Count} luoghi in {nFogli} fogli: {dir}");
        }

        static void Salva(Texture2D t, string dir, int n)
        {
            t.Apply();
            File.WriteAllBytes(Path.Combine(dir, $"foglio_{n + 1:00}.png"), t.EncodeToPNG());
            Object.DestroyImmediate(t);
        }
    }
}
