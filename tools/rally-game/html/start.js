// Nur in der ZIP-Fassung: Bei Doppelklick (file://) sperrt der Browser fetch auf Dateien daneben. Die Stimmen liegen deshalb als Skripte vor und werden hier nachgeladen. Die Musik findet das Spiel selbst (MUS.suche in index.html)
{ const D = window.NACHTRALLY_DATEI = {}, alt = window.fetch.bind(window);
  const hol = u => new Promise((ok, f) => { const e = document.createElement('script'); e.src = u + '.js'; e.onload = () => { const d = D[u]; delete D[u]; e.remove(); ok(d); }; e.onerror = () => { e.remove(); f(new Error(u + ' fehlt')); }; document.head.appendChild(e); });
  window.fetch = (u, o) => typeof u !== 'string' || !/^ansage\//.test(u) ? alt(u, o) : hol(u).then(d => ({ ok: true, status: 200, json: async () => d })); }
