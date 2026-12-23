#!/usr/bin/env python3
"""
Il mosaico della lupa in Piazza Sant'Oronzo a Lecce (Giuseppe Nicolardi, 1953): lo stemma della città nel pavimento, e l'ovale di basole
scure che ha attorno.

    python3 Tools/modelli/lecce_mosaico.py [anteprima.png]     # Props/lecce_mosaico.json e Textures/props/lecce_mosaico_*.png

Non serve Blender. Il disegno è ricalcato a mano su foto raddrizzate (misure e fonti: Tools/sorgenti/lecce_mosaico/LEGGIMI.md):
nessuna foto finisce nella texture. In gioco lo posa il campo "arredi" di lecce_santoronzo in world.json.
Coordinate del disegno in metri: x verso destra, y verso il basso, dal vertice in alto a sinistra guardando la corona dritta.
"""
import math
import os
import random
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from campagna_arredi import TEX, V, Modello  # noqa: E402

LARGO, ALTO = 4.15, 6.90
ASSE = 2.10                                    # l'asse dello stemma
FINE = 480                                     # pixel per metro del disegno, prima di rimpicciolirlo
LATO = 512                                     # due texture quadrate: metà alta e metà bassa
BORDO = 8                                      # pixel in comune fra le due metà: la giunta non si vede
QUOTA_OVALE, SPESSORE = 0.032, 0.040           # uno sull'altro sopra il basolato della piazza (0,024), senza farci inciampare
GIRO = 85.0                                    # verso dove guarda la corona, in gradi da nord: lo stesso numero del campo "arredi"
BASOLE = 6.4                                   # metri coperti dalla texture delle basole scure

# l'orlo dell'ovale: metri a est e a nord del centro del mosaico, dalle ortofoto (non è un'ellisse: a nord-ovest è schiacciato)
OVALE = [(0, 13.75), (1.97, 13.95), (3.98, 14.10), (6.04, 14.15), (8.18, 13.95), (10.44, 13.50), (12.85, 12.80), (15.39, 11.81), (18.00, 10.39), (20.49, 8.49),
         (22.58, 6.05), (23.88, 3.14), (24.08, 0), (23.16, -3.05), (21.37, -5.73), (19.10, -7.91), (16.67, -9.62), (14.26, -10.94), (11.93, -11.93), (9.70, -12.64),
         (7.57, -13.12), (5.55, -13.40), (3.63, -13.53), (1.79, -13.57), (0, -13.57), (-1.79, -13.56), (-3.63, -13.53), (-5.57, -13.45), (-7.66, -13.26),
         (-9.89, -12.89), (-12.25, -12.25), (-14.73, -11.30), (-17.23, -9.95), (-19.65, -8.14), (-21.72, -5.82), (-23.12, -3.04), (-23.54, 0), (-22.87, 3.01),
         (-21.30, 5.71), (-19.16, 7.94), (-16.78, 9.60), (-14.38, 10.85), (-12.07, 11.70), (-9.88, 12.32), (-7.82, 12.70), (-5.83, 12.98), (-3.89, 13.25), (-1.95, 13.50)]

# ---------------------------------------------------------------- colori: tinta media delle tessere e quanto cambiano fra loro
TINTE = {
    "breccia": ((180, 126, 90), .0), "fascia": ((182, 128, 108), .0), "bianco": ((222, 217, 206), .045), "filo": ((232, 228, 218), .03),
    "lupa": ((43, 43, 48), .16), "tronco": ((128, 131, 112), .14), "ramo": ((88, 92, 82), .10), "foglia": ((114, 119, 98), .12),
    "foglia2": ((138, 141, 118), .11), "cupola": ((134, 70, 48), .08), "ghianda": ((220, 154, 82), .08),
    "corona": ((200, 164, 110), .07), "corona2": ((170, 128, 84), .07), "corona3": ((122, 110, 98), .10), "porta": ((140, 78, 54), .08)}
NOMI = list(TINTE)
# le scaglie di marmo della breccia: rosso, ocra, rosa, chiaro
SCAGLIE = [((162, 100, 84), 6), ((184, 124, 94), 7), ((196, 146, 106), 5), ((148, 90, 82), 3), ((204, 170, 140), 2), ((212, 194, 170), 1)]

# ---------------------------------------------------------------- il disegno
SCUDO = [(.71, 2.47), (.77, 2.55), (.81, 2.65), (.83, 2.80), (.82, 5.12), (.84, 5.32), (.91, 5.49), (1.04, 5.64), (1.20, 5.75), (1.40, 5.825),
         (1.60, 5.865), (1.75, 5.915), (1.90, 5.985), (2.02, 6.055), (2.10, 6.11)]

