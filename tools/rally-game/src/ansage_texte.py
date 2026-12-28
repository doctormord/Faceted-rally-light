"""Wortlaut aller Ansagen. alle() liefert Zeilen (Schlüssel, Lage, deutsch, englisch, Nummer), jede eine Aufnahme; None: in dieser Sprache nicht vorhanden.
Schlüssel: „> “ schließt direkt an (in, into), „~ “ folgt mit etwas Abstand (nur deutsch), „! “ Zuruf.
Lage: 0 ruhig, 1 angespannt, 2 dringend. Die Nummer zählt die Aufnahmen je Schlüssel und Lage durch, sie bestimmt die Sprechweise (WEISE). Trocken und knapp wie im echten Rallyeauto, in knappen Lagen mit Adrenalin"""
# Satzzeichen und Tempo ändern bei der Sprachausgabe die Melodie: fallend, schwebend, steigend, gestoßen
WEISE = ((('{}.', 1.0), ('{}!', .96), ('{}...', .98), ('{}', 1.12), ('{},', 1.08)),
         (('{}!', 1.12), ('{}!!', 1.25), ('{}', 1.2), ('{},', 1.2), ('{}!', 1.3)),
         (('{}!!', 1.12), ('{}!', 1.06), ('{}!!', 1.25)))
RUFE = (('! wild', ((), (('Achtung, Wild', 'Caution, deer', 3), ('Wild voraus', 'Deer ahead', 2), ('Vorsicht, Reh', 'Careful, deer', 2), ('Wild', 'Deer', 2), ('Achtung, Reh', 'Watch out, deer', 2)),
                    (('Wild', 'Deer', 2), ('Achtung, Achtung, Wild', 'Deer, deer', 2), ('Bremsen, Wild', 'Brake, deer', 2), ('Achtung, Reh', 'Watch out, deer', 2)))),
        ('! schnell', ((), (('Langsam', 'Slow', 3), ('Achtung, langsam', 'Caution, slow', 2), ('Vorsicht', 'Careful', 2), ('Runter vom Gas', 'Ease off', 2), ('Zu schnell', 'Too fast', 2)),
                       (('Bremsen', 'Brake', 2), ('Langsam, langsam', 'Slow, slow', 2), ('Achtung, Achtung', 'Caution, caution', 2), ('Zu schnell', 'Too fast', 2)))),
        ('! baum', ((), (('Achtung, Baum', 'Caution, tree', 3), ('Vorsicht, Baum', 'Careful, tree', 2)),
                    (('Baum', 'Tree', 2), ('Achtung, Baum', 'Watch out, tree', 2), ('Achtung, Achtung', 'Watch out', 2), ('Pass auf, Baum', 'Mind the tree', 2)))),
        ('! wdh', ((), (('Ich wiederhole', 'I repeat', 4), ('Noch mal', 'Again', 2)), (('Ich wiederhole', 'I repeat', 3),))),
        ('! knapp', ((), (('Das war knapp', 'That was close', 4), ('Knapp', 'Close', 2), ('Puh, das war knapp', 'Phew, that was close', 3), ('Das war eng', 'That was tight', 2)),
                     (('Das war knapp', 'That was close', 2), ('Oh Mann, das war knapp', 'Oh man, that was close', 2)))))
def alle():
    L=[];Z=dict(zip('123456',(('eins','one'),('zwei','two'),('drei','three'),('vier','four'),('fünf','five'),('sechs','six'))));g=lambda s:s[0].upper()+s[1:] if s else s
    def dazu(k,d,e,n):
        for lage,m in enumerate(n):L.extend((k,lage,g(d) if k[0] not in '>~' else d,g(e) if k[0] not in '>~' else e,i) for i in range(m))
    def hinweis(k,d,e,n=(4,4,3),dd=None,ee=None,ff=None,m=(3,2,2)):
        dazu(k,d,e,n);dazu('> '+k,f'in {dd or d}',f'into {ee or e}',m);dazu('~ '+k,f'folgt {ff or dd or d}',None,m)
    for s,d,e in(('Links','links','left'),('Rechts','rechts','right')):
        for z,(zd,ze) in Z.items():
            hinweis(f'{s} {z}',f'{d} {zd}',f'{e} {ze}');hinweis(f'{z} {d}',f'{zd} {d}',f'{ze} {e}')
            if z in '1234':hinweis(f'{s} {z} lang',f'{d} {zd} lang',f'{e} {ze} long',(3,2,1),m=(2,1,0));hinweis(f'{z} {d} lang',f'{zd} {d} lang',f'{ze} {e} long',(3,2,1),m=(2,1,0))
        hinweis(f'{s} leicht',f'{d} leicht',f'{e} slight',(4,3,0),m=(3,2,0));hinweis(f'Leicht {d}',f'leicht {d}',f'slight {e}',(4,3,0),m=(3,2,0))
        hinweis(f'{s} Spitzkehre',f'{d} Spitzkehre',f'{e} hairpin');hinweis(f'Spitzkehre {d}',f'Spitzkehre {d}',f'hairpin {e}')
    hinweis('Kuppe','über Kuppe','over crest',(4,3,0),'Kuppe','crest',m=(3,2,0));hinweis('Senke','Senke','dip',(4,3,0),m=(3,2,0));hinweis('Sprung','Sprung','jump',(3,5,3),m=(2,3,0))
    for s,e in(('links','left'),('rechts','right')):
        for k,e2 in(('Baum','tree'),('Schneewehe','snowdrift'),('Steine','rocks')):hinweis(f'Achtung, {k} {s}',f'Achtung, {k} {s}',f'caution, {e2} {e}',(1,4,3),None,None,f'{k} {s}',(1,2,0))
    for k,e in(('Insel','island'),('Mautstelle','toll booth'),('Wasser','water')):hinweis(f'Achtung, {k}',f'Achtung, {k}',f'caution, {e}',(1,4,3),None,None,k,(1,2,0))
    for k,d,e,n in(('Los','Los','Go',(1,4,0)),('Ziel','Ziel','Finish',(3,0,0)),('Falsche Richtung','Falsche Richtung','Wrong way',(3,2,0))):dazu(k,d,e,n)
    for k,W in RUFE:
        for lage,R in enumerate(W):
            for d,e,m in R:dazu(k,d,e,[m if i==lage else 0 for i in range(3)])
    return L
if __name__=='__main__':A=alle();print(len(A),sum(1 for a in A if a[3]))
