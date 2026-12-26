#!/bin/bash
# Scarica quello che serve a Tools/compila_csharp.py per compilare il C# del gioco dove Unity non c'è (sessioni cloud, Linux):
# le librerie di Unity della versione del progetto e un compilatore. Unity non viene installato né avviato: niente licenza.
#
#   bash Tools/librerie_unity.sh [cartella]      (se non la dici: ~/.cache/salento-unity)
#
# Il pacchetto di Unity per Linux pesa 4 GB: si legge mentre arriva e si tengono solo 300 MB. Ci vuole qualche minuto;
# se la cartella c'è già non scarica niente.
set -euo pipefail
qui="$(cd "$(dirname "$0")/.." && pwd)"
dove="${1:-$HOME/.cache/salento-unity}"
versione="$(sed -n 's/^m_EditorVersion: //p' "$qui/ProjectSettings/ProjectVersion.txt")"
revisione="$(sed -n 's/^m_EditorVersionWithRevision: .*(\(.*\))/\1/p' "$qui/ProjectSettings/ProjectVersion.txt")"
mkdir -p "$dove"

if [ "$(cat "$dove/versione.txt" 2>/dev/null)" != "$versione" ]; then
    echo "Scarico le librerie di Unity $versione (4 GB da leggere, qualche minuto)..."
    rm -rf "$dove/Editor"
    curl -sSL --retry 3 "https://download.unity3d.com/download_unity/$revisione/LinuxEditorInstaller/Unity-$versione.tar.xz" \
        | tar -xJ -C "$dove" --wildcards \
            'Editor/Data/Managed/*' \
            'Editor/Data/UnityReferenceAssemblies/*' \
            'Editor/Data/NetCoreRuntime/*' \
            'Editor/Data/Resources/PackageManager/BuiltInPackages/com.unity.test-framework/*' \
            'Editor/Data/Resources/PackageManager/BuiltInPackages/com.unity.ext.nunit/*'
    echo "$versione" > "$dove/versione.txt"
fi

# il compilatore: quello del dotnet installato, se c'è; se no Roslyn da NuGet, che gira col dotnet che Unity si porta dietro
if ! command -v dotnet >/dev/null && [ ! -f "$dove/roslyn/tasks/netcore/bincore/csc.dll" ]; then
    echo "Scarico il compilatore (Roslyn, 20 MB)..."
    mkdir -p "$dove/roslyn"
    curl -sSL --retry 3 -o "$dove/roslyn/roslyn.zip" "https://api.nuget.org/v3-flatcontainer/microsoft.net.compilers.toolset/4.8.0/microsoft.net.compilers.toolset.4.8.0.nupkg"
    python3 -c "import sys, zipfile; z = zipfile.ZipFile(sys.argv[1]); z.extractall(sys.argv[2], [n for n in z.namelist() if n.startswith('tasks/netcore/bincore/')])" "$dove/roslyn/roslyn.zip" "$dove/roslyn"
    rm "$dove/roslyn/roslyn.zip"
fi
du -sh "$dove" | sed 's/\t.*//; s/^/Pronto: /'
echo "Adesso: python3 Tools/compila_csharp.py"