LUPA = """1.41 4.84 1.425 4.825 1.46 4.79 1.50 4.74 1.53 4.70 1.555 4.685 1.55 4.65 1.553 4.605 1.575 4.625 1.598 4.655 1.64 4.66 1.65 4.64 1.68 4.605
1.71 4.60 1.715 4.63 1.73 4.665 1.76 4.685 1.80 4.705 1.85 4.735 1.90 4.765 1.95 4.785 2.0 4.797 2.1 4.80 2.2 4.80 2.3 4.805 2.4 4.812 2.47 4.818
2.52 4.838 2.57 4.87 2.60 4.90 2.63 4.91 2.66 4.915 2.69 4.945 2.71 4.98 2.73 5.01 2.75 5.027 2.735 5.032 2.755 5.07 2.757 5.10 2.745 5.095 2.755 5.125
2.737 5.12 2.74 5.16 2.72 5.135 2.71 5.155 2.70 5.14 2.69 5.115 2.67 5.09 2.655 5.05 2.635 5.02 2.62 4.965 2.61 4.958 2.615 5.0 2.60 5.04 2.585 5.09
2.59 5.14 2.605 5.19 2.615 5.215 2.65 5.22 2.69 5.235 2.71 5.27 2.72 5.32 2.715 5.37 2.70 5.40 2.69 5.407 2.65 5.40 2.61 5.395 2.63 5.37 2.665 5.345
2.67 5.32 2.64 5.295 2.60 5.28 2.54 5.26 2.48 5.235 2.45 5.21 2.425 5.18 2.415 5.16 2.405 5.19 2.405 5.225 2.42 5.26 2.43 5.29 2.42 5.31 2.39 5.34
2.36 5.38 2.34 5.385 2.31 5.37 2.30 5.355 2.32 5.34 2.35 5.325 2.365 5.30 2.36 5.26 2.345 5.22 2.32 5.195 2.28 5.15 2.25 5.125 2.22 5.10 2.195 5.125
2.165 5.158 2.14 5.135 2.115 5.12 2.09 5.135 2.055 5.155 2.02 5.14 2.0 5.11 1.99 5.15 1.985 5.2 1.99 5.27 2.0 5.32 2.0 5.355 1.97 5.385 1.95 5.42
1.935 5.45 1.92 5.463 1.88 5.462 1.86 5.455 1.855 5.44 1.84 5.435 1.843 5.415 1.87 5.405 1.90 5.40 1.93 5.37 1.935 5.33 1.925 5.27 1.91 5.20 1.895 5.145
1.86 5.155 1.81 5.175 1.76 5.188 1.72 5.185 1.70 5.20 1.685 5.225 1.67 5.27 1.65 5.29 1.638 5.34 1.63 5.365 1.61 5.367 1.60 5.355 1.585 5.365
1.577 5.355 1.58 5.31 1.60 5.27 1.62 5.22 1.64 5.17 1.66 5.15 1.70 5.125 1.75 5.105 1.78 5.09 1.80 5.055 1.78 5.02 1.74 4.98 1.71 4.95 1.69 4.92
1.67 4.89 1.64 4.875 1.61 4.87 1.57 4.88 1.53 4.892 1.50 4.89 1.48 4.88 1.45 4.883 1.43 4.875 1.41 4.855"""

# i segni bianchi dentro la lupa: orecchie, collo, spalla, zampe, pancia, muso, denti
SEGNI = """1.55 4.685 1.595 4.66|1.645 4.665 1.63 4.69 1.61 4.73|1.70 4.65 1.68 4.69 1.683 4.73 1.695 4.76 1.685 4.80 1.65 4.835|1.745 4.745 1.73 4.78 1.715 4.82 1.685 4.865
1.84 4.80 1.82 4.85 1.79 4.90 1.775 4.95|1.825 4.97 1.805 5.01 1.82 5.06 1.845 5.10 1.86 5.145|1.858 5.01 1.865 5.06 1.88 5.11 1.895 5.14|1.94 5.035 1.957 5.055 1.968 5.10
1.957 5.205 1.96 5.24 1.953 5.28|2.135 5.078 2.2 5.06 2.25 5.043 2.32 5.03 2.39 5.045 2.39 5.11 2.355 5.14 2.31 5.09 2.28 5.145|2.395 5.265 2.40 5.30|2.65 5.25 2.68 5.28
2.31 5.355 2.36 5.345|2.64 5.395 2.665 5.378 2.69 5.38|1.853 5.44 1.90 5.43|1.885 5.458 1.92 5.43 1.93 5.408|1.605 5.30 1.60 5.35|1.625 5.31 1.617 5.36
1.51 4.765 1.49 4.80 1.468 4.825|1.44 4.845 1.46 4.845 1.468 4.86|1.535 4.742 1.56 4.747 1.577 4.77|1.505 4.868 1.53 4.862|1.54 4.858 1.55 4.855|1.562 4.843 1.572 4.84|1.578 4.826 1.588 4.824"""

