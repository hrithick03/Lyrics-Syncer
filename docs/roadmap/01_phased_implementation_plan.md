# Roadmap Document 01: Phased Implementation Plan

## 1. Project Phase Overview

The project is structured into four sequential phases, progressing from deep research and context establishment to full production deployment:

```
[ PHASE 1: RESEARCH & SYSTEM DESIGN ] (CURRENT - COMPLETED)
├── Deep Technical Investigation (Singing ASR, FA, Music DSP, Tamil NLP)
└── Architecture, Context Brain, and Data Flow Blueprint
                   │
                   ▼
[ PHASE 2: EXPERIMENTAL PROTOTYPE & BENCHMARK SUITE ]
├── Curate Initial Benchmark Songs (TamilSync-10)
├── Minimal Viable Pipeline (Demucs v4 + Meta MMS-Tamil + CTC Segmentation)
└── Quantitative Baseline Evaluation & Accuracy Tuning
                   │
                   ▼
[ PHASE 3: PRODUCTION CORE ALIGNMENT ENGINE ]
├── Tamil G2P & Script Transliteration Module
├── VAD-Constrained Trellis Search & Vocal Onset Snapping
├── Robust Edge Case Handler (Repeated Chorus, Interludes, Slang)
└── Multi-Format Exporters (.lrc, .json, .ttml, .vtt)
                   │
                   ▼
[ PHASE 4: API, UI & HUMAN-IN-THE-LOOP EDITOR ]
├── High-Throughput FastAPI Microservice
├── Interactive Web UI (Waveform Visualizer, Sync Player, Fine-Tuning Editor)
└── Batch Ingestion & Community QA Verification Workflow
```

---

## 2. Phase Breakdown & Deliverables

### Phase 1: Research & System Design (COMPLETED)
- **Objective:** Establish comprehensive technical foundation, architectural blueprints, and AI context system before writing application code.
- **Key Deliverables:**
  - `PROJECT_CONTEXT.md`
  - `README.md`
  - 5 Research Whitepapers (`docs/research/*.md`)
  - 3 Architecture Specifications (`docs/architecture/*.md`)
  - Phased Roadmap (`docs/roadmap/*.md`)

---

### Phase 2: Experimental Prototype & Benchmark Suite
- **Objective:** Prove feasibility with a working Python script and measure initial alignment accuracy against a 10-song ground-truth Tamil dataset.
- **Tasks:**
  1. **Dataset Creation:** Hand-annotate 10 diverse Tamil songs with line-level ground-truth timestamps (`tests/data/ground_truth/`).
  2. **Pipeline Prototype (`src/prototype/`):**
     - Load audio $\to$ Run Demucs v4 to isolate vocals.
     - Tokenize Tamil lyrics text $\to$ Run Meta MMS-Tamil / Wav2Vec2 CTC.
     - Apply CTC segmentation $\to$ Output raw timestamps.
  3. **Benchmark Script:** Run automated evaluation computing MAE, $\text{PCC}_{500\text{ms}}$, and $\text{PCC}_{200\text{ms}}$.
- **Success Criteria:** Baseline prototype achieves $\text{PCC}_{500\text{ms}} \ge 80\%$ on the 10 benchmark songs.

---

### Phase 3: Production Core Alignment Engine
- **Objective:** Build the modular, fully-featured, production-ready Python alignment engine.
- **Tasks:**
  1. **NLP Subsystem (`src/lyrics_sync/nlp/`):**
     - NFC Unicode normalization.
     - Script detection & Tanglish bidirectional transliteration.
     - Rule-based Tamil G2P with allophonic voicing adjustments.
  2. **Audio & VAD Subsystem (`src/lyrics_sync/audio/`):**
     - Demucs v4 wrapper with GPU/CPU caching.
     - Silero VAD integration for vocal boundary detection.
     - Librosa vocal onset detector for micro-timing refinement.
  3. **Alignment Engine (`src/lyrics_sync/engine/`):**
     - CTC Segmentation with VAD masking and linear-memory dynamic programming.
     - Line and word-level timestamp aggregation.
     - Acoustic confidence score calculation.
  4. **Exporters (`src/lyrics_sync/exporters/`):**
     - Standard LRC, Enhanced LRC, Apple Music TTML, WebVTT, and Native JSON.
- **Success Criteria:** $\text{PCC}_{500\text{ms}} \ge 95\%$, $\text{PCC}_{200\text{ms}} \ge 85\%$, zero monotonicity errors.

---

### Phase 4: API, Interactive UI & Cloud Deployment
- **Objective:** Wrap the engine into an intuitive web application and developer API.
- **Tasks:**
  1. **REST API (`src/api/`):**
     - FastAPI asynchronous endpoints for song upload, sync generation, and batch processing.
     - Background job queue (Celery / Redis / RQ) for long-running song alignment tasks.
  2. **Web Frontend:**
     - Interactive audio player with synchronized scrolling lyrics preview (like Spotify/Apple Music).
     - Timeline waveform editor allowing users to drag/nudge line timestamps if minor human review is desired.
     - Instant one-click download in `.lrc` or `.ttml`.
  3. **Packaging & Docker:**
     - Multi-stage Dockerfile with GPU acceleration support (CUDA).

