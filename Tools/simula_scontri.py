"""Simula a tavolino gli scontri delle missioni di Salento Stories, senza aprire Unity.

    python3 Tools/simula_scontri.py          # storia principale, in ordine
    python3 Tools/simula_scontri.py s_       # le secondarie

Usa i numeri veri del gioco (danni, cadenza e gittata da Core/Weapons.cs; mira, raffiche e ricarica dei nemici
da Core/PedAI.cs; vita 100 e danno x0,6 sul giocatore da Core/Ped.cs). SE QUEI FILE CAMBIANO, VANNO RICOPIATI QUI.
Il giocatore è un modello: ne abbatte uno alla volta, con una quota di colpi a segno («medio» 60%, «poco pratico»
40%), e spara con l'ultima arma che la storia gli ha dato.

Cosa NON vede: muri e ripari, percorsi, quanto ci mette un nemico ad arrivare, auto, il giocatore che scappa o
si cura. Le risse (mazze e pugni) non le simula: chi prende una mazzata resta a terra 2,4 s, e conta solo quanti
sono. Dice dove uno scontro è sbilanciato sulla carta; se è divertente lo dice solo chi gioca.
"""
import glob, json, os, sys
import random, math, statistics as st
W = {336: dict(d=28, r=2.4, i=.62, p=1, s=0), 346: dict(d=22, r=65, i=.32, p=1, s=.012), 350: dict(d=16, r=24, i=.95, p=5, s=.065),
     352: dict(d=10, r=48, i=.09, p=1, s=.032), 357: dict(d=75, r=150, i=1.15, p=1, s=.004)}
def sfera(s):
    while True:
        v = [random.uniform(-1, 1) for _ in range(3)]
        if sum(x*x for x in v) <= 1: return [x*s for x in v]
def colpisce(d, spread):            # un raggio verso il petto, deviato; tolleranza 0,42 m di lato e 0,92 in alto
    o = sfera(spread)
    return abs(o[0]) * d <= .42 and abs(o[1]) * d <= .92
def colpo_nemico(w, d, muove, acc=.5):      # PedAI.Attack + Ped.Fire; danno sul giocatore x0,6
    scala = (0.28 + (0.025 - 0.28) * acc) * (0.5 + d / 30) * (1 + (0.4 if muove else 0))
    if d > min(W[w]['r'] * .78, 34): return 0
    danno = 0
    for _ in range(W[w]['p']):
        o1, o2 = sfera(scala), sfera(W[w]['s'])
        if abs(o1[0] + o2[0]) * d <= .42 and abs(o1[1] + o2[1]) * d <= .92: danno += W[w]['d'] * .6
    return danno
def prossimo_sparo(w, st_):           # raffiche, pause e ricarica come in PedAI
    mag = {352: 30, 350: 2, 357: 5}.get(w, 12)
    st_['mag'] -= 1
    if st_['mag'] <= 0:
        st_['mag'] = mag; st_['raffica'] = 0; return random.uniform(1.6, 2.4)
    st_['raffica'] -= 1
    if st_['raffica'] <= 0:
        st_['raffica'] = random.randint(4, 7) if w == 352 else random.randint(1, 3) if w == 346 else 1
        return random.uniform(.9, 2)
    return W[w]['i']
def scontro(nemici, arma, d, mira=.6, cambio=.8, muove=True, alleato=None, vita=100):
    """nemici: lista di armi. Il giocatore ne abbatte uno alla volta; mira = quota di colpi a segno."""
    ne = [dict(w=w, hp=100, t=random.uniform(.45, .95), mag={352: 30, 350: 2}.get(w, 12), raffica=1) for w in nemici]
    t, dt, tg, hp = 0, .02, cambio * .5, vita        # tg: quando il giocatore può sparare
    ta = 1.0
    while hp > 0 and any(n['hp'] > 0 for n in ne) and t < 120:
        vivi = [n for n in ne if n['hp'] > 0]
        for n in vivi:
            if t >= n['t']:
                dd = d if n['w'] != 336 else 99
                if n['w'] == 336:                       # mazza: arriva addosso in d/5 s, poi 28*0,6? no: corpo a corpo danno pieno
                    if t > d / 5: hp -= W[336]['d'] * (0.5 if muove else .8); n['t'] = t + .62 + .5
                    else: n['t'] = t + .1
                else:
                    hp -= colpo_nemico(n['w'], dd, muove); n['t'] = t + prossimo_sparo(n['w'], n)
        if t >= tg and vivi:
            b = vivi[0]; w = W[arma]
            if arma == 336:
                if t > d / 6: b['hp'] -= 28 * mira * 1.3
            else:
                eff = mira if d <= w['r'] else 0
                for _ in range(w['p']):
                    pm = eff * (1 if w['p'] == 1 else max(.25, 1 - d / 26))
                    if random.random() < pm: b['hp'] -= w['d']
            tg = t + w['i'] + (cambio if b['hp'] <= 0 else 0)
        if alleato and t >= ta and vivi:
            b = vivi[-1]
            if random.random() < .45: b['hp'] -= W[alleato]['d']
            ta = t + W[alleato]['i'] + .8
        t += dt
    return hp, t


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MDIR = os.path.join(ROOT, "Assets", "Salento", "Resources", "Salento", "missions")
NOME = {0: "pugni", 336: "mazza", 346: "pistola", 350: "doppietta", 352: "mitraglietta", 357: "fucile"}
MAX_MAZZE = 3      # tre con la mazza sono la norma del gioco; quattro insieme non si reggono


