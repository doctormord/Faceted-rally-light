"""Wortlaut aller Ansagen. alle() liefert Zeilen (Schlüssel, Lage, deutsch, englisch), jede eine Aufnahme; None: in dieser Sprache nicht vorhanden.
Schlüssel: „> “ schließt direkt an (in, into), „~ “ folgt mit etwas Abstand (nur deutsch), „! “ Zuruf.
Lage: 0 ruhig (Punkt), 1 angespannt (ein Ausrufezeichen, schneller), 2 dringend (zwei, noch schneller). Trocken und knapp wie im echten Rallyeauto"""
ENDE, TEMPO = ('.', '!', '!!'), (1.0, 1.12, 1.22)
def alle():
    L=[];Z=dict(zip('123456',(('eins','one'),('zwei','two'),('drei','three'),('vier','four'),('fünf','five'),('sechs','six'))));g=lambda s:s[0].upper()+s[1:] if s else s
    def dazu(k,d,e,n):
        for lage,m in enumerate(n):L.extend([(k,lage,g(d) if k[0] not in '>~' else d,g(e) if k[0] not in '>~' else e)]*m)
    def hinweis(k,d,e,n=(2,2,2),dd=None,ee=None,ff=None,m=(1,1,0)):
        dazu(k,d,e,n);dazu('> '+k,f'in {dd or d}',f'into {ee or e}',m);dazu('~ '+k,f'folgt {ff or dd or d}',None,m)
    for s,d,e in(('Links','links','left'),('Rechts','rechts','right')):
        for z,(zd,ze) in Z.items():
            hinweis(f'{s} {z}',f'{d} {zd}',f'{e} {ze}');hinweis(f'{z} {d}',f'{zd} {d}',f'{ze} {e}')
            if z in '1234':hinweis(f'{s} {z} lang',f'{d} {zd} lang',f'{e} {ze} long',(1,1,0),m=(1,0,0));hinweis(f'{z} {d} lang',f'{zd} {d} lang',f'{ze} {e} long',(1,1,0),m=(1,0,0))
        hinweis(f'{s} leicht',f'{d} leicht',f'{e} slight',(2,1,0));hinweis(f'Leicht {d}',f'leicht {d}',f'slight {e}',(2,1,0))
        hinweis(f'{s} Spitzkehre',f'{d} Spitzkehre',f'{e} hairpin');hinweis(f'Spitzkehre {d}',f'Spitzkehre {d}',f'hairpin {e}')
    hinweis('Kuppe','über Kuppe','over crest',(2,2,1),'Kuppe','crest');hinweis('Senke','Senke','dip',(2,2,1));hinweis('Sprung','Sprung','jump',(2,3,3),m=(1,2,0))
    for s,e in(('links','left'),('rechts','right')):
        for k,e2 in(('Baum','tree'),('Schneewehe','snowdrift'),('Steine','rocks')):hinweis(f'Achtung, {k} {s}',f'Achtung, {k} {s}',f'caution, {e2} {e}',(1,2,2),None,None,f'{k} {s}')
    for k,e in(('Insel','island'),('Mautstelle','toll booth'),('Wasser','water')):hinweis(f'Achtung, {k}',f'Achtung, {k}',f'caution, {e}',(1,2,2),None,None,k)
    for k,d,e,n in(('Los','Los','Go',(1,2,0)),('Ziel','Ziel','Finish',(2,0,0)),('Falsche Richtung','Falsche Richtung','Wrong way',(2,0,0)),('! wild','Achtung, Wild','Caution, deer',(0,3,3)),('! schnell','Langsam','Slow',(0,3,2)),('! schnell','Achtung, langsam','Caution, slow',(0,2,1)),('! schnell','Vorsicht','Careful',(0,2,1)),('! baum','Achtung, Baum','Caution, tree',(0,2,3))):dazu(k,d,e,n)
    return L
if __name__=='__main__':A=alle();print(len(A),sum(1 for a in A if a[3]))
