"""Wortlaut aller Ansagen: Liste (Schlüssel, deutsch, englisch), jede Zeile eine Aufnahme. „> “: schließt direkt an (in, into), „~ “: folgt mit etwas Abstand (nur deutsch, englisch auch „> “), „! “: Zuruf; None: in dieser Sprache nicht vorhanden. Trocken und knapp wie im echten Rallyeauto"""
def alle():
    L=[];Z=dict(zip('123456',(('eins','one'),('zwei','two'),('drei','three'),('vier','four'),('fünf','five'),('sechs','six'))));g=lambda s:s[0].upper()+s[1:]
    def dazu(k,d,e,a=4,b=2,dd=None,ee=None,ff=None):
        L.extend([(k,g(d)+'.',g(e)+'.')]*a);L.extend([('> '+k,f'in {dd or d}.',f'into {ee or e}.')]*b);L.extend([('~ '+k,f'folgt {ff or dd or d}.',None)]*b)
    for s,d,e in(('Links','links','left'),('Rechts','rechts','right')):
        for z,(zd,ze) in Z.items():
            dazu(f'{s} {z}',f'{d} {zd}',f'{e} {ze}');dazu(f'{z} {d}',f'{zd} {d}',f'{ze} {e}')
            if z in '1234':dazu(f'{s} {z} lang',f'{d} {zd} lang',f'{e} {ze} long',1,1);dazu(f'{z} {d} lang',f'{zd} {d} lang',f'{ze} {e} long',1,1)
        dazu(f'{s} leicht',f'{d} leicht',f'{e} slight');dazu(f'Leicht {d}',f'leicht {d}',f'slight {e}')
        dazu(f'{s} Spitzkehre',f'{d} Spitzkehre',f'{e} hairpin');dazu(f'Spitzkehre {d}',f'Spitzkehre {d}',f'hairpin {e}')
    dazu('Kuppe','über Kuppe','over crest',4,2,'Kuppe','crest');dazu('Senke','Senke','dip',5,2);dazu('Sprung!','Sprung','jump',5,2)
    for s,e in(('links','left'),('rechts','right')):
        for k,d2,e2 in(('Baum','Baum','tree'),('Schneewehe','Schneewehe','snowdrift'),('Steine','Steine','rocks')):dazu(f'Achtung, {k} {s}',f'Achtung, {d2} {s}',f'caution, {e2} {e}',3,2,None,None,f'{d2} {s}')
    for k,e in(('Insel','island'),('Mautstelle','toll booth'),('Wasser','water')):dazu(f'Achtung, {k}',f'Achtung, {k}',f'caution, {e}',3,2,None,None,k)
    for k,d,e,n in(('Los!','Los.','Go.',3),('Ziel!','Ziel.','Finish.',3),('Falsche Richtung','Falsche Richtung.','Wrong way.',3),('! wild','Achtung, Wild.','Caution, deer.',3),('! schnell','Langsam.','Slow.',3),('! schnell','Achtung, langsam.','Caution, slow.',2),('! schnell','Vorsicht.','Careful.',2),('! baum','Achtung, Baum.','Caution, tree.',3)):L.extend([(k,d,e)]*n)
    return L
if __name__=='__main__':print(len(alle()))
