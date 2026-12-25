using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>La Gym: le due barche del porto, e le misure che si fanno in acqua (nuotare, tirarsi su, tuffarsi, salire e scendere, la corsa).</summary>
    public partial class GymStanze
    {
        class Barca { public Gym.Barca dati; public Boat boat; public bool messa; }

        readonly List<Barca> m_barche = new List<Barca>();
        bool m_nuotava, m_inBarca, m_acquaVista;
        float m_yPrima, m_scesoDa = -1f;
        string m_scesoDi;
        Car m_autoMare;             // l'ultima guidata qui: se finisce in acqua si guarda com'è andata

        void MettiBarche(Vector3 io)
        {
            foreach (var b in m_barche)
            {
                if (b.messa || !Gym.Trova(b.dati.s).Dentro(io, 120f)) continue;
                b.messa = true;
                b.boat = Boat.Create(b.dati.kind, Gym.V(b.dati.p), Quaternion.Euler(0f, b.dati.r, 0f));
            }
        }

        void RimettiBarche(Ped ped)
        {
            if (ped != null && ped.IsInBoat) Porta(m_qui.Arrivo, m_qui.arrivo[2]);
            foreach (var b in m_barche)
            {
                if (b.boat != null) { b.boat.gameObject.SetActive(false); Destroy(b.boat.gameObject); }
                b.messa = false;
            }
            m_autoMare = null;
        }

        Misurata Del(string id) => m_porto.Find(m => m.p.id == id);

        void MisuraPorto(Ped ped)
        {
            if (m_ccDi != ped) { m_ccDi = ped; m_cc = ped.GetComponent<CharacterController>(); m_acquaVista = false; }
            Vector3 io = ped.transform.position;
            bool nuota = ped.IsSwimming, inBarca = ped.IsInBoat, aTerra = !ped.IsInCraft && m_cc != null && m_cc.enabled && m_cc.isGrounded;
            if (!m_acquaVista) { m_acquaVista = true; m_nuotava = nuota; m_inBarca = inBarca; m_yPrima = io.y; }      // appena entrati: non è successo niente

            // sulla spiaggia: a che profondità si comincia a nuotare, e a quale si torna in piedi. Chi arriva dal molo o in volo non vale
            var entra = Del("acqua_entra");
            bool spiaggia = Mathf.Abs(io.x - entra.da.x) < 24f && io.z > entra.da.z && io.z < entra.a.z + 6f;
            if (spiaggia && !inBarca && !m_inBarca && nuota != m_nuotava && Mathf.Abs(io.y - m_yPrima) < 0.25f)
            {
                float fondo = Boat.WaterY - (nuota ? m_yPrima : io.y);
                if (nuota) Esito(entra, fondo > 0.85f && fondo < 1.15f, "Si comincia a nuotare a " + Due(fondo) + " m di profondità");
                else Esito(Del("acqua_esce"), fondo > 0.6f && fondo < 1.15f, "Si torna in piedi a " + Due(fondo) + " m di profondità");
            }

            Barche(ped, io, inBarca);
            AutoInMare(ped);
            foreach (var m in m_porto)
                switch (m.p.tipo)
                {
                    case "corsa": if (inBarca) Corsa(m, ped.CurrentBoat); else { m.dentro = false; m.ultimo = 0f; } break;
                    case "nuoto": if (nuota) Nuota(m, io); else { m.dentro = false; m.ultimo = 0f; } break;
                    case "sale": if (!ped.IsInCraft) Sale(m, ped, io, nuota, aTerra); break;
                    case "tuffo": Tuffo(m, ped, io, nuota, aTerra); break;
                }
            m_nuotava = nuota;
            m_inBarca = inBarca;
            m_yPrima = io.y;
        }

        static string Due(float v) => v.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture).Replace('.', ',');

        /// <summary>Quanto si è avanti fra "da" e "a", e quanto di lato.</summary>
        static float Avanti(Misurata m, Vector3 io, out float lato)
        {
            Vector3 r = io - m.da;
            lato = Mathf.Abs(r.x * m.verso.z - r.z * m.verso.x);
            return r.x * m.verso.x + r.z * m.verso.z;
        }

        void Barche(Ped ped, Vector3 io, bool inBarca)
        {
            if (inBarca && !m_inBarca)
            {
                string che = ped.CurrentBoat.DisplayName;
                if (m_nuotava) Esito(Del("barca_sali_acqua"), true, che + ": salito dall'acqua");
                else Esito(Del("barca_sali_molo"), true, che + ": salito dal molo");
                m_scesoDa = -1f;
            }
            else if (!inBarca && m_inBarca && !ped.IsDead) { m_scesoDa = Time.time; m_scesoDi = "Sceso"; }
            else if (inBarca) m_scesoDa = -1f;
            // mezzo secondo dopo si guarda dov'è finito: all'asciutto o in mare
            if (m_scesoDa < 0f || Time.time - m_scesoDa < 0.5f) return;
            m_scesoDa = -1f;
            bool asciutto = !ped.IsSwimming && io.y > Boat.WaterY;
            Esito(Del(asciutto ? "barca_scendi_molo" : "barca_scendi_mare"), asciutto || ped.IsSwimming, m_scesoDi + (asciutto ? " all'asciutto" : " in mare"));
        }

        /// <summary>L'auto che finisce in acqua si spegne e chi guida si ritrova a nuotare: un secondo dopo si guarda se è vivo.</summary>
        void AutoInMare(Ped ped)
        {
            if (ped.IsInVehicle) { m_autoMare = ped.CurrentVehicle; Del("auto_mare").dentro = false; return; }
            if (m_autoMare == null) return;
            var m = Del("auto_mare");
            Vector3 p = m_autoMare.transform.position;
            if (p.y > Boat.WaterY - 0.3f || !SalentoWorld.Instance.SullAcqua(p, out _)) { m_autoMare = null; return; }       // sceso prima
            if (!m.dentro) { m.dentro = true; m.t0 = Time.time; return; }
            if (Time.time - m.t0 < 1f) return;
            m_autoMare = null;
            Esito(m, !ped.IsDead, ped.IsDead ? "Auto in mare: non ne sei uscito" : "Auto in mare: sei uscito, vita " + Mathf.CeilToInt(ped.Health));
        }

        void Corsa(Misurata m, Boat boat)
        {
            float avanti = Avanti(m, boat.transform.position, out float lato);
            if (lato > 13f) { m.dentro = false; m.ultimo = 0f; return; }
            if (Parte(m, avanti)) m.v0 = 0f;
            if (!m.dentro) return;
            m.v0 = Mathf.Max(m.v0, boat.Speed * 3.6f);
            if (avanti < -5f) m.dentro = false;
            if (!m.dentro || avanti < m.lungo) return;
            m.dentro = false;
            Di($"{boat.DisplayName}: 100 metri in {Uno(Time.time - m.t0)} secondi, punta {Orari(m.v0)}", Hud.Verde, 7f);
        }

        void Nuota(Misurata m, Vector3 io)
        {
            float avanti = Avanti(m, io, out float lato);
            if (lato > 3.5f) { m.dentro = false; m.ultimo = 0f; return; }
            Parte(m, avanti);
            if (m.dentro && avanti < -2f) m.dentro = false;
            if (!m.dentro || avanti < m.lungo) return;
            m.dentro = false;
            float t = Time.time - m.t0;
            Di($"25 metri a nuoto in {Uno(t)} secondi: {Uno(m.lungo / t)} metri al secondo", Hud.Verde, 7f);
        }

        /// <summary>Dall'acqua ci si tira su spingendo contro il bordo: o si è sopra, o dopo un secondo e mezzo di spinte non si sale.</summary>
        void Sale(Misurata m, Ped ped, Vector3 io, bool nuota, bool aTerra)
        {
            Vector3 r = new Vector3(m.a.x - io.x, 0f, m.a.z - io.z);
            float lontano = Mathf.Max(Mathf.Abs(r.x), Mathf.Abs(r.z));          // il blocco è un quadrato di quattro metri
            if (lontano > 4f) { m.dentro = false; return; }
            if (nuota)
            {
                if (!m.dentro) { m.dentro = true; m.fermoDa = Time.time; }
                if (lontano > 2.6f || Vector3.Dot(ped.Movement, r.normalized) < 0.5f) { m.fermoDa = Time.time; return; }
                if (Time.time - m.fermoDa > 1.5f) { Esito(m, false, "Bordo a " + Quanto(m.p) + " dall'acqua: non ci si tira su"); m.fermoDa = Time.time; }
            }
            else if (m.dentro && aTerra && lontano < 2.1f && Mathf.Abs(io.y - m.a.y) < 0.3f) Esito(m, true, "Bordo a " + Quanto(m.p) + " dall'acqua: ci si tira su");
        }

        /// <summary>Dalla pedana all'acqua: cadere in mare non deve togliere vita.</summary>
        void Tuffo(Misurata m, Ped ped, Vector3 io, bool nuota, bool aTerra)
        {
            if (aTerra && io.y > m.da.y - 0.3f) { m.dentro = true; m.vita = ped.Health; m.conto = -1f; return; }
            if (!m.dentro) return;
            if (aTerra && io.y > Boat.WaterY) { m.dentro = false; Di("Sei caduto sulla banchina: prendi la rincorsa verso il mare", Hud.Tufo, 4f); return; }
            if (!nuota && !ped.IsDead) return;
            if (m.conto < 0f) { m.conto = Time.time; return; }
            if (Time.time - m.conto < 0.3f) return;
            int persa = Mathf.RoundToInt(m.vita - ped.Health);
            Esito(m, persa <= 0, "Tuffo da " + Quanto(m.p) + (persa > 0 ? ": vita -" + persa : ": nessun danno"));
        }
    }
}
