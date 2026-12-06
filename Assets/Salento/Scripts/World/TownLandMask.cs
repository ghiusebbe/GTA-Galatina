using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Terra/mare VERI attorno a un paese di mare (dalla costa di OpenStreetMap, a celle di pochi metri).
    /// Dentro il cerchio del paese vale questa maschera, fuori vale la costa in scala della mappa.
    /// </summary>
    public class TownLandMask
    {
        readonly Vector3 m_center;
        readonly float m_radius;
        readonly float m_cell;
        readonly int m_size;
        readonly bool[,] m_land; // [riga (y dal basso), colonna (x)]

        public Vector3 Center => m_center;
        public float Radius => m_radius;
        public float Cell => m_cell;
        public int Size => m_size;

        public TownLandMask(Vector3 center, OsmTownData data)
        {
            m_center = center;
            m_radius = data.radius;
            m_cell = data.maskCell > 0 ? data.maskCell : 4f;
            m_size = data.maskSize;
            m_land = new bool[m_size, m_size];
            int i = 0;
            for (int row = 0; row < m_size && i < data.maskRuns.Count; row++)
            {
                int runs = data.maskRuns[i++];
                for (int k = 0; k < runs && i + 1 < data.maskRuns.Count; k++)
                {
                    int start = data.maskRuns[i++], len = data.maskRuns[i++];
                    for (int c = start; c < start + len && c < m_size; c++)
                        m_land[row, c] = true;
                }
            }
        }

        public bool Covers(Vector3 p) =>
            new Vector2(p.x - m_center.x, p.z - m_center.z).magnitude < m_radius;

        bool ToCell(Vector3 p, out int row, out int col)
        {
            col = Mathf.FloorToInt((p.x - m_center.x + m_radius) / m_cell);
            row = Mathf.FloorToInt((p.z - m_center.z + m_radius) / m_cell);
            return row >= 0 && col >= 0 && row < m_size && col < m_size;
        }

        public bool IsLand(Vector3 p) => ToCell(p, out int r, out int c) && m_land[r, c];

        public bool IsLandCell(int row, int col) => m_land[row, col];

        public Vector3 CellCenter(int row, int col) =>
            m_center + new Vector3(-m_radius + (col + 0.5f) * m_cell, 0, -m_radius + (row + 0.5f) * m_cell);

        /// <summary>Cella di mare più vicina a p (per i porti). False se non c'è mare nel raggio di ricerca.</summary>
        public bool NearestSea(Vector3 p, float maxDistance, out Vector3 seaPoint)
        {
            seaPoint = p;
            if (!ToCell(p, out int r0, out int c0)) return false;
            int maxR = Mathf.CeilToInt(maxDistance / m_cell);
            float best = float.MaxValue;
            for (int dr = -maxR; dr <= maxR; dr++)
            for (int dc = -maxR; dc <= maxR; dc++)
            {
                int r = r0 + dr, c = c0 + dc;
                if (r < 0 || c < 0 || r >= m_size || c >= m_size || m_land[r, c]) continue;
                float d = dr * dr + dc * dc;
                if (d < best) { best = d; seaPoint = CellCenter(r, c); }
            }
            return best < float.MaxValue;
        }
    }
}
