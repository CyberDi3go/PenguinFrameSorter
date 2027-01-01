"""Penguin Frame Sorter · Trazados originales / Original icon paths · GPL-3.0-or-later.

ES · Coordenadas enteras en una cuadrícula de 128. No se lee un SVG en la
aplicación. El empaquetador exporta las mismas curvas al menú y a la guía.
EN · Integer coordinates on a 128-unit grid. The app never parses an SVG.
The packager exports these same curves to the desktop menu and guide.
"""

TRAZOS=(
    # Canto del cuadro / Tile edge
    ("#2F6FC0",(
        ("M",32,10),("L",96,10),("C",109,10,120,21,120,34),("L",120,98),
        ("C",120,111,109,122,96,122),("L",32,122),("C",19,122,8,111,8,98),("L",8,34),
        ("C",8,21,19,10,32,10))),
    # Cuadro / Tile
    ("#4A90E2",(
        ("M",32,8),("L",96,8),("C",109,8,120,19,120,32),("L",120,94),
        ("C",120,107,109,118,96,118),("L",32,118),("C",19,118,8,107,8,94),("L",8,32),
        ("C",8,19,19,8,32,8))),
    # Cuerpo / Body
    ("#2B2B33",(
        ("M",64,22),("C",94,22,106,44,106,68),("L",106,118),("L",22,118),("L",22,68),
        ("C",22,44,34,22,64,22))),
    # Cara / Face
    ("#FFFFFF",(
        ("M",64,48),("C",70,35,100,35,102,61),("C",103,84,86,100,64,100),
        ("C",42,100,25,84,26,61),("C",28,35,58,35,64,48))),
    # Ojo / Eye
    ("#2B2B33",(
        ("M",46,56),("C",50,56,52,59,52,62),("C",52,66,50,68,46,68),("C",43,68,41,66,41,62),
        ("C",41,59,43,56,46,56))),
    # Ojo / Eye
    ("#2B2B33",(
        ("M",82,56),("C",85,56,87,59,87,62),("C",87,66,85,68,82,68),("C",78,68,76,66,76,62),
        ("C",76,59,78,56,82,56))),
    # Pico / Beak
    ("#F57C00",(
        ("M",52,72),("C",56,65,72,65,76,72),("C",75,80,69,86,64,87),("C",59,86,53,80,52,72))),
    # Luz del pico / Beak light
    ("#FFA726",(
        ("M",52,72),("C",56,65,72,65,76,72),("C",72,76,56,76,52,72))),
    # Pecho / Chest
    ("#FFFFFF",(
        ("M",42,118),("C",42,106,52,102,64,102),("C",76,102,86,106,86,118))),
)
