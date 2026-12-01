# Strategia di Ricerca e Matching Audio per TikTok e Instagram (Mute-First + Multi-Window)

Quando si replica un Reel/TikTok con un avatar AI o si crea un trend a tempo di musica, l'audio nativo applicato in-app è il **primo fattore di distribuzione algoritmica** (e l'unico modo per evitare Content ID muting o shadowban su tracce commerciali/mashup).

---

## Regola d'Oro Obbligatoria: **Mute-First Delivery (`*-TIKTOK-MUTO.mp4`)**

- **MAI consegnare file `*-CON-AUDIO.mp4` di default per TikTok** quando il video usa musica commerciale o mashup virali: caricare un MP4 con traccia protetta già muxata scatena il muto automatico / soppressione Content ID ed esclude il video dalle pagine del suono di tendenza.
- Il pipeline (`scripts/reel_cloner.py swap-hook`) genera **di default SOLO `*-MUTO.mp4` (`-an`)**, montato al millisecondo sul beat drop originale. Il muxaggio di riferimento (`*-CON-AUDIO.mp4`) va attivato **solo** su richiesta esplicita (`--with-audio`).
- **Workflow di caricamento nell'app TikTok:**
  1. Carica il file **`*-TIKTOK-MUTO.mp4`**.
  2. Tocca **Aggiungi suono** -> scheda **Suoni** (o salva prima il suono nei Preferiti).
  3. Seleziona il suono esatto usando la guida qui sotto, tocca l'icona **Forbici ✂️** se serve allineare lo start, e verifica nella schermata Volume: **Suono originale `0%`** · **Suono aggiunto `100%`**.

> ⚠️ **Account Personale/Creator vs Account Aziendale (CML):** I mashup commerciali virali (Black Eyed Peas, Calvin Harris, Cynthia Erivo, Kanye West) richiedono un account TikTok **Personale / Creator**. Gli account **Business** vedono solo la *Commercial Music Library (CML)* e non trovano suoni/mashup protetti da copyright nella barra di ricerca.

---

## Protocollo a 4 Fasi per Identificare l'Audio Esatto (Mashup, Velocizzati & Rallentati)

Un singolo passaggio cieco di Shazam **sbaglia spesso** sui trend TikTok: su un mashup riconosce solo una delle due tracce e sui vocalizzi acapella può restituire cover completamente errate (es. aveva scambiato il vocalizzo *"Defying Gravity"* di Cynthia Erivo per *"Just Breathe — Brianne Larkin"*). Segui sempre tutte e 4 le fasi:

### Fase 1 — Ascolto Diretto Multimodale (`read_file`, OBBLIGATORIO)
- Apri sempre `audio_originale.mp3` direttamente con `read_file` prima di fidarti di qualsiasi tool automatico.
- Trascrivi le parole esatte cantate/parlate **prima** del beat drop (`0 -> T_drop`) e **dopo** il beat drop (`T_drop -> fine`). Nei mashup TikTok le due metà appartengono quasi sempre a due brani diversi!

### Fase 2 — Multi-Window + Tempo-Sweep `find-audio` (`scripts/reel_cloner.py find-audio`)
Lancia lo script CLI sull'audio estratto:
```bash
python scripts/reel_cloner.py find-audio <workdir>/clips/audio_originale.mp3 --hook "<query/testo hook>" --drop-hint 3.8 --tempo-sweep
```
Cosa esegue automaticamente lo script:
1. Analizza **3 finestre temporali distinte** via `shazamio`: `full` (`0..15s`), `pre` (`0..drop_hint`) e `post` (`drop_hint..14s`). Se `pre` e `post` restituiscono brani diversi segnala **`MASHUP / TRANSITION DETECTED: Song A x Song B`**.
2. Se `1.0x` non trova match (audio Nightcore/Sped Up o Slowed + Reverb), `--tempo-sweep` riprova automaticamente a `0.82x` e `1.20x` (equivalente manuale FFmpeg: `ffmpeg -i audio.mp3 -af "asetrate=48000*1.23,aresample=48000" audio_fast.mp3`).
3. Calcola i picchi energetici RMS per individuare l'istante di **beat drop** da incrociare con i cut visivi.
4. *(Fallback per mashup sovrapposti vocal + base sullo stesso beat o edit SoundCloud oscuri)*: separa prima voce e strumentale localmente con **Demucs / UVR (Ultimate Vocal Remover)** e lancia `find-audio` sugli stem isolati, oppure incolla il link video su identifier multi-database (**AHA Music / ACRCloud**, **SongFromLink**) o su `r/NameThatSong` (`u/RecognizeSong`).

