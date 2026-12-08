using System;
using System.Collections.Generic;
using Salento.World;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Minimappa del Salento (in basso a sinistra, nord in alto) e mappa grande (tasto Tab).
    /// I riquadri sono disegnati da Tools/genera_minimappa.py: vie, edifici, costa e strade veri.
    /// </summary>
    public class SalentoMinimap : MonoBehaviour
    {
        public KeyCode bigMapKey = KeyCode.Tab;
        public float size = 240f;
        public float viewOnFoot = 260f;     // metri mostrati a piedi
        public float viewInVehicle = 650f;  // ... e in macchina

        [Serializable] class Info { public float minX, minZ, size; public int tiles = 3; }

        Info m_info;
        Texture2D[,] m_tiles;
        Texture2D m_white, m_arrow;
        bool m_bigMap;
        float m_view;
        float m_bigZoom = 1f;
        Vector2 m_bigPan;
        readonly List<Vector3> m_patrolPos = new List<Vector3>(8);

        void Start()
        {
            var ta = Resources.Load<TextAsset>("Salento/Minimappa/minimappa");
            if (ta == null) { enabled = false; return; }
            m_info = JsonUtility.FromJson<Info>(ta.text);
            m_tiles = new Texture2D[m_info.tiles, m_info.tiles];
            for (int r = 0; r < m_info.tiles; r++)
                for (int c = 0; c < m_info.tiles; c++)
                    m_tiles[r, c] = Resources.Load<Texture2D>($"Salento/Minimappa/r{r}c{c}");
            m_white = Texture2D.whiteTexture;
            m_arrow = MakeArrow();
            m_view = viewOnFoot;
        }

        void Update()
        {
            if (Input.GetKeyDown(bigMapKey)) { m_bigMap = !m_bigMap; m_bigZoom = 1f; m_bigPan = Vector2.zero; }
            var ped = Ped.Instance;
            float wanted = ped != null && (ped.IsInVehicle || ped.IsInBoat) ? viewInVehicle : viewOnFoot;
            m_view = Mathf.Lerp(m_view, wanted, Time.deltaTime * 1.5f);
            if (m_bigMap)
            {
                m_bigZoom = Mathf.Clamp(m_bigZoom * (1f + Input.mouseScrollDelta.y * 0.15f), 1f, 12f);
                float pan = 400f * Time.deltaTime / m_bigZoom;
                if (Input.GetKey(KeyCode.LeftArrow)) m_bigPan.x -= pan;
                if (Input.GetKey(KeyCode.RightArrow)) m_bigPan.x += pan;
                if (Input.GetKey(KeyCode.UpArrow)) m_bigPan.y += pan;
                if (Input.GetKey(KeyCode.DownArrow)) m_bigPan.y -= pan;
            }
        }

        // ------------------------------------------------------------------ disegno

        void OnGUI()
        {
            if (m_info == null || SalentoWorld.Instance == null || !SalentoWorld.Instance.IsBuilt) return;
            var ped = Ped.Instance;
            Vector3 center = ped != null ? ped.transform.position : (Camera.main != null ? Camera.main.transform.position : Vector3.zero);

            if (m_bigMap)
            {
                float s = Mathf.Min(Screen.width, Screen.height) * 0.86f;
                var rect = new Rect((Screen.width - s) / 2, (Screen.height - s) / 2, s, s);
                float view = m_info.size / m_bigZoom;
                Vector3 c = m_bigZoom <= 1.001f
                    ? new Vector3(m_info.minX + m_info.size / 2, 0, m_info.minZ + m_info.size / 2)
                    : center + new Vector3(m_bigPan.x, 0, m_bigPan.y) * view;
                DrawMap(rect, c, view, true);
                GUI.Label(new Rect(rect.x, rect.yMax + 4, rect.width, 22),
                    $"[{bigMapKey}] chiudi · rotellina: zoom · frecce: sposta", Small());
            }
            else
            {
                var rect = new Rect(16, Screen.height - size - 40, size, size);
                DrawMap(rect, center, m_view, false);
                var atmo = SalentoAtmosphere.Instance;
                if (atmo != null)
                {
                    string wLabel = atmo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo ? "Temporale"
                                  : atmo.CurrentWeather.ToString();
                    GUI.Label(new Rect(rect.x, rect.y - 24, rect.width, 20),
                        $"<b>{atmo.TimeFormatted}</b> · {wLabel}", Small());
                }
            }
        }

        void DrawMap(Rect rect, Vector3 center, float view, bool big)
        {
            // bordo
            GUI.color = new Color(0, 0, 0, 0.75f);
            GUI.DrawTexture(new Rect(rect.x - 3, rect.y - 3, rect.width + 6, rect.height + 6), m_white);
            GUI.color = Color.white;

            GUI.BeginGroup(rect);
            float pxPerM = rect.width / view;
            float tileSize = m_info.size / m_info.tiles;
            for (int r = 0; r < m_info.tiles; r++)
                for (int c = 0; c < m_info.tiles; c++)
                {
                    var tex = m_tiles[r, c];
                    if (tex == null) continue;
                    // riga 0 = nord (z massima)
                    float x0 = m_info.minX + c * tileSize;
                    float zTop = m_info.minZ + m_info.size - r * tileSize;
                    var tr = new Rect((x0 - center.x) * pxPerM + rect.width / 2,
                                      (center.z - zTop) * pxPerM + rect.height / 2,
                                      tileSize * pxPerM, tileSize * pxPerM);
                    if (tr.xMax < 0 || tr.yMax < 0 || tr.x > rect.width || tr.y > rect.height) continue;
                    GUI.DrawTexture(tr, tex);
                }

            var mm = MissionManager.Instance;
            var acts = SalentoActivities.Instance;
            // attività libere (viola: € scommesse, P pasticceria, B bar, F ferramenta, O officina)
            if (acts != null)
            {
                for (int i = 0; i < acts.Spots.Count; i++)
                {
                    var s = acts.Spots[i];
                    Blip(ToMap(s.worldPos, center, pxPerM, rect), new Color(0.75f, 0.35f, 1f), big ? 13 : 10, rect, false, s.mapLetter);
                }
                for (int i = 0; i < acts.Collectibles.Count; i++)
                {
                    var c = acts.Collectibles[i];
                    if (c.marker != null)
                        Blip(ToMap(c.worldPos, center, pxPerM, rect), new Color(1f, 0.65f, 0.1f), big ? 8 : 7, rect, false, null);
                }
            }

            // inizio delle missioni disponibili
            if (mm != null && mm.ActiveMission == null)
                foreach (var m in mm.Missions)
                    if (mm.IsAvailable(m) && SalentoWorld.Instance.TryGetPoi(m.startPoi, out var p, out _))
                        Blip(ToMap(p, center, pxPerM, rect), m.IsSide ? new Color(0.35f, 0.85f, 0.35f) : new Color(1f, 0.82f, 0.1f),
                            big ? 14 : 10, rect, !m.IsSide, m.IsSide ? "S" : "M");
            // obiettivo corrente (missione o taglia del Maresciallo Greco)
            if (mm != null && mm.CurrentTarget.HasValue)
                Blip(ToMap(mm.CurrentTarget.Value, center, pxPerM, rect), new Color(0.3f, 0.75f, 1f), big ? 14 : 11, rect, true, null);
            else if (acts != null && acts.ActiveBountyTarget.HasValue)
                Blip(ToMap(acts.ActiveBountyTarget.Value, center, pxPerM, rect), new Color(1f, 0.32f, 0.2f), big ? 14 : 11, rect, true, "T");

            // barche ormeggiate nei porti (azzurro "B")
            for (int i = 0; i < Boat.All.Count; i++)
            {
                var b = Boat.All[i];
                if (b != null)
                    Blip(ToMap(b.transform.position, center, pxPerM, rect), new Color(0.25f, 0.82f, 0.96f), big ? 11 : 9, rect, false, "B");
            }

            // pattuglie Carabinieri durante un inseguimento (blu/rosso lampeggiante "C")
            WantedSystem.FillPatrolPositions(m_patrolPos);
            if (m_patrolPos.Count > 0)
            {
                Color pCol = (Mathf.FloorToInt(Time.time * 6f) % 2 == 0)
                    ? new Color(0.2f, 0.45f, 1f)
                    : new Color(1f, 0.22f, 0.22f);
                for (int i = 0; i < m_patrolPos.Count; i++)
                    Blip(ToMap(m_patrolPos[i], center, pxPerM, rect), pCol, big ? 13 : 10, rect, true, "C");
            }

            // giocatore
            var ped = Ped.Instance;
            if (ped != null)
            {
                Vector2 pp = ToMap(ped.transform.position, center, pxPerM, rect);
                float yaw = ped.transform.eulerAngles.y;
                var m0 = GUI.matrix;
                GUIUtility.RotateAroundPivot(yaw, pp); // coordinate del gruppo
                GUI.DrawTexture(new Rect(pp.x - 9, pp.y - 11, 18, 22), m_arrow);
                GUI.matrix = m0;
            }
            GUI.EndGroup();

            // "N"
            GUI.Label(new Rect(rect.x + rect.width / 2 - 8, rect.y + 2, 20, 20), "<b>N</b>", Small());
        }

        static Vector2 ToMap(Vector3 w, Vector3 center, float pxPerM, Rect rect) =>
            new Vector2((w.x - center.x) * pxPerM + rect.width / 2, (center.z - w.z) * pxPerM + rect.height / 2);

        void Blip(Vector2 p, Color col, float s, Rect area, bool clampToEdge, string letter)
        {
            if (clampToEdge)
            {
                p.x = Mathf.Clamp(p.x, s / 2, area.width - s / 2);
                p.y = Mathf.Clamp(p.y, s / 2, area.height - s / 2);
            }
            GUI.color = Color.black;
            GUI.DrawTexture(new Rect(p.x - s / 2 - 1.5f, p.y - s / 2 - 1.5f, s + 3, s + 3), m_white);
            GUI.color = col;
            GUI.DrawTexture(new Rect(p.x - s / 2, p.y - s / 2, s, s), m_white);
            GUI.color = Color.white;
            if (letter != null)
                GUI.Label(new Rect(p.x - s / 2, p.y - s / 2 - 1, s, s), $"<color=black><b>{letter}</b></color>", Center((int)(s * 0.9f)));
        }

        static Texture2D MakeArrow()
        {
            const int w = 18, h = 22;
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false);
            var clear = new Color(0, 0, 0, 0);
            for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                // triangolo che punta in alto (nord), bordo nero
                float fy = (float)y / (h - 1);              // 0 in basso, 1 in alto
                float half = (1f - fy) * (w / 2f);
                float dx = Mathf.Abs(x + 0.5f - w / 2f);
                bool inside = dx <= half && y > 2;
                bool border = inside && (dx > half - 2f || y < 5);
                t.SetPixel(x, y, inside ? (border ? Color.black : Color.white) : clear);
            }
            t.Apply();
            return t;
        }

        static GUIStyle s_small, s_center;
        static GUIStyle Small()
        {
            if (s_small == null) { s_small = new GUIStyle(GUI.skin.label) { richText = true, fontSize = 13 }; s_small.normal.textColor = Color.white; }
            return s_small;
        }
        static GUIStyle Center(int size)
        {
            if (s_center == null) s_center = new GUIStyle(GUI.skin.label) { richText = true, alignment = TextAnchor.MiddleCenter };
            s_center.fontSize = Mathf.Max(8, size);
            return s_center;
        }
    }
}
