# Research Document 05: Existing Systems & Industry Standards

## 1. Industry Standard Synchronized Lyrics Formats

Time-synchronized lyrics are encoded across four primary industry standard file formats:

### A. Simple LRC Format (`.lrc`)
The universal standard for line-level synchronized lyrics, supported across almost all media players (VLC, Poweramp, Foobar2000, Android/iOS players).

```text
[ti:Malare Mounama]
[ar:S.P. Balasubrahmanyam, S. Janaki]
[al:Karna]
[length:05:12]

[00:18.45]மலரே மௌனமா மௌனமே வேதமா
[00:26.12]மலர்கள் பேசுமா பேசினால் ஓயுமா அன்பே
[00:34.80]மலரே மௌனமா மௌனமே வேதமா
```
- **Syntax:** `[mm:ss.xx]` where `mm` is minutes, `ss` is seconds, and `xx` is hundredths of a second (or `xxx` for milliseconds).

### B. Enhanced LRC Format (Word-Level Sync)
An extension to LRC enabling word-by-word or syllable-by-syllable highlight timing:

```text
[00:18.45]<00:18.45>மலரே <00:20.10>மௌனமா <00:22.30>மௌனமே <00:24.05>வேதமா
```

### C. TTML (Timed Text Markup Language - Apple Music & Spotify XML)
Used by Apple Music and Amazon Music for rich karaoke typography, dual-singer attribution, and syllable-level glow animations:

```xml
<tt xmlns="http://www.w3.org/ns/ttml" xmlns:itunes="http://music.apple.com/lyric-ttml">
  <head>
    <metadata>
      <itunes:songTitle>Malare Mounama</itunes:songTitle>
    </metadata>
  </head>
  <body>
    <div>
      <p begin="00:00:18.450" end="00:00:25.800" itunes:agent="v1">
        <span begin="00:00:18.450" end="00:00:20.100">மலரே </span>
        <span begin="00:00:20.100" end="00:00:22.300">மௌனமா </span>
        <span begin="00:00:22.300" end="00:00:24.050">மௌனமே </span>
        <span begin="00:00:24.050" end="00:00:25.800">வேதமா</span>
      </p>
    </div>
  </body>
</tt>
```

### D. WebVTT (`.vtt`) & Native JSON Schema
Standard for HTML5 web players. Our engine defines a clean, native JSON schema that losslessly exports to LRC, TTML, and WebVTT.

```json
{
  "metadata": {
    "title": "Malare Mounama",
    "artist": "S.P. Balasubrahmanyam, S. Janaki",
    "language": "ta",
    "duration_sec": 312.45
  },
  "lines": [
    {
      "line_id": 1,
      "text": "மலரே மௌனமா மௌனமே வேதமா",
      "start_time": 18.45,
      "end_time": 25.80,
      "confidence": 0.94,
      "words": [
        {"word": "மலரே", "start_time": 18.45, "end_time": 20.10, "confidence": 0.96},
        {"word": "மௌனமா", "start_time": 20.10, "end_time": 22.30, "confidence": 0.93},
        {"word": "மௌனமே", "start_time": 22.30, "end_time": 24.05, "confidence": 0.95},
        {"word": "வேதமா", "start_time": 24.05, "end_time": 25.80, "confidence": 0.92}
      ]
    }
  ]
}
```

---

## 2. How Commercial Music Platforms Approach Lyrics Sync

### Musixmatch (Primary supplier for Spotify, Apple Music, Instagram)
- **Workflow:** 
  1. Community and AI scrape/ingest untimed plain text lyrics.
  2. Proprietary AI auto-syncs the lyrics using isolated stems (internally separated).
  3. "Curator Community" (human power users) uses the desktop/mobile Musixmatch Studio app to manually tap timestamps and fix AI alignment drift.
  4. Verified lyrics are pushed via API to Spotify / Apple Music.
- **Pain Point for Tamil:** Extremely low coverage of synchronized Tamil songs because the community manual-sync workforce is primarily Western/Latin-focused, and their generic alignment models struggle on Indian music.

### Spotify In-House Sync
- Spotify's research team (Durand et al., ICASSP 2023) developed internal contrastive audio-to-lyrics models for automatic catalog backfilling, but coverage remains skewed toward Western top-40 hits.

---

## 3. Academic Datasets & State of the Art

| Dataset / Project | Language Scope | Size | Ground Truth Granularity | Public Availability |
| :--- | :--- | :--- | :--- | :--- |
| **DALI (Dataset of Audio, Lyrics, and Intentions)** | English, French, German, Spanish, Italian (Western) | 5,358 songs | Syllable, word, line, paragraph | Open (metadata/alignment) |
| **JamendoLyrics / JamendoLyrics++** | English, French, German, Spanish | 100 songs | Word and Line | Open |
| **SingaAlign / lyrics-aligner** | English | 1,000+ tracks | Word and Line | Open-source code |
| **Tamil Music Synchronized Corpora** | **Tamil** | **Zero publicly standardized datasets** | **None** | **Major Open Gap** |

### The Unique Opportunity for Our Project
No open-source, production-grade lyrics alignment engine or benchmark dataset exists specifically optimized for the acoustic and linguistic realities of **Tamil music**. This project directly fills this industry-wide vacuum.

