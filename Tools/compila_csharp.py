#!/usr/bin/env python3
"""Compila il C# del gioco senza aprire Unity: dice se ci sono errori, come la Console di Unity.

Usa le librerie vere di Unity (la stessa versione di ProjectSettings/ProjectVersion.txt) e il compilatore Roslyn.
Non avvia Unity e non serve la licenza: controlla solo che il codice si compili. Non prova il gioco.

Tre passate, come fa Unity:
  gioco    gli script del gioco, come finiscono nel gioco costruito (senza UNITY_EDITOR)
  editor   gli stessi script visti dall'editor, poi quelli di Scripts/Editor (menu Salento, importatori)
  prove    il file delle prove automatiche (se si riesce a compilare il pacchetto delle prove di Unity)

Uso, in una sessione cloud (Linux, senza Unity):
  bash Tools/librerie_unity.sh           una volta per sessione: scarica librerie e compilatore in ~/.cache/salento-unity (qualche minuto)
  python3 Tools/compila_csharp.py        mezzo minuto

Altrove:
  python3 Tools/compila_csharp.py --unity <cartella Editor/Data di Unity> [--csc <csc.dll>] [--dotnet <dotnet>]

Senza --csc cerca il compilatore dentro il dotnet installato (dotnet --list-sdks), poi fra quello che ha scaricato librerie_unity.sh.
Lo stesso controllo gira su GitHub a ogni push: .github/workflows/controlli.yml, lavoro "csharp".
Esce con 1 se c'è almeno un errore.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SCRIPT = os.path.join(ROOT, "Assets")
# avvisi che in Unity non contano: campi mai assegnati (li riempie l'Inspector) e simili
ZITTI = "0649,0414,0169,0219,0108,0114,0162,0168,1998,4014,0109,0067"


def versione():
    riga = open(os.path.join(ROOT, "ProjectSettings", "ProjectVersion.txt"), encoding="utf-8").readline()
    return riga.split(":")[1].strip()            # 6000.6.3f1


def definizioni(editor):
    v = versione()
    m = re.match(r"(\d+)\.(\d+)\.(\d+)", v)
    grande, medio = int(m.group(1)), int(m.group(2))
    d = ["UNITY_%d" % grande, "UNITY_%d_%d" % (grande, medio), "UNITY_%d_%d_%s" % (grande, medio, m.group(3)),
         "UNITY_5_3_OR_NEWER", "UNITY_STANDALONE", "UNITY_STANDALONE_WIN", "UNITY_64", "ENABLE_LEGACY_INPUT_MANAGER", "CSHARP_7_3_OR_NEWER"]
    # UNITY_2017_1_OR_NEWER ... UNITY_6000_6_OR_NEWER
    for anno in range(2017, 2024):
        for k in range(1, 5):
            d.append("UNITY_%d_%d_OR_NEWER" % (anno, k))
    for k in range(0, medio + 1):
        d.append("UNITY_6000_%d_OR_NEWER" % k)
    if editor:
        d += ["UNITY_EDITOR", "UNITY_EDITOR_64", "UNITY_EDITOR_WIN"]
    return d


def sorgenti(editor):
    tutti = glob.glob(os.path.join(SCRIPT, "**", "*.cs"), recursive=True)
    in_editor = lambda p: "/Editor/" in p.replace(os.sep, "/")
    return sorted(p for p in tutti if in_editor(p) == editor)


def compila(nome, csc, file, riferimenti, definiti, uscita, extra=()):
    """Lancia il compilatore; torna (errori, avvisi) come liste di righe."""
    with tempfile.NamedTemporaryFile("w", suffix=".rsp", delete=False, encoding="utf-8") as rsp:
        rsp.write("-nologo -noconfig -nostdlib+ -target:library -langversion:9.0 -unsafe- -debug- -optimize-\n")
        rsp.write("-nowarn:%s\n" % ZITTI)
        rsp.write('-out:"%s"\n' % uscita)
        rsp.write("-define:%s\n" % ";".join(definiti))
        for e in extra:
            rsp.write(e + "\n")
        for r in riferimenti:
            rsp.write('-r:"%s"\n' % r)
        for f in file:
            rsp.write('"%s"\n' % f)
    esito = subprocess.run(csc + ["@" + rsp.name], capture_output=True, text=True)
    os.unlink(rsp.name)
    righe = (esito.stdout + esito.stderr).splitlines()
    errori = [r for r in righe if re.search(r"\berror\b", r)]
    avvisi = [r for r in righe if re.search(r"\bwarning\b", r)]
    if esito.returncode != 0 and not errori:
        errori = righe or ["il compilatore è uscito con %d senza dire perché" % esito.returncode]
    corto = lambda r: r.replace(ROOT + os.sep, "")
    stato = "OK" if not errori else "%d ERRORI" % len(errori)
    print("%-7s %4d file  %s%s" % (nome, len(file), stato, ", %d avvisi" % len(avvisi) if avvisi else ""))
    for r in errori:
        print("   " + corto(r))
    return [corto(r) for r in errori], [corto(r) for r in avvisi]


CASA = os.path.join(os.path.expanduser("~"), ".cache", "salento-unity")      # dove scarica Tools/librerie_unity.sh


def trova_csc(args, dati):
    import shutil
    suo = os.path.join(dati, "NetCoreRuntime", "dotnet")          # il dotnet che Unity si porta dietro
    dotnet = args.dotnet or ("dotnet" if shutil.which("dotnet") else suo if os.path.exists(suo) else "dotnet")
    if args.csc:
        return [dotnet, args.csc]
    try:
        sdk = subprocess.run([dotnet, "--list-sdks"], capture_output=True, text=True).stdout.strip().splitlines()
    except FileNotFoundError:
        sdk = []
    for riga in reversed(sdk):                    # "8.0.404 [/usr/share/dotnet/sdk]"
        m = re.match(r"(\S+) \[(.+)\]", riga)
        if m:
            p = os.path.join(m.group(2), m.group(1), "Roslyn", "bincore", "csc.dll")
            if os.path.exists(p):
                return [dotnet, p]
    scaricato = os.path.join(CASA, "roslyn", "tasks", "netcore", "bincore", "csc.dll")
    if os.path.exists(scaricato):
        return [dotnet, scaricato]
    sys.exit("Non trovo il compilatore: lancia Tools/librerie_unity.sh, installa dotnet oppure passa --csc <csc.dll>")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--unity", default=os.path.join(CASA, "Editor", "Data"), help="la cartella Editor/Data di Unity (se manca: quella di Tools/librerie_unity.sh)")
    ap.add_argument("--csc", help="csc.dll di Roslyn (se manca: quello del dotnet installato)")
    ap.add_argument("--dotnet", help="l'eseguibile dotnet (se manca: quello nel PATH)")
    ap.add_argument("--avvisi", action="store_true", help="scrive anche gli avvisi (API superate e simili)")
    args = ap.parse_args()

    dati = os.path.abspath(args.unity)
    moduli = os.path.join(dati, "Managed", "UnityEngine")
    api = os.path.join(dati, "UnityReferenceAssemblies", "unity-4.8-api")
    if not os.path.isdir(moduli) or not os.path.isdir(api):
        sys.exit("In %s non ci sono le librerie di Unity (Managed/UnityEngine, UnityReferenceAssemblies): lancia prima Tools/librerie_unity.sh" % dati)
    os.environ.setdefault("DOTNET_ROLL_FORWARD", "Major")     # il compilatore può essere più vecchio del dotnet che lo fa girare
    csc = trova_csc(args, dati)

    base = sorted(glob.glob(os.path.join(api, "*.dll")) + glob.glob(os.path.join(api, "Facades", "*.dll")))
    motore = sorted(glob.glob(os.path.join(moduli, "UnityEngine*.dll")))
    editor = sorted(glob.glob(os.path.join(moduli, "UnityEditor*.dll")))
    tmp = tempfile.mkdtemp(prefix="salento_cs_")
    errori, avvisi = [], []

    def passa(*a, **k):
        e, w = compila(*a, **k)
        errori.extend(e)
        avvisi.extend(w)
        return not e

    print("Unity %s, %d script del gioco, %d dell'editor" % (versione(), len(sorgenti(False)), len(sorgenti(True))))
    passa("gioco", csc, sorgenti(False), base + motore, definizioni(False), os.path.join(tmp, "Assembly-CSharp.dll"))

    gioco_ed = os.path.join(tmp, "Assembly-CSharp-ed.dll")
    if passa("editor1", csc, sorgenti(False), base + motore + editor, definizioni(True), gioco_ed):
        # le prove automatiche usano NUnit e UnityEngine.TestRunner, che Unity tiene come sorgenti: si compilano prima
        pacchetti = os.path.join(dati, "Resources", "PackageManager", "BuiltInPackages")
        nunit = glob.glob(os.path.join(pacchetti, "com.unity.ext.nunit", "net472", "unity-custom", "nunit.framework.dll"))
        prove_src = glob.glob(os.path.join(pacchetti, "com.unity.test-framework", "UnityEngine.TestRunner", "**", "*.cs"), recursive=True)
        usa_prove = lambda p: re.search(r"^using (NUnit|UnityEngine\.TestTools)", open(p, encoding="utf-8-sig").read(), re.M)
        di_prova = [p for p in sorgenti(True) if usa_prove(p)]
        normali = [p for p in sorgenti(True) if p not in di_prova]
        passa("editor2", csc, normali, base + motore + editor + [gioco_ed], definizioni(True), os.path.join(tmp, "Assembly-CSharp-Editor.dll"))
        if di_prova and nunit and prove_src:
            # il pacchetto di Unity non è codice nostro: se non si compila da solo le prove si saltano, senza contarlo come errore
            runner = os.path.join(tmp, "UnityEngine.TestRunner.dll")
            runner_ed = os.path.join(tmp, "UnityEditor.TestRunner.dll")
            prove_ed = glob.glob(os.path.join(pacchetti, "com.unity.test-framework", "UnityEditor.TestRunner", "**", "*.cs"), recursive=True)
            altre = sorted(p for p in glob.glob(os.path.join(dati, "Managed", "*.dll"))      # Cecil e compagnia, che il pacchetto dell'editor usa
                           if not os.path.basename(p).startswith(("UnityEngine", "UnityEditor")))
            zitto = ["-nowarn:0618,0612,0436,1701,1702"]
            e, _ = compila("(unity)", csc, prove_src, base + motore + editor + nunit, definizioni(True), runner, extra=zitto)
            if not e:
                e, _ = compila("(unity)", csc, prove_ed, base + motore + editor + nunit + altre + [runner], definizioni(True), runner_ed, extra=zitto)
            if e:
                print("   il pacchetto delle prove di Unity non si compila da solo: salto %d file di prove" % len(di_prova))
            else:
                passa("prove", csc, di_prova + normali, base + motore + editor + nunit + [gioco_ed, runner, runner_ed], definizioni(True),
                      os.path.join(tmp, "Prove.dll"))
        elif di_prova:
            print("prove   saltate: manca il pacchetto delle prove di Unity")

    superate = [a for a in avvisi if "CS0618" in a or "CS0612" in a]
    if superate:
        print("%d usi di API superate (in Unity sono avvisi gialli)%s" % (len(superate), ":" if args.avvisi else "; --avvisi per vederli"))
    if args.avvisi:
        for a in sorted(set(avvisi)):
            print("   " + a)
    print("C#: %d errori" % len(errori))
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
