"""Packt ein GLB in models/cars_bundle.js. Aufruf: python3 buendel.py rally ../subaru_fein/scene.glb"""
import base64, os, re, sys
name, glb = sys.argv[1:3]; p = os.path.dirname(os.path.abspath(__file__)) + '/../cars_bundle.js'; t = open(p).read()
neu, n = re.subn(r'(["\']?%s["\']?\s*:\s*["\'])[A-Za-z0-9+/=]+' % name, lambda m: m[1] + base64.b64encode(open(glb, 'rb').read()).decode(), t, count=1)
assert n == 1, 'Eintrag nicht gefunden'; open(p, 'w').write(neu); print(len(t)//1024, '->', len(neu)//1024, 'KB')
