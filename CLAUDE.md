# XauDistrict – daily TikTok Reel

Ogni giorno alle 15:00 (Europe/Rome) un'attività programmata pubblica UN video sul TikTok **Xaudistrict** tramite Windsor.ai (connector `tiktok_organic`, azione `create_video_post`).

## Procedura giornaliera
1. Se in `queue/` c'è un .mp4, pubblica quello (il più vecchio) e saltalo al punto 4.
2. Altrimenti crea un video NUOVO partendo da `engine/chart_style.py` (stile approvato da Leo il 2027-01-01, esempio: `posted/2027-01-01_risk-reward-v3.mp4`) e `engine/music_chart.py`. Copiali in una cartella di lavoro fuori dal repo insieme a `engine/render.py` (contiene le funzioni di base) e riscrivi scene, percorsi di prezzo, tempi e sottotitoli per l'argomento del giorno:
   - Stile: sfondo blu notte con griglia, grafico a candele che si muove (verde/rosso), zone entrata/stop/target, card e contatori animati. NIENTE omino stilizzato e niente vecchio stile "testo neon su nero".
   - Sottotitoli grandi parola per parola, sincronizzati con la voce (parola attiva in oro, rosso per le perdite, verde per i guadagni), centrati intorno a y 1440.
   - OGNI GIORNO DEVE SEMBRARE DIVERSO: cambia tipo di scene (grafico, card dei trade, orologio delle sessioni, calendario notizie, calcolatore, confronto a due colonne...), apertura, andamento del prezzo, colore di accento e beat. Leo ha bocciato video che si somigliano: confronta i fotogrammi con gli ultimi due in `posted/`.
   - Prezzi e trade sono inventati: scrivi sempre "EXAMPLE" sul grafico.
   - Watermark "XAUDISTRICT" leggero dietro.
   - Finale (circa 3 s): nero, logo XAUDISTRICT, "FOLLOW FOR MORE GOLD LESSONS", "Trading involves risk. Not financial advice.", dissolvenza. NIENTE invito in DM e niente riga sulla commissione: i video sono solo educativi e non promuovono servizi, broker o affiliazioni (per questo l'etichetta promozionale resta spenta).
   - 1080x1920, 30 fps, 25-40 s, testi in INGLESE, qualche parolaccia con asterisco (f*ck, sh*t, damn), tono diretto e accattivante.
   - VOCE OBBLIGATORIA in ogni video: voice-over inglese con ElevenLabs (creative_generate_speech, model eleven_v4, voice_id F3hPNAbHQ6mTZdjfgZdb "Marcus", generations_count 1, UNA sola chiamata: ogni chiamata costa crediti). Scrivi prima lo script parlato (25-35 s), genera l'audio, leggi download_url / fallback_download_url e i tempi delle parole con UNA chiamata a creative_get_flow_run_status dopo ~10 s, scarica l'mp3 con curl e sincronizza le scritte sui tempi delle parole. Voce in primo piano, beat sotto più basso (circa -12 dB rispetto alla voce). Se l'mp3 non si può scaricare, NON pubblicare: annota l'errore in log.md e avvisa Leo.
   - Musica: beat trap/dark (808, clap, hi-hat), MAI musichetta allegra tipo "canzoncina". Se in `audio/` ci sono tracce mandate da Leo, usa quelle a rotazione; altrimenti rigenera il beat con music_chart.py variando BPM, accordi e melodia.
   - Contenuto: educazione su XAUUSD / gestione del rischio / psicologia / errori comuni. Numeri solo se matematicamente veri. NIENTE promesse di guadagno, niente risultati inventati, niente "get rich". L'indicatore è sempre "coming soon".
   - Argomento diverso da tutti quelli in `log.md`.
   - Controlla 4-6 frame prima del render finale (testo dentro x 90-990, niente sovrapposizioni).
3. Salva il video in `posted/AAAA-MM-GG_slug.mp4`.
4. Sposta/copia il file pubblicato in `posted/`, fai commit e push su `main`, poi pubblica con video_url =
   `https://raw.githubusercontent.com/carlofavalli123-afk/xaudistrict-videos/main/posted/<file>.mp4`
   (verifica prima che l'URL risponda 200).
5. Caption: hook breve in inglese + 1-2 righe di valore + "Follow for more gold lessons." + "Trading involves risk. Not financial advice." + 4-6 hashtag (#xauusd #goldtrading #forex #tradingtips #riskmanagement ...). is_ai_generated: true (voce realistica ElevenLabs + video AI: TikTok richiede l'etichetta per audio AI realistico). is_brand_organic: false, is_branded_content: false (valido solo perché il contenuto è educativo e non promuove nulla).
6. Aggiungi una riga a `log.md`: data | file | argomento | esito (id post o errore). Commit + push.

Suoni virali/trend TikTok: non si possono aggiungere via API, quindi niente.

Se Windsor dà errore di login TikTok, non riprovare in loop: annota l'errore in log.md e riportalo.

Se Windsor risponde "TikTok did not finish publishing within 150 seconds", NON ripubblicare: il post può essere uscito lo stesso. Aspetta 5-10 minuti e cerca il video con get_data (tiktok_organic: video_create_datetime, video_caption, video_share_url, date_from/date_to di oggi). Se non c'è, scrivi INCERTO in log.md e chiedi a Leo di controllare nell'app. Un solo invio al giorno.
