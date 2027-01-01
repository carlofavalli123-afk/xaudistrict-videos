# Motore 3D nero/oro (campione del 2027-01-01, in attesa di approvazione di Leo)
- `core.js`: materiali, testo 3D, luci, profondità di campo, motion blur, particelle, grana. Riutilizzabile.
- `lux.js`: le scene del campione "risk/reward". Per un nuovo argomento riscrivere le scene, non copiarle.
- `score.py`: musica e suoni sincronizzati ai tempi di quel video.
- Avvio: `npm i`, copiare Anton in `anton.ttf` e Inter SemiBold in `inter.otf`; `node go.js still 2.6 6.9` per i fotogrammi, `node go.js r 0 480 p1.mp4` per un tratto (fotogrammi a 30 fps). Circa 25 minuti per 32 s: avviare in background due tratti in parallelo.
