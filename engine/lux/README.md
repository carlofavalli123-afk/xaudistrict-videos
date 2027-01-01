# Motore 3D nero/oro: GRAFICA UFFICIALE (approvata da Leo il 2027-01-01)
Esempi: `instagram/2027-01-01_liquidity-sweep.mp4`, `posted/2027-01-01_liquidity-sweep.mp4`.

- `core.js`: materiali, testo 3D (`word`), etichette, luci, profondità di campo, motion blur, particelle. Non serve toccarlo.
- `lux.js`: kit in cima (path, chart, zone, tag, mk, look) + scene dello spot completo. Per ogni video RISCRIVI le scene `mk(inizio, fine, ...)` sui tempi delle parole: idee, composizioni e metafore nuove, non copiare la sequenza.
- `lux_tiktok.js`: stesso video con il finale "FOLLOW FOR MORE GOLD LESSONS" al posto di brand + CTA.
- `score.py`: musica e suoni; aggiorna accordi, colpi, whoosh ai nuovi tempi e cambia tonalità/BPM.

## Uso
1. Copia la cartella fuori dal repo. `npm i`; `pip install --break-system-packages scipy`. Copia `/usr/share/fonts/truetype/google-fonts/ofl/anton/*.ttf` in `anton.ttf` e `/usr/share/fonts/opentype/inter/Inter-SemiBold.otf` in `inter.otf`.
2. `node go.js still 1.6 4.9 ...` poi `python3 sheet.py` -> `sheet.jpg`. Guarda ALMENO 2 fotogrammi per scena. Errori tipici: testo oltre i bordi (a z=0 e camera a 19 la larghezza utile è circa 5), etichette sopra le candele, testo sopra il grafico, sfondo troppo chiaro dietro le scritte.
3. Render a 30 fps (Leo ha approvato il campione a 30): due metà in parallelo in background, `node go.js r 0 640 p1.mp4` e `node go.js r 640 1335 p2.mp4`. Circa 30 minuti per 44 s. I limiti sono numeri di fotogramma.
4. Audio: voce a -15 LUFS, musica a -22, sidechain della voce sulla musica (vedi CLAUDE.md), poi encode H.264 a 8 Mbit/s: il file deve stare sotto 50 MB.
5. TikTok: riusa i fotogrammi fino alla fine della parte VALUE, renderizza solo il finale con `lux_tiktok.js`, e silenzia la voce da lì in poi. Una sola generazione vocale per entrambe le versioni.
Comando mix: `ffmpeg -i v.wav -i sc.wav -filter_complex "[0]asplit[a][k];[1][k]sidechaincompress=threshold=0.04:ratio=3.5:attack=12:release=260[m];[a][m]amix=2:duration=longest:normalize=0,alimiter=limit=0.89:level=0[o]" -map "[o]" mix.wav`