RADICI = """2.077 4.08 2.077 4.5 2.07 4.65 2.06 4.8 2.045 5.15 2.04 5.25 2.033 5.48 1.98 5.53 1.92 5.57 1.87 5.58 1.86 5.61 1.82 5.635 1.775 5.67 1.77 5.69 1.86 5.66 1.85 5.715
1.80 5.745 1.77 5.77 1.775 5.785 1.84 5.755 1.90 5.73 1.93 5.74 1.92 5.65 1.97 5.64 1.985 5.70 2.0 5.72 1.995 5.63 2.05 5.605 2.08 5.66 2.06 5.74 2.055 5.80 2.09 5.75
2.095 5.84 2.055 5.87 2.06 5.885 2.10 5.87 2.105 5.92 2.10 6.0 2.12 5.96 2.15 5.90 2.20 5.855 2.235 5.855 2.22 5.82 2.225 5.74 2.26 5.78 2.27 5.76 2.26 5.68 2.235 5.61
2.30 5.60 2.33 5.66 2.345 5.69 2.33 5.61 2.38 5.62 2.43 5.645 2.47 5.64 2.49 5.70 2.51 5.66 2.55 5.675 2.53 5.64 2.49 5.61 2.46 5.58 2.50 5.545 2.42 5.55 2.35 5.54
2.29 5.51 2.24 5.50 2.25 5.25 2.255 5.15 2.255 4.8 2.265 4.5 2.265 4.08"""

# i quattro rami grossi che escono dal tronco
RAMI = ["1.995 3.80 1.99 3.86 2.01 3.93 2.035 4.0 2.07 4.06 2.077 4.12 2.14 4.12 2.10 4.02 2.07 3.96 2.035 3.92 2.015 3.86 2.015 3.80",
        """2.02 3.80 2.07 3.845 2.10 3.90 2.11 4.0 2.11 4.12 2.17 4.12 2.16 4.0 2.155 3.90 2.17 3.84 2.21 3.80 2.24 3.765 2.21 3.765 2.16 3.79 2.15 3.74 2.155 3.65
        2.15 3.57 2.135 3.49 2.12 3.49 2.13 3.57 2.135 3.65 2.12 3.74 2.11 3.80 2.08 3.79 2.03 3.78""",
        "2.30 3.78 2.32 3.84 2.32 3.90 2.28 4.0 2.265 4.12 2.19 4.12 2.20 3.98 2.22 3.92 2.26 3.87 2.285 3.83"]

RAMETTI = """1.91 3.73 1.98 3.77 2.04 3.80|1.95 3.72 1.945 3.6 1.95 3.5 1.985 3.45 1.97 3.35 1.965 3.28|1.985 3.45 2.05 3.42 2.10 3.41|2.155 3.6 2.21 3.55
2.17 3.42 2.21 3.36 2.235 3.28 2.23 3.17 2.26 3.08|2.16 3.16 2.11 3.11 2.085 3.08 2.08 3.0 2.055 2.9|2.085 2.98 2.15 2.93|2.25 3.70 2.31 3.61 2.39 3.54 2.45 3.52
2.30 3.78 2.38 3.71 2.47 3.63 2.495 3.52 2.51 3.42 2.55 3.31|2.48 3.62 2.54 3.72 2.61 3.77 2.76 3.80|2.55 3.515 2.66 3.55 2.80 3.57 2.95 3.59|2.40 3.52 2.48 3.60
2.30 3.79 2.40 3.81 2.47 3.86 2.50 3.90|2.61 3.2 2.61 3.1 2.63 3.0 2.62 2.96|2.61 3.11 2.72 3.07|2.60 3.17 2.54 3.10|2.40 2.93 2.43 2.99 2.46 3.03|2.42 3.33 2.48 3.42
2.59 3.47 2.64 3.41 2.72 3.34 2.85 3.30|2.69 3.52 2.73 3.62|1.75 3.63 1.66 3.57 1.60 3.52 1.55 3.42 1.51 3.33 1.47 3.23 1.45 3.17 1.38 3.1|1.55 3.42 1.46 3.36 1.35 3.34
1.65 3.63 1.65 3.57 1.68 3.53|1.65 3.63 1.70 3.65|1.50 3.80 1.60 3.79 1.68 3.71 1.75 3.65|1.82 3.54 1.80 3.45 1.78 3.34 1.745 3.25 1.76 3.15 1.74 3.05 1.74 2.95
1.66 3.17 1.71 3.18 1.75 3.23|1.82 3.54 1.9 3.58 1.94 3.61|1.53 3.33 1.56 3.28|1.50 3.55 1.60 3.52|2.76 3.80 2.77 3.83|1.90 3.40 1.97 3.38|1.92 3.80 1.86 3.86"""

