# XauDistrict – daily TikTok Reel

Ogni giorno alle 15:00 (Europe/Rome) un'attività programmata pubblica UN video sul TikTok **Xaudistrict** tramite Windsor.ai (connector `tiktok_organic`, azione `create_video_post`).

## Procedura giornaliera
0. Leggi anche `MARKETING_BRIEF.md` (strategia commerciale PERMANENTE di Leo): struttura, CTA e disclosure valgono per ogni video. Prepara DUE versioni: quella Instagram (spot completo con CTA "DM ME START"), da salvare in `instagram/` e mandare a Leo con SendUserFile insieme alla caption, e quella TikTok (senza blocco promozionale), l'unica che va pubblicata con Windsor.
1. Se in `queue/` c'è un .mp4, pubblica quello (il più vecchio) e saltalo al punto 4.
2. Altrimenti crea un video NUOVO seguendo `CREATIVE_BRIEF.md` (direzione creativa PERMANENTE data da Leo il 2027-01-01: leggilo tutto prima di iniziare; su stile, movimento, suono e controllo qualità prevale su ogni altra indicazione qui sotto):
   - GRAFICA UFFICIALE approvata da Leo: motore 3D in `engine/lux/` (leggi il suo README.md). Usa sempre quella, con scene nuove ogni giorno.
   - Look: nero cinematografico, oro metallico realistico, avorio caldo, particelle, profondità di campo, grana; font condensati maiuscoli tipo Anton. NON usare gli stili precedenti (omino neon, sfondo blu notte con verde/rosso accesi): `engine/*.py` serve solo come riferimento tecnico per pipeline, audio e sincronizzazione.
   - Video di riferimento: `reference/` (se c'è, analizzalo fotogramma per fotogramma e confronta il risultato). Logo originale: `brand/` (se manca, usa il testo XAUDISTRICT in oro e NON inventare un logo).
   - Storyboard prima, scene disegnate su misura per l'argomento, concept diverso da quelli degli ultimi video. Guarda i fotogrammi del render in più punti e rifai le scene che sembrano da template: non consegnare la prima bozza.
   - Prezzi e trade illustrativi: scrivi sempre "EXAMPLE". Dati di mercato reali solo se verificati. Le chat animate sono scenette: nomi inventati, mai presentate come testimonianze o clienti veri, mai screenshot di profitti.
   - Finale: INSTAGRAM = blocco brand + CTA "DM ME START" a voce e a schermo, con disclosure del broker e avviso di rischio. TIKTOK = logo, "FOLLOW FOR MORE GOLD LESSONS", avviso di rischio; nessun riferimento a broker, segnali o copy trading.
   - 1080x1920, 30 fps, 35-45 s (Instagram) e 28-35 s (TikTok), testi in INGLESE, qualche parolaccia con asterisco (f*ck, sh*t, damn), tono diretto e accattivante.
   - VOCE OBBLIGATORIA in ogni video: voice-over inglese con ElevenLabs (creative_generate_speech, model eleven_v4, voice_id F3hPNAbHQ6mTZdjfgZdb "Marcus", generations_count 1, UNA sola chiamata: ogni chiamata costa crediti). Scrivi prima lo script parlato completo (circa 40 s, massimo 110 parole: circa 650 crediti), con brand e CTA in fondo così la versione TikTok si ottiene tagliando, genera l'audio, leggi download_url / fallback_download_url e i tempi delle parole con UNA chiamata a creative_get_flow_run_status dopo ~10 s, scarica l'mp3 con curl e sincronizza le scritte sui tempi delle parole. Voce in primo piano, beat sotto più basso (circa -12 dB rispetto alla voce). Se l'mp3 non si può scaricare, NON pubblicare: annota l'errore in log.md e avvisa Leo.
   - Suono: vedi brief, sezione 6 (musica cinematografica scura che cresce, impatti bassi, whoosh, suoni metallici e di notifica sincronizzati). MAI musichetta allegra tipo "canzoncina". Se in `audio/` ci sono tracce mandate da Leo, usa quelle a rotazione.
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