### Fase 3 — Metodo 1 In-App vs Metodo 2 Forbici ✂️
- **Metodo 1 — Ricerca Diretta del Mashup / Suono Originale in TikTok:** Cerca nella scheda **Suoni** il nome del mashup combinato (`"Song A x Song B"` + eventuale creator dell'edit, es. `@chris7ianrose`, `Ryan Chong`), oppure la frase esatta cantata al drop. Verifica dall'anteprima e usa il suono con il **maggior numero di video reali già collegati**.
- **Metodo 2 — Traccia Ufficiale Singola + Forbici ✂️:** Se usi la traccia commerciale ufficiale singola, tocca **Forbici ✂️** sull'onda sonora e trascina l'attacco al timestamp preciso rispetto allo stacco video (`T_drop`).

### Fase 4 — Sincronia Esterna sul Waveform (`MUTO`)
Tutti i frame visivi di stacco (`Intro -> PC -> Outro`) devono corrispondere al millisecondo alla forma d'onda dell'audio di riferimento **prima** di esportare il video **MUTO**: così, appena agganci il suono nativo su TikTok e allinei il primo battito / stacco iniziale, il video resta a tempo per tutta la durata senza drift.

---

## Tabella di Riepilogo Casi Reali Verificati

| Format / Campagna | Nome Suono / Query Esatte nella scheda **Suoni** TikTok | Componenti Reali Verificate (Ascolto + Multi-Window Shazam) | Cue di Riconoscimento & Allineamento Forbici ✂️ |
|---|---|---|---|
| **`rock-v1`** (`ADDIO CLAUDE MAX`) | `"Rock That Body x Outside"` · `"Rock That Body x Outside Ryan Chong"` · `"I wanna rock right now Outside"` | **Rock That Body** *(Black Eyed Peas)* × **Outside (feat. Ellie Goulding)** *(Calvin Harris)* — offset Shazam parte Outside `03:26.09` (`97.71s` sul pre-drop Rock That Body) | Parte con *"I wanna rock right now"* (`2.60s` / `f79` cut esatto su PC al drop di *"Outside / I wanna get in the light"*) |
| **`rock-v2`** (`ADDIO GPT-6`) | `"Rock That Body x Outside"` · `"Rock That Body x Outside Ryan Chong"` · `"I wanna rock right now Outside"` | **Rock That Body** *(Black Eyed Peas)* × **Outside (feat. Ellie Goulding)** *(Calvin Harris)* | Intro lampo `1.97s` (`f60` stacco immediato su PC al beat) |
| **`gospel-v3`** (`ADDIO CLAUDE MAX`) | `"Defying Gravity x God Is"` · `"chris7ianrose defying gravity god is"` · `"Everything that hath breath praise the Lord"` | **Defying Gravity** *(Cynthia Erivo, *Wicked*)* intro vocalizzo × **God Is** *(Kanye West, *Jesus Is King*)* — mashup virale di **`@chris7ianrose`** | Intro acuto/vocalizzo epico *"Aaah..."*, **stacco esatto su PC a `+3.80s` (`f115`)** sull'attacco di *"Everything that hath breath praise the Lord"*; outro a `+13.47s` (`f405`) |
| **`gospel-v4`** (`ADDIO CLAUDE MAX`) | `"Defying Gravity x God Is"` · `"chris7ianrose defying gravity god is"` · `"Worship Christ with the best"` | **Defying Gravity** *(Cynthia Erivo)* intro × **God Is** *(Kanye West)* — edit **`@chris7ianrose`** *(identico a `v3`)* | Vocalizzo epico iniziale, **stacco esatto su PC a `+3.83s` (`f116`)** su *"Everything that hath breath praise the Lord"*; outro a `+13.10s` (`f394`) |
| `09-eva-genie-wishes` | `"genio tre desideri"` / `"genio 3 desideri"` / `"Took Her To The O"` | *Took Her To The O (Fine Tuned Version)* — King Von | Forbici ✂️ `00:07.86` (occhi aperti `+4.50s`, pill `+5.47s`, cut `+6.00s`) |
| `08-eva-google-flow` | `"the guy next to me is using claude"` / `"better off alone"` | *Better Off Alone (DZ3 Version)* — DZ3 | Forbici ✂️ `01:41.46` (cut MacBook `+2.33s`, voce `+4.85s`) |

---

## Checklist Obbligatoria alla Consegna

Quando consegni un TikTok pronto al creator, includi **SEMPRE**:
1. Il **solo file `*-TIKTOK-MUTO.mp4`** (`-an`, zero audio muxato salvo `--with-audio` richiesto).
2. Il **nome esatto del mashup/brano e del creator originale** verificato via ascolto `read_file` + `find-audio` multi-window (mai un falso positivo single-pass di Shazam).
3. Le **2–3 query esatte copia-incolla** per la scheda **Suoni** di TikTok.
4. La **frase cantata di riferimento + timestamp di stacco/Forbici ✂️** (`+2.60s`, `+3.80s`, ecc.) e la conferma di impostare **Suono originale `0%` / Suono aggiunto `100%`** su account **Personale / Creator**.