# foglie: attacco, punta, larghezza in centimetri
FOGLIE = """2.10 2.90 2.055 2.72 5|2.10 2.90 2.145 2.72 6|2.05 2.90 1.92 2.80 5|2.05 2.90 1.91 2.86 5|2.055 2.89 2.01 2.76 5|2.18 2.90 2.24 2.74 5|2.19 2.91 2.33 2.83 5|2.16 2.92 2.30 2.96 5
2.08 2.97 1.95 3.00 5|2.07 3.08 1.95 3.05 5|2.12 3.10 2.18 2.99 4|1.74 2.96 1.73 2.84 5|1.75 2.95 1.85 2.83 6|1.76 2.97 1.90 2.90 5|1.77 2.98 1.90 2.98 4|1.68 3.06 1.62 2.92 5
1.60 3.04 1.50 2.94 5|1.61 3.10 1.49 3.05 5|1.61 3.12 1.53 3.12 4|1.63 3.10 1.56 3.00 4|1.75 3.12 1.90 3.07 5|1.74 3.11 1.64 3.10 4|1.40 3.14 1.32 3.05 6|1.41 3.13 1.29 3.16 4
1.45 3.18 1.47 3.09 4|1.49 3.30 1.38 3.20 5|1.50 3.28 1.51 3.18 4|1.53 3.30 1.61 3.21 4|1.33 3.33 1.27 3.21 5|1.32 3.34 1.15 3.25 6|1.33 3.35 1.14 3.36 4|1.34 3.36 1.25 3.47 5
1.55 3.42 1.60 3.31 4|1.52 3.48 1.36 3.43 5|1.55 3.51 1.38 3.55 5|1.41 3.60 1.14 3.52 6|1.41 3.60 1.10 3.66 7|1.41 3.61 1.33 3.72 6|1.38 3.62 1.20 3.71 6|1.40 3.58 1.27 3.52 5
1.65 3.58 1.49 3.59 5|1.64 3.63 1.44 3.67 5|1.64 3.64 1.56 3.77 5|1.60 3.67 1.47 3.75 5|1.76 3.65 1.63 3.73 5|1.68 3.53 1.61 3.47 5|1.68 3.54 1.73 3.42 6|1.73 3.60 1.79 3.46 5
1.77 3.34 1.62 3.40 5|1.77 3.32 1.63 3.29 4|1.76 3.28 1.68 3.23 4|1.78 3.32 1.83 3.22 4|1.84 3.43 1.85 3.29 5|1.90 3.41 1.98 3.33 5|1.93 3.28 1.86 3.14 5|1.94 3.28 1.99 3.16 5
1.97 3.36 2.06 3.19 6|2.10 3.37 2.06 3.27 5|2.10 3.36 2.13 3.26 4|2.11 3.40 2.22 3.32 4|2.11 3.56 2.02 3.44 5|1.96 3.60 2.02 3.48 6|1.94 3.61 1.82 3.53 6|1.95 3.71 2.07 3.62 5
1.86 3.66 1.74 3.70 5|1.99 3.80 1.83 3.78 5|2.03 3.80 2.10 3.64 6|2.27 3.76 2.17 3.64 6|2.21 3.52 2.26 3.35 7|2.21 3.56 2.32 3.49 5|2.23 3.21 2.07 3.15 5|2.23 3.22 2.19 3.09 5
2.23 3.24 2.10 3.20 4|2.25 3.29 2.37 3.15 6|2.28 3.05 2.39 2.98 4|2.31 3.08 2.39 3.09 3|2.40 2.92 2.37 2.77 5|2.41 2.92 2.46 2.79 5|2.62 2.96 2.49 2.89 5|2.62 2.97 2.48 2.95 4
2.62 2.93 2.53 2.82 5|2.63 2.95 2.66 2.81 5|2.65 2.96 2.70 2.88 4|2.72 3.02 2.63 3.05 4|2.60 3.10 2.44 3.05 5|2.73 3.06 2.86 2.92 6|2.74 3.07 2.90 2.98 5|2.61 3.24 2.76 3.16 6
2.46 3.32 2.41 3.15 6|2.46 3.32 2.51 3.13 5|2.50 3.33 2.58 3.18 5|2.52 3.32 2.62 3.23 5|2.45 3.35 2.33 3.30 4|2.58 3.47 2.60 3.33 5|2.67 3.40 2.70 3.27 5|2.83 3.30 2.80 3.18 5
2.86 3.29 2.92 3.10 5|2.85 3.28 2.94 3.22 5|2.88 3.30 3.02 3.36 6|2.86 3.37 2.95 3.48 5|2.70 3.38 2.82 3.38 5|2.70 3.39 2.76 3.44 4|2.35 3.56 2.40 3.40 5|2.41 3.52 2.47 3.39 4
2.30 3.61 2.46 3.61 4|2.70 3.55 2.66 3.44 5|2.79 3.57 2.80 3.44 5|2.79 3.57 2.93 3.51 5|2.90 3.60 3.07 3.55 4|2.71 3.58 2.75 3.68 5|2.70 3.70 2.55 3.66 5|2.56 3.66 2.68 3.59 4
2.86 3.61 3.04 3.70 7|2.88 3.62 3.00 3.74 6|2.87 3.63 2.89 3.79 6|2.88 3.60 3.03 3.61 5|2.33 3.80 2.48 3.71 5|2.50 3.80 2.56 3.71 5|2.52 3.80 2.65 3.77 4|2.67 3.77 2.86 3.79 5
2.53 3.84 2.71 3.87 6|2.47 3.85 2.36 3.99 6|2.47 3.86 2.47 3.98 4|2.55 3.88 2.66 4.00 6|2.77 3.83 2.77 4.01 7|2.78 3.83 2.94 3.88 7|2.79 3.85 2.90 3.97 6|1.51 3.80 1.32 3.76 6
1.59 3.82 1.46 3.93 7|1.50 3.85 1.27 3.86 7|1.50 3.86 1.33 3.92 5|1.50 3.88 1.42 3.95 5|1.83 3.87 1.72 3.80 7|1.82 3.86 1.77 3.75 6|1.84 3.90 1.60 3.92 7|1.84 3.92 1.81 4.03 6
1.85 3.91 1.86 4.05 5|1.86 3.90 1.93 4.03 6|1.68 3.88 1.60 3.86 3"""

