# XauDistrict – daily TikTok Reel

Ogni giorno alle 15:00 (Europe/Rome) un'attività programmata pubblica UN video sul TikTok **Xaudistrict** tramite Windsor.ai (connector `tiktok_organic`, azione `create_video_post`).

## Procedura giornaliera
1. Se in `queue/` c'è un .mp4, pubblica quello (il più vecchio) e saltalo al punto 4.
2. Altrimenti crea un video NUOVO con `engine/render.py` + `engine/music.py` come base:
   - Stile: sfondo nero, omino stilizzato luminoso, testo cinetico grosso (Montserrat 900), parole chiave in rosso (#FF2040) e oro (#FFC828) con glow e cerchi disegnati a mano, grafici/numeri animati.
   - Watermark "XAU / DISTRICT" grande e semitrasparente dietro per tutto il video.
   - Finale: tutto sfuma al nero, logo XAUDISTRICT, testo "DM me if you're interested" per almeno 3 s, disclaimer "Trading involves risk. Not financial advice." + "Independent partner - I may earn commission.", poi dissolvenza al nero.
   - 1080x1920, 30 fps, 25-40 s, testi in INGLESE, qualche parolaccia con asterisco (f*ck, sh*t, damn), tono diretto e accattivante.
   - Musica: beat trap/dark (808, clap, hi-hat), MAI musichetta allegra tipo "canzoncina". Rigenerala con music.py variando BPM/accordi.
   - Contenuto: educazione su XAUUSD / gestione del rischio / psicologia / errori comuni. Numeri solo se matematicamente veri. NIENTE promesse di guadagno, niente risultati inventati, niente "get rich". L'indicatore è sempre "coming soon".
   - Argomento diverso da tutti quelli in `log.md`.
   - Controlla 4-6 frame prima del render finale (testo dentro x 90-990, niente sovrapposizioni).
3. Salva il video in `posted/AAAA-MM-GG_slug.mp4`.
4. Sposta/copia il file pubblicato in `posted/`, fai commit e push su `main`, poi pubblica con video_url =
   `https://raw.githubusercontent.com/carlofavalli123-afk/xaudistrict-videos/main/posted/<file>.mp4`
   (verifica prima che l'URL risponda 200).
5. Caption: hook breve in inglese + 1 riga CTA "DM me if you're interested" + 4-6 hashtag (#xauusd #goldtrading #forex #tradingtips #riskmanagement ...). is_ai_generated: true (video e musica sono generati da AI, lo chiede Windsor/TikTok). is_brand_organic: true.
6. Aggiungi una riga a `log.md`: data | file | argomento | esito (id post o errore). Commit + push.

Se Windsor dà errore di login TikTok, non riprovare in loop: annota l'errore in log.md e riportalo.
