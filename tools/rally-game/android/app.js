// Verbindung zwischen Spiel und App (nur in der APK). Wird vor dem Spiel geladen
{ const taste = code => dispatchEvent(new KeyboardEvent('keydown', { code, key: code, bubbles: true })), faehrt = () => ['run', 'count', 'test', 'fin', 'wdh'].includes(window.__game?.GS.mode);
  window.appZurueck = () => { const auf = id => { const e = document.getElementById(id); return e && !e.classList.contains('hidden'); }; if (auf('foto')) { document.getElementById('foto').classList.add('hidden'); return true; } if (auf('prot')) { document.getElementById('prot').classList.add('hidden'); return true; } for (const [p, k] of [['auto', 'autoZu'], ['autoErg', 'autoErgZu']]) if (auf(p)) { document.getElementById(k).click(); return true; } if (auf('snd') || faehrt()) { taste('Escape'); return true; } return false; };
  window.appPause = () => { if (['run', 'count'].includes(window.__game?.GS.mode)) taste('Escape'); window.__game?.AU?.ctx?.suspend?.(); };
  window.appWeiter = () => { window.__game?.AU?.ctx?.resume?.(); };
  const lies = b => new Promise((r, f) => { const l = new FileReader(); l.onload = () => r(l.result.split(',')[1]); l.onerror = f; l.readAsDataURL(b); });
  window.claude = { use: async n => n === 'downloads' ? { save: async ({ filename, data }) => { if (!window.NachtrallyApp?.foto(filename, await lies(data))) throw new Error('Galerie nicht erreichbar'); } } : null };
  document.head.appendChild(document.createElement('style')).textContent = '#prSend{display:none}'; }   // Die Ablage für Protokolle gibt es nur in der Webfassung, hier bleibt „Kopieren“
