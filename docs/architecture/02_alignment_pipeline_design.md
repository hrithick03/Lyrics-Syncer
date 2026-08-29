# Architecture Document 02: Alignment Pipeline Design

## 1. End-to-End Pipeline Execution Flow

```
Raw Audio File + Raw Lyrics Text
               │
               ▼
┌────────────────────────────────────────────────────────┐
│ STEP 1: Input Ingestion & Sanitization                 │
│ - Validate audio format (WAV, MP3, FLAC, AAC)          │
│ - Parse lyrics text into structural line blocks        │
│ - Strip metadata tags, chords, and extraneous noise    │
└──────────────────────────────┬─────────────────────────┘
                               │
                               ▼
┌────────────────────────────────────────────────────────┐
│ STEP 2: Music Stem Isolation (Demucs v4)               │
│ - Pass audio through `htdemucs`                        │
│ - Save / stream isolated 16kHz mono `vocals.wav`       │
└──────────────────────────────┬─────────────────────────┘
                               │
                               ▼
┌────────────────────────────────────────────────────────┐
│ STEP 3: Voice Activity Detection (Silero VAD)          │
│ - Generate binary vocal mask: M_vad[t] in {0, 1}       │
│ - Extract non-vocal interlude ranges: [(t_0, t_1), ...]│
└──────────────────────────────┬─────────────────────────┘
                               │
                               ▼
┌────────────────────────────────────────────────────────┐
│ STEP 4: Tamil NLP & Phonetic Mapping                   │
│ - Unicode NFC Normalization                            │
│ - Script detection (Tamil vs. Romanized Tanglish)      │
│ - G2P transliteration & character/phoneme tokenization │
│ - Construct Token-to-Line index map: Map(token_i -> L) │
└──────────────────────────────┬─────────────────────────┘
                               │
                               ▼
┌────────────────────────────────────────────────────────┐
│ STEP 5: Acoustic Emission Extraction (MMS-Tamil)       │
│ - Forward pass vocal audio through CTC acoustic model  │
│ - Compute Log-Softmax matrix: M in R^{T x Vocabulary}  │
└──────────────────────────────┬─────────────────────────┘
                               │
                               ▼
┌────────────────────────────────────────────────────────┐
│ STEP 6: CTC Segmentation & Trellis Alignment           │
│ - Construct dynamic programming trellis                │
│ - Compute optimal alignment path pi* with skip penalty │
│ - Map token timestamps -> word & line boundaries       │
└──────────────────────────────┬─────────────────────────┘
                               │
                               ▼
┌────────────────────────────────────────────────────────┐
│ STEP 7: Post-Processing & Refinement                   │
│ - Snap line starts to vocal onsets (librosa.onset)     │
│ - Enforce minimum interlude silence boundaries         │
│ - Calculate line-level confidence scores               │
└──────────────────────────────┬─────────────────────────┘
                               │
                               ▼
┌────────────────────────────────────────────────────────┐
│ STEP 8: Output Serialization                           │
│ - Export to .lrc, .json, .ttml, .vtt                   │
└────────────────────────────────────────────────────────┘
```

---

## 2. Detailed Algorithm & Pseudocode

### A. CTC Segmentation Core Algorithm
The alignment problem is formulated as finding the optimal sequence of states $s_1, s_2, \dots, s_T$ that aligns the ground-truth token sequence $y = (y_1, y_2, \dots, y_U)$ to the frame emissions matrix $\mathbf{M} \in \mathbb{R}^{T \times K}$.

```python
def align_lyrics_ctc_segmentation(
    vocal_audio_16k: np.ndarray,
    lyrics_lines: list[str],
    acoustic_model,
    tokenizer,
    vad_mask: np.ndarray
) -> list[dict]:
    """
    Core CTC Segmentation Alignment Algorithm.
    """
    # 1. Phonetically tokenize all lines and track line boundary indices
    flat_tokens = []
    line_token_spans = [] # [(start_idx, end_idx), ...]
    
    current_idx = 0
    for line in lyrics_lines:
        normalized_line = normalize_tamil_text(line)
        tokens = tokenizer.encode(normalized_line)
        start = current_idx
        end = current_idx + len(tokens)
        line_token_spans.append((start, end))
        flat_tokens.extend(tokens)
        current_idx = end

    # 2. Extract Acoustic Emissions (Log Posterior Matrix)
    # Shape: [T, Vocab_Size]
    log_probs = acoustic_model.extract_emissions(vocal_audio_16k)
    T, V = log_probs.shape
    U = len(flat_tokens)

    # 3. Apply VAD Prior Masking to Emissions
    # Suppress non-blank emissions during instrumental interludes
    blank_idx = tokenizer.blank_id
    for t in range(T):
        if vad_mask[t] == 0: # Instrumental / Silence frame
            # Boost blank probability, suppress character tokens
            log_probs[t, :] -= 5.0
            log_probs[t, blank_idx] = 0.0

    # 4. Execute CTC-Segmentation Dynamic Programming
    # Returns optimal time boundaries [t_start_i, t_end_i] for each token/character
    token_alignments, line_scores = ctc_segmentation.obtain_alignments(
        log_probs=log_probs,
        text_tokens=flat_tokens,
        line_token_spans=line_token_spans
    )

    # 5. Aggregate Character Timestamps into Line-Level Timestamps
    synced_lines = []
    for line_idx, (line_text, (start_tok, end_tok)) in enumerate(zip(lyrics_lines, line_token_spans)):
        t_start = token_alignments[start_tok]['start_time']
        t_end = token_alignments[end_tok - 1]['end_time']
        confidence = line_scores[line_idx]

        # Post-Processing: Snap start time to nearest vocal onset
        refined_start = snap_to_vocal_onset(vocal_audio_16k, t_start, window=0.100)

        synced_lines.append({
            "line_number": line_idx + 1,
            "text": line_text,
            "start_time": round(refined_start, 2),
            "end_time": round(t_end, 2),
            "confidence": round(confidence, 3)
        })

    return synced_lines
```

---

## 3. Edge Case Resolution Matrix

| Edge Case Scenario | Root Cause | System Resolution Strategy |
| :--- | :--- | :--- |
| **Long Instrumental Interludes (30s+)** | Flute/Guitar solo between Pallavi & Charanam | VAD masks emissions to blank-only; CTC segmentation skips the gap without advancing text tokens. |
| **Omitted Chorus in Lyrics (Sung $3\times$, Written $1\times$)** | Shorthand lyrics text | **Structural Pattern Detector:** Analyzes audio energy peaks to identify repeated acoustic themes; offers automatic text duplication pre-pass. |
| **Singer Ad-libs & Vocables (e.g. *Oh yeah*, *ஹேய்*)** | Text transcript contains only main lyrics | CTC segmentation algorithm treats unmodeled speech as acoustic background, skipping forward to the next matched token. |
| **Rapid Tamil Rap / Fast Kuthu (8+ syll/s)** | High speech rate exceeds 20ms frame resolution | Uses 10ms frame hopping and temperature scaling $T = 1.2$ during emission extraction. |
| **Colloquial Contractions (*வர்றேன்* vs *வருகிறேன்*)** | Website lyrics written in formal Tamil | Phonetic normalization dictionary expands literary verbs into colloquial alternative paths in the alignment trellis. |
| **Tanglish Mixed Lines (*Rowdy Baby unna paatha*)** | Code-switching with English words | Multi-script tokenizer routes English words through CMUDict/English G2P and Tamil words through Tamil G2P into a shared IPA phonetic sequence. |