def esito(nemici, arma, d, n=1500, **k):
    r = [scontro(nemici, arma, d, **k) for _ in range(n)]
    v = [x[0] for x in r if x[0] > 0]
    return 100 * len(v) / n, (st.mean(v) if v else 0), st.mean(x[1] for x in r)


def main():
    filtro = next((a for a in sys.argv[1:] if not a.startswith("-")), "c")
    random.seed(7)
    arma, avvisi = 0, []
    print(f"{'scontro':44s} {'contro':18s} {'con':13s} {'medio 20 m':>12s} {'medio 10 m':>12s} {'poco pratico 15 m':>18s}")
    for f in sorted(glob.glob(os.path.join(MDIR, filtro + "*.json"))):
        m = json.load(open(f, encoding="utf-8"))
        if not filtro.startswith("c"):
            arma = 0
        ped = {}
        for s in m.get("steps", []):
            t = s["type"]
            if t == "giveWeapon":
                arma = s["weapon"]
            elif t == "spawnPeds":
                ped[s["tag"]] = s
            elif t in ("killAll", "protect") and s.get("tag") in ped:
                p = ped[s["tag"]]
                w = p.get("weapon", -1) if p.get("weapon", -1) > 0 else 0
                n = p.get("count", 1)
                alleato = next((x["weapon"] for x in ped.values() if x.get("behaviour") == "ally" and x.get("weapon", -1) > 336), None)
                nome = f"{m['id']} «{s['tag']}»"
                if w in (0, 336):
                    nota = "rissa (non simulata)" if arma in (0, 336) else "rissa, ma Uccio ha un'arma da fuoco"
                    print(f"{nome:44s} {str(n) + ' ' + NOME[w]:18s} {NOME.get(arma, arma):13s} {nota}")
                    if w == 336 and n > MAX_MAZZE and arma in (0, 336):
                        avvisi.append(f"{nome}: {n} con la mazza insieme (più di {MAX_MAZZE})")
                    continue
                if arma in (0, 336):
                    print(f"{nome:44s} {str(n) + ' ' + NOME[w]:18s} {NOME.get(arma, arma):13s} A MANI NUDE CONTRO ARMI DA FUOCO")
                    avvisi.append(f"{nome}: nemici con {NOME[w]} e Uccio ha solo {NOME.get(arma)}")
                    continue
                a = esito([w] * n, arma, 20, alleato=alleato)
                b = esito([w] * n, arma, 10, alleato=alleato)
                c = esito([w] * n, arma, 15, mira=.4, cambio=1.2, alleato=alleato)
                fmt = lambda e: f"{e[0]:3.0f}% vita {e[1]:3.0f}"
                print(f"{nome:44s} {str(n) + ' ' + NOME[w]:18s} {NOME.get(arma, arma) + (' +alleato' if alleato else ''):13s} {fmt(a):>12s} {fmt(b):>12s} {fmt(c):>18s}")
                if c[0] < 90 or c[1] < 40:
                    avvisi.append(f"{nome}: per un giocatore poco pratico è dura ({c[0]:.0f}% di vittorie, vita rimasta {c[1]:.0f})")
                if b[0] < 60:
                    avvisi.append(f"{nome}: da vicino (10 m) si vince solo il {b[0]:.0f}% delle volte: falli comparire più lontano")
    print()
    for a in avvisi:
        print("AVVISO", a)
    print(f"\nscontri: {len(avvisi)} cose da guardare")


if __name__ == "__main__":
    main()
