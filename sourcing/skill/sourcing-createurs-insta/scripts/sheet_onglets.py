# Construit le classeur « Prospects OFM » avec 2 onglets à partir d'un CSV :
#   - « Toutes » : toute la liste, telle quelle ;
#   - « OnlyFans » : seulement les créatrices qui ont un OnlyFans (P1 puis P2).
# Usage : python3 sheet_onglets.py prospects.csv prospects.xlsx
# Le script écrit aussi prospects.xlsx.b64 : le contenu à passer tel quel dans
# `base64Content` de Google Drive `create_file`.
import base64
import csv
import sys

from openpyxl import Workbook
from openpyxl.styles import Font


def a_onlyfans(ligne):
    prio = (ligne.get("Priorité") or "").strip().upper()
    if prio in ("P1", "P2"):
        return True
    plateforme = (ligne.get("Plateforme") or "").lower()
    return "onlyfans" in plateforme or plateforme.strip() in ("of", "🔵")


def remplir(feuille, entetes, lignes):
    feuille.append(entetes)
    for cellule in feuille[1]:
        cellule.font = Font(bold=True)
    for ligne in lignes:
        feuille.append([ligne.get(c, "") for c in entetes])
    feuille.freeze_panes = "A2"


def main(src, dst):
    with open(src, newline="", encoding="utf-8-sig") as f:
        lecteur = csv.DictReader(f)
        entetes = lecteur.fieldnames
        lignes = list(lecteur)

    # P1 avant P2, en gardant l'ordre du Sheet à l'intérieur de chaque groupe.
    of = [l for l in lignes if a_onlyfans(l)]
    of.sort(key=lambda l: 0 if (l.get("Priorité") or "").strip().upper() == "P1" else 1)

    classeur = Workbook()
    toutes = classeur.active
    toutes.title = "Toutes"
    remplir(toutes, entetes, lignes)
    remplir(classeur.create_sheet("OnlyFans"), entetes, of)
    classeur.save(dst)

    with open(dst, "rb") as f:
        encode = base64.b64encode(f.read()).decode("ascii")
    with open(dst + ".b64", "w", encoding="ascii") as f:
        f.write(encode)
    print(f"Toutes : {len(lignes)} | OnlyFans : {len(of)} | base64 : {dst}.b64")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
