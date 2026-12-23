"""Simula a tavolino gli scontri delle missioni di Salento Stories, senza aprire Unity.

    python3 Tools/simula_scontri.py          # storia principale, in ordine
    python3 Tools/simula_scontri.py s_       # le secondarie

Usa i numeri veri del gioco (danni, cadenza e gittata da Core/Weapons.cs; mira, raffiche e ricarica dei nemici
da Core/PedAI.cs; vita 100 e danno x0,6 sul giocatore da Core/Ped.cs). SE QUEI FILE CAMBIANO, VANNO RICOPIATI QUI.
Il giocatore è un modello: ne abbatte uno alla volta, con una quota di colpi a segno («medio» 60%, «poco pratico»
40%), e spara con l'ultima arma che la storia gli ha dato.

Cosa NON vede: muri e ripari, percorsi, quanto ci mette un nemico ad arrivare, auto, il giocatore che scappa o
si cura. Dice dove uno scontro è sbilanciato sulla carta; se è divertente lo dice solo chi gioca.

Le risse (mazze e pugni) le gioca la funzione rissa(), con le regole di Ped.Fire, Ped.Abbatti e PedAI.Attack: calcio
e mazza buttano a terra per 2,4 s e da terra non si colpisce; chi si è rialzato per 2 s non ricade; i nemici
aspettano chi è a terra, poi ripartono dopo 1,5-3 s e colpiscono uno alla volta (1 s fra due colpi). Il giocatore
del modello resta fermo e colpisce il nemico in piedi più vicino: chi gira e si stacca fa meglio di così.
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


# ---- risse: Core/Weapons.cs (pugni e mazza), Core/Ped.cs (Abbatti, Fire), Core/PedAI.cs (Attack)
M = {0: dict(d=12, r=1.8, i=.45), 336: dict(d=28, r=2.4, i=.62)}
A_TERRA, IN_PIEDI, CORSA = 2.4, 2.0, 5.5          # Ped.TempoATerra, Ped.TempoInPiedi, runSpeed
ATTESA_RIALZO, TURNO = (1.5, 3.0), 1.0            # PedAI.AttesaRialzoMin/Max, PedAI.TurnoRissa


def rissa(n, w_nem, w_gio, ritardo=.1, mira=.9, vita=100):
    """n nemici con la stessa arma contro il giocatore. ritardo: secondi persi fra un colpo e l'altro; mira: colpi a segno."""
    g = dict(hp=vita, shot=0, giu=0, imm=0, stun=0, combo=0, botta=-9)
    ne = [dict(hp=100, d=12 + 1.5 * k, fire=0, shot=0, giu=0, imm=0, stun=0, visto=False, att=0, combo=0, botta=-9) for k in range(n)]
    t, dt, wn, wg = 0.0, .02, M[w_nem], M[w_gio]

    def atterra(x):
        if t < x['imm']:
            return
        x['giu'] = t + A_TERRA
        x['imm'] = x['giu'] + IN_PIEDI
        x['shot'] = max(x['shot'], x['giu'])
        x['stun'] = max(x['stun'], x['giu'])

    while g['hp'] > 0 and any(e['hp'] > 0 for e in ne) and t < 180:
        vivi = [e for e in ne if e['hp'] > 0]
        for e in vivi:
            if e['d'] > wn['r'] * .9:                      # fuori portata: corre addosso (se non è a terra)
                e['visto'] = False
                if t >= e['stun']:
                    e['d'] = max(wn['r'] * .9 - .01, e['d'] - CORSA * dt)
                continue
            if not e['visto']:
                e['visto'] = True
                e['fire'] = max(e['fire'], t + random.uniform(.45, .95))
            if t < g['giu']:                               # il giocatore è a terra: aspetta
                if e['att'] <= 0:
                    e['att'] = random.uniform(*ATTESA_RIALZO)
                e['fire'] = max(e['fire'], t + e['att'])
                continue
            e['att'] = 0
            if t < e['fire'] or t < e['shot'] or t - g['botta'] < TURNO:
                continue
            e['shot'] = t + wn['i']
            pesante = w_nem == 336 or e['combo'] == 2      # mazza, o il calcio che chiude la serie di pugni
            e['combo'] = (e['combo'] + 1) % 3
            if pesante:
                e['stun'] = max(e['stun'], t + .45)
            g['hp'] -= wn['d']
            g['botta'] = t
            if pesante:
                atterra(g)
            e['d'] = 1.0 + (1.4 if pesante else .45)
            g['shot'] = max(g['shot'], t + .45)
            e['fire'] = t + random.uniform(.9, 2.0)
        if g['hp'] > 0 and t >= g['shot']:
            vicini = [e for e in vivi if e['d'] <= wg['r'] + .55 + 1.2]
            if vicini:
                b = min([e for e in vicini if t >= e['stun']] or vicini, key=lambda e: e['d'])
                g['shot'] = t + wg['i'] + ritardo
                pesante = w_gio == 336 or g['combo'] == 2
                g['combo'] = (g['combo'] + 1) % 3
                if random.random() < mira:
                    b['hp'] -= wg['d']
                    if pesante:
                        atterra(b)
                    b['d'] = 1.0 + (1.4 if pesante else .45)
                    b['shot'] = max(b['shot'], t + .45)
        t += dt
    return g['hp'], t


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
        ped, a_metri = {}, {}
        qui = (m.get("startPoi"), m.get("startOffset") or {})     # dove sta il giocatore: partenza, poi l'ultimo arrivo
        for s in m.get("steps", []):
            t = s["type"]
            if t == "giveWeapon":
                arma = s["weapon"]
            elif t in ("goto", "deliver") and s.get("poi"):
                qui = (s["poi"], s.get("offset") or {})
            elif t == "spawnPeds":
                ped[s["tag"]] = s
                o = s.get("offset") or {}
                if s.get("poi", qui[0]) == qui[0]:      # stesso luogo: i metri si leggono dagli offset
                    a_metri[s["tag"]] = math.hypot(o.get("x", 0) - qui[1].get("x", 0), o.get("y", 0) - qui[1].get("y", 0))
            elif t in ("killAll", "protect") and s.get("tag") in ped:
                p = ped[s["tag"]]
                w = p.get("weapon", -1) if p.get("weapon", -1) > 0 else 0
                n = p.get("count", 1)
                alleato = next((x["weapon"] for x in ped.values() if x.get("behaviour") == "ally" and x.get("weapon", -1) > 336), None)
                nome = f"{m['id']} «{s['tag']}»"
                if w in (0, 336):
                    if arma not in (0, 336):
                        print(f"{nome:44s} {str(n) + ' ' + NOME[w]:18s} {NOME.get(arma, arma):13s} rissa, ma Uccio ha un'arma da fuoco")
                        continue
                    def prova(**k):
                        r = [rissa(n, w, arma, **k) for _ in range(800)]
                        v = [x[0] for x in r if x[0] > 0]
                        return 100 * len(v) / len(r), (st.mean(v) if v else 0)
                    a, c = prova(), prova(ritardo=.35, mira=.7)
                    print(f"{nome:44s} {str(n) + ' ' + NOME[w]:18s} {NOME.get(arma, arma):13s} rissa: medio {a[0]:3.0f}% vita {a[1]:3.0f}"
                          f" · poco pratico {c[0]:3.0f}% vita {c[1]:3.0f}")
                    if w == 336 and n > MAX_MAZZE:
                        avvisi.append(f"{nome}: {n} con la mazza insieme (più di {MAX_MAZZE})")
                    elif a[0] < 70:
                        avvisi.append(f"{nome}: rissa dura anche per un giocatore medio ({a[0]:.0f}% di vittorie): meno nemici, o dai la mazza prima")
                    continue
                if arma in (0, 336):
                    print(f"{nome:44s} {str(n) + ' ' + NOME[w]:18s} {NOME.get(arma, arma):13s} A MANI NUDE CONTRO ARMI DA FUOCO")
                    avvisi.append(f"{nome}: nemici con {NOME[w]} e Uccio ha solo {NOME.get(arma)}")
                    continue
                a = esito([w] * n, arma, 20, alleato=alleato)
                b = esito([w] * n, arma, 10, alleato=alleato)
                c = esito([w] * n, arma, 15, mira=.4, cambio=1.2, alleato=alleato)
                fmt = lambda e: f"{e[0]:3.0f}% vita {e[1]:3.0f}"
                d = a_metri.get(s["tag"])
                dove = "   compaiono altrove" if d is None else f"   compaiono a {d:.0f} m"
                print(f"{nome:44s} {str(n) + ' ' + NOME[w]:18s} {NOME.get(arma, arma) + (' +alleato' if alleato else ''):13s} {fmt(a):>12s} {fmt(b):>12s} {fmt(c):>18s}{dove}")
                if c[0] < 90 or c[1] < 40:
                    avvisi.append(f"{nome}: per un giocatore poco pratico è dura ({c[0]:.0f}% di vittorie, vita rimasta {c[1]:.0f})")
                if b[0] < 60 and d is not None and d < 15:
                    avvisi.append(f"{nome}: compaiono a {d:.0f} m, e da vicino (10 m) si vince solo il {b[0]:.0f}% delle volte: falli comparire più lontano")
    print()
    for a in avvisi:
        print("AVVISO", a)
    print(f"\nscontri: {len(avvisi)} cose da guardare")


if __name__ == "__main__":
    main()
