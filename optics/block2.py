exec(open("block.py").read().split('print("Abblendlicht"')[0])
blocks = {"4x4 iz3-6 ix4-7": [(iz, ix) for iz in (3, 4, 5, 6) for ix in (4, 5, 6, 7)],
          "6x4 iz3-6 ix3-8": [(iz, ix) for iz in (3, 4, 5, 6) for ix in range(3, 9)],
          "8x5 iz2-6 ix2-9": [(iz, ix) for iz in (2, 3, 4, 5, 6) for ix in range(2, 10)]}
for name, cells in blocks.items():
    for dyv in (-9.0, -12.0):
        print(f"{name}  zurück {abs(dyv):.0f} mm", ev(dyv, cells), flush=True)
