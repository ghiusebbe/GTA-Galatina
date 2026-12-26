using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>Chi viaggia accanto al giocatore: sta dentro l'auto, nascosto come l'autista, e non fa niente finché non scende.</summary>
    public static class Passeggero
    {
        /// <summary>A bordo. fila: 0 davanti, 1 dietro.</summary>
        public static void Sale(Ped p, Car car, int fila = 0)
        {
            var ai = p.GetComponent<PedAI>(); if (ai != null) ai.enabled = false;
            var cc = p.GetComponent<CharacterController>(); if (cc != null) cc.enabled = false;
            p.Movement = Vector3.zero;
            p.enabled = false;
            p.transform.SetParent(car.transform, false);
            p.transform.localPosition = new Vector3(-car.Seat.x, car.Seat.y, car.Seat.z - (fila > 0 ? 0.9f : 0f));
            p.transform.localRotation = Quaternion.identity;
            foreach (var r in p.GetComponentsInChildren<Renderer>()) r.enabled = false;
        }

        /// <summary>Giù dal lato del marciapiede; chi scende per secondo (posto 1, 2...) si mette dietro al primo.</summary>
        public static void Scende(Ped p, int posto = 0)
        {
            var car = p.transform.parent;
            p.transform.SetParent(null, true);
            if (car != null) p.transform.position = SalentoWorld.Instance.FindFreeSpot(car.position + car.right * 1.8f - car.forward * (0.9f * posto), 1f);
            p.transform.rotation = Quaternion.Euler(0, p.transform.eulerAngles.y, 0);
            foreach (var r in p.GetComponentsInChildren<Renderer>()) r.enabled = true;
            var cc = p.GetComponent<CharacterController>(); if (cc != null) cc.enabled = true;
            p.enabled = true;
            var ai = p.GetComponent<PedAI>(); if (ai != null) ai.enabled = true;
        }
    }
}
