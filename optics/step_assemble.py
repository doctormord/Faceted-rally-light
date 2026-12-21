"""Baugruppen als STEP (mit Namen und Farben) + Netze für die Reflektor-Simulation."""
import os as _o, sys as _s
HERE = _o.path.dirname(_o.path.abspath(__file__)); ROOT = _o.path.dirname(HERE)
_s.path.insert(0, HERE)

import os, json, cadquery as cq
OUT = _o.path.join(ROOT, 'cad/v15b/step'); M = json.load(open(f'{OUT}/meta.json'))
L = lambda n: cq.importers.importStep(f'{OUT}/{n}.step').val()
col = dict(asa=cq.Color(0.12, 0.12, 0.13), chrom=cq.Color(0.85, 0.86, 0.88), alu=cq.Color(0.72, 0.74, 0.77), pc=cq.Color(0.8, 0.9, 1.0, 0.35), stahl=cq.Color(0.6, 0.6, 0.62), led=cq.Color(0.95, 0.85, 0.3), mag=cq.Color(0.3, 0.3, 0.32))
def asm(H, magnet):
    a = cq.Assembly(name=f'v15b_H{H}_' + ('hubmagnet' if magnet else 'schubstange'))
    a.add(L('reflektor_koerper'), name='reflektor_koerper', color=col['asa'])
    a.add(L('facettenblock'), name='facettenblock', color=col['chrom'])
    a.add(L('kuehlkoerper_alu'), name='kuehlkoerper_alu', color=col['alu'])
    a.add(L('led_2833_200W'), name='led_2833_200W', color=col['led'])
    a.add(L('frontscheibe_pc'), name='frontscheibe_pc', color=col['pc'])
    a.add(L('klemmrahmen_alu'), name='klemmrahmen_alu', color=col['alu'])
    a.add(L(f'deckel_H{H}'), name='deckel', color=col['asa'])
    if H: a.add(L(f'spacer_{H}mm'), name=f'spacer_{H}mm', color=col['asa'])
    a.add(L(f'fuehrungsstaebe_H{H}'), name='fuehrungsstaebe', color=col['stahl'])
    a.add(L('gleitlager'), name='gleitlager', color=col['stahl'])
    if magnet:
        a.add(L('stellringe'), name='stellringe', color=col['stahl'])
        a.add(L('hubmagnet_huelle_H35'), name='hubmagnet_huelle', color=col['mag'])
    else:
        a.add(L('schubstange_M4'), name='schubstange_M4', color=col['stahl'])
    return a
os.makedirs(f'{OUT}/baugruppen', exist_ok=True)
for H, mg in ((0, False), (10, False), (20, False), (35, True)):
    a = asm(H, mg); a.save(f"{OUT}/baugruppen/{a.name}.step"); print('gespeichert', a.name)
# Netze für die Reflektor-Simulation (Magnet-Variante H35)
os.makedirs(_o.path.join(ROOT, 'cad/v15b/sim_stl')+'', exist_ok=True)
for src, dst in (('reflektor_koerper', 'reflektor_koerper'), ('facettenblock', 'facettenblock'), ('kuehlkoerper_alu', 'kuehlkoerper_alu'), ('led_2833_200W', 'led_2833_200W'),
                 ('frontscheibe_pc', 'frontscheibe_pc'), ('klemmrahmen_alu', 'klemmrahmen_alu'), ('fuehrungsstaebe_H35', 'fuehrungsstaebe'), ('hubmagnet_huelle_H35', 'hubmagnet_huelle'),
                 ('deckel_H35', 'taschendeckel'), ('spacer_35mm', 'spacer')):
    cq.exporters.export(L(src), f_o.path.join(ROOT, 'cad/v15b/sim_stl')+'/{dst}_design.stl', tolerance=0.03, angularTolerance=0.12)
print('Netze fertig')
