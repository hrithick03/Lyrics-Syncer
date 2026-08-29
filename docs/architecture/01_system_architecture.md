# Architecture Document 01: System Architecture

## 1. High-Level Architecture Overview

The Tamil Lyrics Synchronization Engine is designed as a modular, decoupled, pipeline-based system. It accepts raw song audio and untimed lyrics text, processes both through specialized audio and NLP subsystems, and performs high-precision forced alignment to output industry-standard synchronized lyrics.

```
+---------------------------------------------------------------------------------------------------+
|                                 TAMIL LYRICS SYNCHRONIZATION ENGINE                               |
+---------------------------------------------------------------------------------------------------+

           [ Input Audio (MP3/WAV) ]                      [ Raw Lyrics (Tamil/Tanglish) ]
                       |                                                 |
                       v                                                 v
        +------------------------------+                  +------------------------------+
        |   AUDIO PROCESSING SUBSYSTEM |                  |    NLP & PHONETIC SUBSYSTEM  |
        |  - Demucs v4 Stem Isolation  |                  |  - Unicode NFC Normalization |
        |  - 16 kHz Mono Resampling    |                  |  - Script Detection/Translit |
        |  - Silero VAD Vocal Masking  |                  |  - Tamil G2P & IPA Converter |
        |  - Onset / Beat Extraction   |                  |  - Line/Word Tokenizer       |
        +--------------+---------------+                  +--------------+---------------+
                       |                                                 |
                       | (Isolated Vocal Audio)                          | (Phoneme/Token Sequence)
                       +-----------------------+-------------------------+
                                               |
                                               v
                                +------------------------------+
                                |  ACOUSTIC EMISSION SUBSYSTEM |
                                |  - Meta MMS-Tamil /          |
                                |    IndicConformer (CTC)      |
                                |  - Log-Softmax Posterior     |
                                |    Matrix M in R^{T x K}     |
                                +--------------+---------------+
                                               |
                                               v
                                +------------------------------+
                                |   FORCED ALIGNMENT ENGINE    |
                                |  - CTC Segmentation Core     |
                                |  - Dynamic Trellis Search    |
                                |  - VAD Mask Constraint       |
                                |  - Line Boundary Resolver    |
                                +--------------+---------------+
                                               |
                                               v
                                +------------------------------+
                                |   POST-PROCESSING & REFINER  |
                                |  - Vocal Onset Snapping      |
                                |  - Interlude Padding Filter  |
                                |  - Confidence Scoring & QA   |
                                +--------------+---------------+
                                               |
                                               v
                                +------------------------------+
                                |     EXPORTERS & ADAPTERS     |
                                |  - Standard LRC (.lrc)       |
                                |  - Enhanced Word LRC         |
                                |  - TTML / WebVTT / JSON      |
                                +------------------------------+
```

---

## 2. Subsystem Descriptions & Responsibilities

### Subsystem A: Audio Processing Subsystem (`audio/`)
- **Isolation:** Executes Hybrid Transformer Demucs (`htdemucs`) to strip drums, bass, and accompaniment, returning an isolated vocal track.
- **Resampling & Normalization:** Converts audio to 16,000 Hz, single-channel mono PCM float32, normalized to -16 LUFS.
- **Voice Activity Detection (VAD):** Runs Silero VAD to generate a temporal activity mask $M_{vad}(t) \in \{0, 1\}$ over 20ms frames, identifying vocal vs. instrumental segments.
- **Onset Detection:** Uses `librosa.onset.onset_detect` on the vocal stem to detect precise vocal attack transients.

### Subsystem B: NLP & Phonetic Subsystem (`nlp/`)
- **Unicode Normalizer:** Applies Unicode NFC normalization and strips non-lyric artifacts (e.g. guitar chords, timestamps, brackets).
- **Script Detector & Transliteration:** Automatically identifies Tamil script vs. Romanized Tanglish. Translates Tanglish to Tamil Unicode where required or produces a unified IPA phoneme stream.
- **G2P Converter:** Maps Tamil graphemes to phonetic sequences accounting for Tamil allophonic voicing rules (intervocalic and post-nasal transformations).
- **Token Map Preserver:** Maintains a bi-directional mapping between raw user input characters, normalized words, and the internal phoneme sequence, ensuring generated timestamps correctly map back to the user's original text.

### Subsystem C: Acoustic Emission Subsystem (`acoustic/`)
- **Model Loader:** Loads pre-trained CTC acoustic checkpoints (e.g., Meta MMS-Tamil `facebook/mms-1b-all` or AI4Bharat `IndicConformer`).
- **Emission Extractor:** Passes 16kHz vocal audio chunks through the encoder network to produce frame-level posterior probability matrices:
  $$\mathbf{P}(c_t | \mathbf{x}) = \text{softmax}(\mathbf{z}_t)$$
  with temporal frame resolution of $\approx 20\text{ms}$ per step.

### Subsystem D: Forced Alignment Engine (`alignment/`)
- **Trellis Construction:** Builds the CTC search graph combining the ground-truth token sequence and audio frame probabilities.
- **CTC Segmentation Algorithm:** Executes dynamic programming to find the maximum-likelihood path $\pi^*$ that matches the lyrics sequence against audio frames while allowing skips across non-vocal sections.
- **VAD Constraint Enforcement:** Penalizes or prevents alignment paths that place lyric tokens inside known non-vocal interlude regions.

### Subsystem E: Post-Processing & Refiner (`refiner/`)
- **Onset Snapping:** Snaps line start timestamps to the nearest acoustic vocal onset if within a $\pm 80\text{ms}$ threshold.
- **Interlude Clamping:** Enforces minimum silence gaps between lines when separated by instrumental breaks.
- **Confidence Scorer:** Calculates line-level acoustic likelihood scores $\bar{s}_{line} \in [0.0, 1.0]$. Flags lines with score $< 0.65$ as low confidence.

### Subsystem F: Exporters & Formatters (`formatters/`)
- **Serializers:** Converts the unified internal timestamp object into:
  1. Standard `.lrc` (Line-level sync)
  2. Enhanced `.lrc` (Word-level sync)
  3. Apple Music `.ttml` (Karaoke XML)
  4. Web `.vtt` (WebVTT subtitles)
  5. Native `.json` (Full metadata, confidence scores, word boundaries)

---

## 3. Technology Stack & Framework Choices

| Layer | Recommended Library / Tool | Justification |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Standard ecosystem for AI/ML, audio processing, and NLP. |
| **Deep Learning Framework** | PyTorch 2.x + Hugging Face `transformers` | SOTA model support for Wav2Vec 2.0, MMS, and RoFormer. |
| **Source Separation** | `demucs` (v4 Hybrid Transformer) | Best balance of vocal isolation quality and inference stability. |
| **VAD** | `silero-vad` (PyTorch / ONNX) | Ultra-fast (<1ms), robust against vocal bleed-through. |
| **Audio I/O & DSP** | `torchaudio`, `soundfile`, `librosa` | High-fidelity audio resampling, onset detection, and tensor manipulation. |
| **Tamil NLP & G2P** | `open-tamil`, `epitran`, `unicodedata` | Robust Tamil unicode decomposition, syllabification, and IPA mapping. |
| **Alignment Algorithm** | `ctc-segmentation` (C++/Cython accelerated) | Efficient $O(T \cdot N)$ memory-bounded Viterbi search. |
| **API / Packaging** | FastAPI, Pydantic v2 | High-speed async REST API for feeding web/mobile frontends. |

