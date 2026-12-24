#!/bin/bash
# Chi sta facendo quale modello: guarda TUTTI i rami su GitHub, non solo main.
#   bash Tools/modelli_in_corso.sh
# Per ogni ramo stampa i modelli consegnati che in main non ci sono ancora e le righe di "In lavorazione" di MODELLI_ELENCO.md.
# In fondo i DOPPIONI: lo stesso modello su due rami. Le regole sono in .claude/skills/salento-modelli-3d/SKILL.md, "Tenere traccia".
cd "$(dirname "$0")/.." || exit 1
git fetch -q --prune origin '+refs/heads/*:refs/remotes/origin/*' || { echo "Non riesco a leggere i rami: il controllo non vale, riprova"; exit 1; }
modelli() {   # gli id dei modelli che ci sono in un ramo: ricette e prefab
  git ls-tree -r --name-only "$1" Modelli Assets/Salento/Resources/Salento/Landmarks |
    sed -nE 's#^(Modelli|.*/Landmarks)/([a-z0-9_]+)\.(py|prefab)$#\2#p' | sort -u
}
main=$(modelli origin/main)
tutti=""
for r in $(git for-each-ref --format='%(refname)' refs/remotes/origin | grep -v '/HEAD$\|/main$'); do
  nome=${r#refs/remotes/origin/}
  nuovi=$(comm -13 <(echo "$main") <(modelli "$r"))
  corso=$(git show "$r:Docs/Salento/MODELLI_ELENCO.md" 2>/dev/null | sed -n '/^## In lavorazione/,/^## [^I]/p' | sed -nE 's/^\|[^`]*`([a-z0-9_]+)`.*/\1/p' | sort -u)
  [ -z "$nuovi$corso" ] && continue
  echo "$nome (ultimo commit $(git log -1 --format=%cd --date=format:'%d/%m/%Y %H:%M' "$r"))"
  [ -n "$nuovi" ] && echo "  consegnati, non ancora in main: $(echo $nuovi)"
  [ -n "$corso" ] && echo "  in lavorazione: $(echo $corso)"
  tutti+=$(printf '%s\n' $nuovi $corso | sort -u)$'\n'
done
doppi=$(echo "$tutti" | grep . | sort | uniq -d)
if [ -n "$doppi" ]; then echo "DOPPIONI: $(echo $doppi)"; else echo "Nessun doppione"; fi
