# 🎵 Tamil Lyrics Synchronization Engine

> **Automated, high-precision lyrics-to-audio synchronization for Tamil music streaming, karaoke, and accessibility.**

---

## 📌 Project Overview
Millions of Tamil songs have text lyrics available across the web, but lack time-synchronized timestamps. This project provides a specialized, deep-learning-driven forced alignment pipeline designed specifically for Tamil music. It bridges raw polyphonic audio and untimed text lyrics to generate synchronized line-level and word-level timestamps.

```
+------------------+      +--------------------+
| Tamil Song Audio |  +   | Tamil Lyrics (Text)|
+--------+---------+      +---------+----------+
         |                          |
         +------------+-------------+
                      v
       +------------------------------+
       | AI / Audio Alignment Engine  |
       +--------------+---------------+
                      v
       +------------------------------+
       |   Timestamped Tamil Lyrics   |
       |    (.lrc / .ttml / .json)    |
       +------------------------------+
```

---

## 📚 Documentation Index

### 🔬 Research Documentation (`docs/research/`)
Comprehensive investigation into the acoustic, algorithmic, and linguistic landscape:
- **[01. Speech Recognition & Singing ASR](docs/research/01_speech_recognition_and_singing_asr.md)**: Whisper, WhisperX, CTC acoustic models, AI4Bharat Indic models, and the acoustics of singing vs. speech.
- **[02. Forced Alignment Strategies](docs/research/02_forced_alignment_strategies.md)**: Dynamic Time Warping (DTW), CTC Segmentation, Viterbi Trellis alignment, frame-level posterior computation.
- **[03. Music Audio Preprocessing & Separation](docs/research/03_music_audio_preprocessing_and_separation.md)**: SOTA stem separation (Demucs v4 HTDemucs, BS-RoFormer), Voice Activity Detection (Silero VAD), and interlude detection.
- **[04. Tamil NLP, Phonetics & Singing Nuances](docs/research/04_tamil_nlp_phonetics_and_singing_nuances.md)**: Tamil Unicode structure, grapheme-to-phoneme (G2P), colloquial vs. formal Tamil, melisma, code-switching (Tanglish).
- **[05. Existing Systems & Industry Standards](docs/research/05_existing_systems_and_industry_standards.md)**: Spotify/Musixmatch architectures, LRC/TTML/WebVTT specifications, and academic state of the art (DALI, JamendoLyrics++).

### 🏛️ Architecture & System Design (`docs/architecture/`)
- **[01. System Architecture](docs/architecture/01_system_architecture.md)**: High-level component topology, modular decoupled boundaries, and execution pipeline.
- **[02. Alignment Pipeline Design](docs/architecture/02_alignment_pipeline_design.md)**: In-depth dataflow, algorithm pseudocode, edge case handling, and fallbacks.
- **[03. Evaluation & Benchmarks](docs/architecture/03_evaluation_and_benchmarks.md)**: Ground-truth dataset creation, evaluation metrics (Mean Absolute Error, Tolerance Windows +/-200ms/500ms, Line Error Rate).

### 🗺️ Project Roadmap (`docs/roadmap/`)
- **[01. Phased Implementation Plan](docs/roadmap/01_phased_implementation_plan.md)**: Roadmap from Research (Phase 1) through Prototyping (Phase 2), Production Pipeline (Phase 3), and UI/API (Phase 4).

---

## 🛠️ Key Technical Challenges Addressed
1. **Singing Acoustic Mismatch:** Speech models fail when vowels are elongated over musical bars. We combine stem separation with CTC segmentation and acoustic framing.
2. **Heavy Polyphonic Backgrounds:** Instruments and percussion (Mridangam, Thavil, Drums, Bass) are cleanly removed using Hybrid Transformer Demucs before acoustic feature extraction.
3. **Tamil Orthography vs. Phonology:** Tamil script does not have separate letters for voiced/unvoiced stops (e.g., 'க' can be `[k]`, `[g]`, `[x]`, `[ɣ]`). Our pipeline incorporates Tamil-aware G2P and phonetic mapping.
4. **Tanglish & Code-Switching:** Dual-mode text normalization handles Tamil script, Romanized Tanglish, and English loan words.
5. **Long Instrumental Breaks:** Automatic VAD masking prevents lyrics from being erroneously aligned across interludes, guitar solos, or BGM sequences.

---

## 🚀 Status
- **Current Phase:** Phase 1 (Technical Research & Architecture Design) ✅
- **Next Phase:** Phase 2 (Experimental Prototyping & Benchmark Dataset Construction)