GHIANDE = """1.95 3.13 1.94 3.06|1.65 3.18 1.65 3.26|1.49 3.38 1.45 3.31|1.695 3.50 1.69 3.43|1.835 3.45 1.85 3.38|1.88 3.66 1.87 3.73|2.115 3.42 2.14 3.48|2.28 3.07 2.33 3.03
2.40 3.48 2.43 3.41|2.71 2.94 2.71 3.02|2.70 3.16 2.68 3.23|2.90 3.35 2.94 3.36|2.81 3.64 2.81 3.71|1.43 3.84 1.41 3.90|2.51 3.90 2.53 3.96"""


def punti(s):
    n = [float(q) for q in s.split()]
    return list(zip(n[::2], n[1::2]))


def elenco(s):
    return [q for riga in s.split("\n") for q in riga.split("|") if q.strip()]


def specchia(p):
    return [(2 * ASSE - x, y) for x, y in p]


def disegno():
    """A quale pezzo del disegno appartiene ogni punto: una mappa di numeri, NOMI[numero]."""
    im = Image.new("L", (round(LARGO * FINE), round(ALTO * FINE)), NOMI.index("fascia"))
    d = ImageDraw.Draw(im)
    px = lambda p: [(x * FINE, y * FINE) for x, y in p]
    pieno = lambda nome, p: d.polygon(px(p), fill=NOMI.index(nome))

    def linea(nome, p, w):
        r = w * FINE / 2
        d.line(px(p), fill=NOMI.index(nome), width=round(r * 2))
        for x, y in px(p):
            d.ellipse((x - r, y - r, x + r, y + r), fill=NOMI.index(nome))

    # la cornice: fascia, filo bianco, fondo di breccia
    a, b, c, e = .285, .22, LARGO - .285, ALTO - .30
    pieno("filo", [(a, b), (c, b), (c, e), (a, e)])
    f = .035
    pieno("breccia", [(a + f, b + f), (c - f, b + f), (c - f, e - f), (a + f, e - f)])
    corona(pieno, linea)
    scudo = SCUDO + specchia(SCUDO)[-2::-1]
    pieno("bianco", scudo)
    linea("filo", scudo + scudo[:1], .03)

    for q in elenco(RAMETTI): linea("ramo", punti(q), .014)
    for i, q in enumerate(elenco(FOGLIE)):
        x0, y0, x1, y1, w = (float(n) for n in q.split())
        foglia(pieno, linea, (x0, y0), (x1, y1), w / 100, "foglia2" if i % 3 == 1 else "foglia")
    for q in elenco(GHIANDE):
        (x0, y0), (x1, y1) = punti(q)
        t = math.atan2(y1 - y0, x1 - x0)
        ovale = lambda cx, cy, l, w: [(cx + math.cos(t) * l * math.cos(k) - math.sin(t) * w * math.sin(k), cy + math.sin(t) * l * math.cos(k)
                                       + math.cos(t) * w * math.sin(k)) for k in np.linspace(0, 2 * math.pi, 20)]
        pieno("ghianda", ovale(x0 * .4 + x1 * .6, y0 * .4 + y1 * .6, .038, .025))
        pieno("cupola", ovale(x0, y0, .026, .031))
    pieno("tronco", punti(RADICI))
    for q in RAMI: pieno("tronco", punti(q))
    pieno("lupa", punti(LUPA))
    for q in elenco(SEGNI): linea("filo", punti(q), .011)
    linea("filo", [(1.543, 4.759), (1.556, 4.771), (1.543, 4.783), (1.530, 4.771), (1.543, 4.759)], .006)      # l'occhio
    return np.asarray(im)


