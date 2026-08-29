# Research Document 03: Music Audio Preprocessing & Separation

## 1. Why Source Separation is the Cornerstone of Lyrics Alignment

In commercial music recordings, the vocal track is mixed with multiple competing acoustic sources:
- **Rhythm Section:** Kick drums, snare, bass guitar, Indian percussion (mridangam, thavil, tabla, ghatam).
- **Harmonic Accompaniment:** Acoustic/electric guitars, grand piano, keyboards, synthesisers.
- **Melodic Orchestration:** String ensembles, violins, flutes, nadaswaram, brass.
- **Production Effects:** Heavy reverberation, stereo delay, chorus, auto-tune.

When polyphonic music is fed into speech recognition or forced alignment models, the non-vocal audio produces false acoustic activations, masking consonant bursts and corrupting CTC emission matrices. 

**Vocal stem isolation reduces Word Error Rates (WER) and Alignment Timestamp Errors by over 65% across all musical genres.**

---

## 2. Deep Comparison of Source Separation Architectures

```
+-----------------------------------------------------------------------------------+
|                        Source Separation Evolution (2020 - 2024)                  |
+-----------------------------------------------------------------------------------+
| Spleeter (2019)       --> Demucs v3/v4 (2022)        --> BS-RoFormer / MDX23 (2024)|
| 2D Spectrogram U-Net  --> Hybrid Transformer Demucs  --> Band-Split RoFormer      |
| SDR: ~5.5 - 6.5 dB    --> SDR: ~8.5 - 9.2 dB         --> SDR: ~9.8 - 10.5 dB      |
| High phase artifacts  --> Pristine vocal transient   --> Studio-quality vocal stem|
+-----------------------------------------------------------------------------------+
```

### A. Demucs v4 (Hybrid Transformer Demucs - `htdemucs` / `htdemucs_ft`)
- **Developer:** Meta AI Research (Alexandre Défossez).
- **Architecture:** Dual-domain model operating simultaneously in the **time domain** (waveform ConvNet) and **frequency domain** (spectrogram Transformer with cross-attention).
- **Vocal Separation Quality (SDR):** ~9.0 dB on MUSDB18-HQ benchmark.
- **Performance & Usability:**
  - Highly robust open-source implementation (`pip install demucs`).
  - Pretrained weights freely available (`htdemucs` default, `htdemucs_ft` fine-tuned).
  - Can extract 4 stems (`vocals`, `drums`, `bass`, `other`) or 2 stems (`vocals`, `no_vocals`).
- **Suitability for Project:** **Primary Recommended Separation Engine** for standard production workflows due to its balance of speed, stability, and high vocal clarity.

### B. Band-Split RoFormer (BS-RoFormer / Mel-Band RoFormer)
- **Developer:** ZFTurbo / ByteDance / MDX-23 Challenge Winners.
- **Architecture:** Divides the frequency spectrum into sub-bands and applies Rotary Position Embedding (RoPE) Transformers.
- **Vocal Separation Quality (SDR):** ~10.2+ dB (SOTA as of 2024).
- **Suitability:** Exceptional vocal extraction quality with near-zero bleed-through from drums/brass, ideal for complex Tamil film songs with heavy percussive orchestration.

### C. Deezer Spleeter
- **Architecture:** 12-layer 2D convolutional U-Net on magnitude spectrograms with Wiener filtering.
- **Suitability:** Deprecated for our pipeline. Produces high high-frequency phase smearing ("watery" vocal artifacts) that degrades phonetic consonant recognition.

---

## 3. Voice Activity Detection (VAD) & Interlude Detection

Tamil film songs frequently feature intricate instrumental interludes (charanam breaks, prelude guitar/veena solos) spanning 20 to 60 seconds. A robust alignment engine must detect these boundaries.

```
Song Timeline:
[ 0:00 - 0:18 ] Prelude (Instruments Only)   ---> VAD: SILENT (Mask Alignment)
[ 0:18 - 0:45 ] Pallavi (Vocals Active)       ---> VAD: ACTIVE (Perform Alignment)
[ 0:45 - 1:15 ] Interlude 1 (Flute Solo)      ---> VAD: SILENT (Mask Alignment)
[ 1:15 - 1:50 ] Charanam 1 (Vocals Active)    ---> VAD: ACTIVE (Perform Alignment)
```

### Silero VAD (Recommended VAD Engine)
- **Architecture:** Compact deep learning model (CNN + LSTM/Transformer) trained on over 6,000 languages.
- **Features:**
  - Microsecond latency (< 1ms per 30ms audio chunk).
  - High resilience to background noise and low vocal bleed.
  - Generates binary or continuous speech probability curves $P_{speech}(t) \in [0, 1]$.
- **Usage in Pipeline:**
  1. Detect non-vocal segments $> 3.0$ seconds.
  2. Create **Vocal Anchor Windows** $[T_{start}^i, T_{end}^i]$ where lyrics blocks are expected to reside.
  3. Constrain the CTC Trellis search to only advance within active vocal anchor windows.

---

## 4. Audio Preprocessing Pipeline Specification

To ensure maximum compatibility with downstream acoustic models (MMS, IndicConformer):

```
+-----------------------------------------------------------------------------------+
|                        Audio Preprocessing Steps                                  |
+-----------------------------------------------------------------------------------+
| 1. Ingestion: Load raw audio (MP3/WAV/AAC/FLAC) via SoundFile / PyAV              |
| 2. Separation: Pass through Demucs v4 (htdemucs) -> Extract `vocals.wav`          |
| 3. Resampling: Resample stereo/mono audio to 16,000 Hz Mono (Standard ASR Rate)   |
| 4. Normalization: Apply EBU R128 Loudness Normalization (-16 LUFS target)         |
| 5. VAD Masking: Compute Silero VAD speech probability frames at 50Hz (20ms hops)  |
+-----------------------------------------------------------------------------------+
```

---

## 5. Beat & Tempo Tracking (librosa / Essentia)
In music, vocal line onsets almost always align with musical subdivisions (the 1st or 3rd beat of a measure, or off-beat syncopation).
- **librosa.beat.beat_track:** Extracts tempo (BPM) and beat frames.
- **Onset Snapping:** If the acoustic CTC alignment predicts a line onset at $t = 14.12$s and a strong rhythmic vocal onset / downbeat is detected at $t = 14.10$s, the boundary can be subtly snapped to eliminate human-perceived jitter in the UI.