def foglia(pieno, linea, a, b, w, tinta):
    """Foglia di leccio a punta, coi denti appena accennati."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy)
    ux, uy = dx / l, dy / l
    lato = [(0, .05), (.15, .55), (.32, .95), (.42, .80), (.55, 1.), (.68, .62), (.78, .66), (1, 0)]
    giro = [(t, k) for t, k in lato] + [(t, -k) for t, k in lato[::-1]]
    pieno(tinta, [(a[0] + ux * t * l - uy * k * w / 2, a[1] + uy * t * l + ux * k * w / 2) for t, k in giro])


def corona(pieno, linea):
    """La corona di città: cinque torri merlate, quattro merli fra l'una e l'altra, la porta e il bordo visto da sotto."""
    due = lambda f, nome, p, *k: (f(nome, p, *k), f(nome, specchia(p), *k))
    arco = lambda y0, y1, x0, n=15: [(ASSE + x0 * t, y1 + (y0 - y1) * t * t) for t in np.linspace(-1, 1, n)]      # y0 ai lati, y1 in mezzo
    fianco = [(.82, 1.0), (.89, 1.155), (.98, 1.21), (1.05, 1.42), (1.20, 1.80), (1.20, 1.86)]
    sotto = arco(1.86, 2.055, .90)
    pieno("corona", fianco + sotto + specchia(fianco)[::-1] + [(2.94, 1.20), (1.26, 1.20)])
    torri = [[(1.89, .71), (2.31, .71), (2.28, 1.0), (2.30, 1.3), (1.90, 1.3), (1.92, 1.0)]]
    for t in ([(.82, 1.0), (1.12, .865), (1.19, 1.17), (1.20, 1.35), (1.02, 1.32), (.98, 1.21), (.89, 1.155)],
              [(1.33, .795), (1.66, .73), (1.68, .97), (1.72, 1.3), (1.42, 1.35), (1.45, 1.0), (1.38, .98)]):
        torri += [t, specchia(t)]
    for t in torri: pieno("corona", t)
    # ombre: sotto i merli delle torri, corsi di pietra, lati in ombra
    due(pieno, "corona2", [(.905, 1.17), (1.18, 1.10), (1.19, 1.15), (.96, 1.205)])
    due(pieno, "corona2", [(1.38, .97), (1.675, .93), (1.68, .97), (1.41, 1.005)])
    pieno("corona2", [(1.92, .955), (2.28, .955), (2.28, .99), (1.92, .99)])
    linea("corona2", arco(1.43, 1.24, .97), .014)
    due(pieno, "corona2", [(1.07, 1.46), (1.30, 1.42), (1.42, 1.72), (1.21, 1.80)])
    # la bocca della corona: interno ocra, fascia grigia
    pieno("corona2", arco(1.85, 1.62, .88) + arco(1.84, 2.03, .88)[::-1])
    pieno("corona", [(1.90, 1.78), (2.30, 1.78), (2.24, 2.02), (1.96, 2.02)])
    linea("corona3", arco(1.83, 1.70, .84), .055)
    linea("corona", arco(1.80, 1.635, .87), .03)
    # porta e feritoie
    pieno("porta", [(2.045, 1.60), (2.045, 1.42), (2.07, 1.385), (2.13, 1.385), (2.155, 1.42), (2.155, 1.60)])
    pieno("corona3", [(2.045, 1.60), (2.045, 1.42), (2.07, 1.385), (2.09, 1.385), (2.09, 1.60)])
    due(linea, "corona3", [(1.52, 1.46), (1.52, 1.50)], .05)
    # merli a coda di rondine fra le torri, bianchi con la feritoia
    for m, cx in (([(1.20, 1.19), (1.26, 1.10), (1.27, 1.05), (1.31, .99), (1.35, 1.04), (1.40, .99), (1.45, 1.02), (1.47, 1.07), (1.45, 1.22), (1.41, 1.36), (1.34, 1.30), (1.22, 1.24)], (1.335, 1.12)),
                  ([(1.665, .97), (1.69, 1.02), (1.74, 1.02), (1.75, .96), (1.79, .91), (1.84, .96), (1.85, 1.02), (1.90, 1.01), (1.92, .97), (1.94, 1.04), (1.90, 1.14), (1.86, 1.25), (1.80, 1.25), (1.70, 1.11)], (1.80, 1.05))):
        due(pieno, "filo", m)
        due(linea, "corona2", [(cx[0], cx[1] - .03), (cx[0], cx[1] + .03)], .032)
    # contorno bianco e merlatura
    due(linea, "filo", [(1.20, 1.86)] + fianco[::-1][1:] + [(1.12, .865), (1.19, 1.17)], .024)
    due(linea, "filo", [(1.38, .98), (1.33, .795), (1.66, .73), (1.68, .97)], .024)
    linea("filo", [(1.92, .97), (1.89, .71), (2.31, .71), (2.28, .97)], .024)
    linea("filo", sotto, .035)
    for (x0, y0), (x1, y1) in (((.82, 1.0), (1.12, .865)), ((1.33, .795), (1.66, .73)), ((1.89, .71), (2.31, .71))):
        for t in (.2, .4, .6, .8):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            due(linea, "filo", [(x, y), (x + .012, y + .075)], .018)


# ---------------------------------------------------------------- le tessere

def tessere(passo, seme):
    """Tessere tagliate a mano: a quale tessera sta ogni punto e quanto è vicino alla fuga (0 = sulla fuga)."""
    rng = np.random.default_rng(seme)
    w, h = round(LARGO * FINE), round(ALTO * FINE)
    p = passo * FINE
    nx, ny = int(w / p) + 3, int(h / p) + 3
    cx = (np.arange(nx)[None, :] - .5 + rng.uniform(-.36, .36, (ny, nx)) + (np.arange(ny) % 2)[:, None] * .5) * p
    cy = (np.arange(ny)[:, None] - .5 + rng.uniform(-.36, .36, (ny, nx))) * p
    chi, fuga = np.zeros((h, w), np.int32), np.zeros((h, w), np.float32)
    x = np.arange(w, dtype=np.float32)[None, :]
    for r0 in range(0, h, 400):
        y = np.arange(r0, min(h, r0 + 400), dtype=np.float32)[:, None]
        gx, gy = (x / p + .5).astype(int), (y / p + .5).astype(int)
        d1 = np.full((len(y), w), 1e9, np.float32)
        d2, id1 = d1.copy(), np.zeros((len(y), w), np.int32)
        for j in (-1, 0, 1):
            for i in (-2, -1, 0, 1):
                a, b = np.clip(gx + i, 0, nx - 1), np.clip(gy + j, 0, ny - 1)
                q = np.broadcast_to(b, d1.shape) * nx + a
                d = np.hypot(cx.ravel()[q] - x, cy.ravel()[q] - y).astype(np.float32)
                meno = d < d1
                d2 = np.where(meno, d1, np.minimum(d2, d))
                d1, id1 = np.where(meno, d, d1), np.where(meno, q, id1)
        chi[r0:r0 + 400], fuga[r0:r0 + 400] = id1, (d2 - d1) / p
    return chi, fuga, nx * ny


def colora(mappa):
    """Ogni pezzo del disegno fatto di tessere: grosse nella breccia, medie nel fondo bianco, piccole nelle figure."""
    rng = np.random.default_rng(1953)
    fuori = np.zeros(mappa.shape + (3,), np.float32)
    gruppi = ((.062, ("breccia", "fascia")), (.046, ("bianco",)), (.030, [n for n in NOMI if n not in ("breccia", "fascia", "bianco")]))
    for k, (passo, nomi) in enumerate(gruppi):
        chi, fuga, n = tessere(passo, 53 + k)
        tono, sorte = rng.normal(0, 1, n), rng.random(n)
        pesi = np.cumsum([p for _, p in SCAGLIE]) / sum(p for _, p in SCAGLIE)
        scaglia = np.array([c for c, _ in SCAGLIE], np.float32)[np.searchsorted(pesi, sorte)]
        for nome in nomi:
            m = mappa == NOMI.index(nome)
            base, varia = TINTE[nome]
            t = chi[m]
            if varia == 0:
                c = scaglia[t] * .72 + np.array(base, np.float32) * .28
                c = c * (1 + .05 * tono[t])[:, None]
                if nome == "fascia": c = c * .97 + np.array((7, 3, 2), np.float32)
            else:
                c = np.array(base, np.float32) * (1 + varia * np.clip(tono[t], -1.8, 1.8))[:, None]
            # la fuga: scura nel chiaro, chiara nella lupa
            f = np.clip(1 - fuga[m] / .13, 0, 1)[:, None]
            malta = np.array((96, 96, 104) if nome == "lupa" else (128, 118, 104), np.float32)
            fuori[m] = c * (1 - f * .55) + malta * f * .55
    return fuori


def basole():
    """Basole di pietra grigio scura in file sfalsate, larghe 32 cm e lunghe da 30 a 60: 512 pixel per 6,4 metri, si ripete."""
    rng = np.random.default_rng(1953)
    file_, k = 20, 2
    n = LATO * k
    alta = n / file_
    im = np.zeros((n, n, 3), np.float32)
    grana = lambda lato: np.asarray(Image.fromarray((np.pad(rng.random((lato, lato)), 2, mode="wrap") * 255).astype(np.uint8)).resize((n // lato * (lato + 4),) * 2, Image.BICUBIC),
                                    np.float32)[2 * n // lato:2 * n // lato + n, 2 * n // lato:2 * n // lato + n] / 255 - .5
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    storto = grana(16) * 3 * k
    for f in range(file_):
        lunghe = rng.uniform(.30, .60, 15)
        lunghe = np.cumsum(lunghe / lunghe.sum())
        inizio = rng.random()
        sta = (y >= round(f * alta)) & (y < round((f + 1) * alta))
        u = ((x[sta] + storto[sta]) / n + inizio) % 1
        q = np.minimum(np.searchsorted(lunghe, u), 14)
        orlo = np.minimum(u - np.r_[0, lunghe][q], lunghe[q] - u) * n
        v = y[sta] - f * alta
        orlo = np.minimum(orlo, np.minimum(v, alta - 1 - v) + storto[sta] * .25)
        tono = rng.normal(1, .075, 15)[q]
        tinta = np.array((114, 112, 107), np.float32) + rng.normal(0, 1.5, (15, 1))[q] * np.array((1, 0, -1), np.float32)
        fuga = np.clip(1 - orlo / (1.7 * k), 0, 1)[:, None]
        im[sta] = tinta * tono[:, None] * (1 - fuga * .55)
    im *= (1 + .06 * grana(8) + .10 * grana(64) + .10 * grana(256))[..., None]
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((LATO, LATO), Image.LANCZOS)


def ovale(m):
    """Il piano di basole scure: x e z come il mosaico, le file di traverso a chi guarda la corona."""
    p = np.array(OVALE, float)
    giro = []
    for i in range(len(p)):                    # un punto in mezzo a ogni lato, in curva
        a, b, c, d = (p[(i + j) % len(p)] for j in (-1, 0, 1, 2))
        giro += [b, (9 * (b + c) - a - d) / 16]
    g = math.radians(GIRO)
    giro = [(e * math.cos(g) - n * math.sin(g), e * math.sin(g) + n * math.cos(g)) for e, n in giro]
    m.materiale("lecce_mosaico_basole", tex="props/lecce_mosaico_basole")
    su = V(0, 1, 0)
    uv = lambda x, z: (x / BASOLE, z / BASOLE)
    for (ax, az), (bx, bz) in zip(giro, giro[1:] + giro[:1]):
        A, B = V(ax, QUOTA_OVALE, az), V(bx, QUOTA_OVALE, bz)
        m.tri("lecce_mosaico_basole", [V(0, QUOTA_OVALE, 0), A, B], [su] * 3, [uv(0, 0), uv(ax, az), uv(bx, bz)])
        m.quad("lecce_mosaico_basole", V(ax, 0, az), A, B, V(bx, 0, bz), fuori=V(ax + bx, 0, az + bz), uv=[uv(ax, az), uv(ax, az), uv(bx, bz), uv(bx, bz)])


def salva_texture(img, nome, ripete=False):
    img.save(os.path.join(TEX, nome + ".png"), optimize=True)
    dst = os.path.join(TEX, nome + ".png.meta")
    if os.path.exists(dst): return
    s = open(os.path.join(TEX, "stazione_intonaco.png.meta"), encoding="utf-8").read()
    guid = "%032x" % random.Random("mosaico " + nome).getrandbits(128)
    s = re.sub(r"guid: [0-9a-f]+", "guid: " + guid, s, count=1)
    if not ripete: s = re.sub(r"wrap([UVW]): 0", r"wrap\1: 1", s)
    s = s.replace("aniso: 1", "aniso: 8", 1)      # si guarda di sbieco: senza aniso si impasta
    open(dst, "w", encoding="utf-8", newline="\n").write(s)


def main():
    fine = colora(disegno())
    grande = Image.fromarray(np.clip(fine, 0, 255).astype(np.uint8))
    if len(sys.argv) > 1: grande.save(sys.argv[1])
    # righe della texture intera: le due metà ne hanno BORDO in comune per parte
    righe = 2 * (LATO - BORDO)
    im = grande.resize((LATO, righe), Image.LANCZOS)
    salva_texture(im.crop((0, 0, LATO, LATO)), "lecce_mosaico_alto")
    salva_texture(im.crop((0, righe - LATO, LATO, righe)), "lecce_mosaico_basso")

    # x = destra di chi guarda la corona, z = verso la corona, origine al centro
    m = Modello("lecce_mosaico")
    w, h = LARGO / 2, ALTO / 2
    k = BORDO / LATO
    for nome, z0, z1, v0, v1 in (("lecce_mosaico_alto", 0, h, k, 1), ("lecce_mosaico_basso", -h, 0, 0, 1 - k)):
        m.materiale(nome, tex="props/" + nome)
        m.quad(nome, V(-w, SPESSORE, z0), V(-w, SPESSORE, z1), V(w, SPESSORE, z1), V(w, SPESSORE, z0), fuori=V(0, 1, 0), uv=[(0, v0), (0, v1), (1, v1), (1, v0)])
        # il bordo che scende nel basolato, per non vedere sotto
        for x in (-w, w):
            u = .004 if x < 0 else .996
            m.quad(nome, V(x, 0, z0), V(x, SPESSORE, z0), V(x, SPESSORE, z1), V(x, 0, z1), fuori=V(x, 0, 0), uv=[(u, v0), (u, v0), (u, v1), (u, v1)])
        z, v = (z1, .996) if z0 == 0 else (z0, .004)
        m.quad(nome, V(-w, 0, z), V(-w, SPESSORE, z), V(w, SPESSORE, z), V(w, 0, z), fuori=V(0, 0, z), uv=[(0, v), (0, v), (1, v), (1, v)])
    salva_texture(basole(), "lecce_mosaico_basole", ripete=True)
    ovale(m)
    m.salva()


if __name__ == "__main__":
    main()
