# Research Document 01: Speech Recognition & Singing ASR

## 1. Overview & Problem Scope
Automatic Speech Recognition (ASR) converts acoustic speech signals into text transcripts. In the context of lyrics synchronization, ASR models serve two potential functions:
1. **Unconstrained Transcription:** Transcribing song audio without knowing the lyrics beforehand.
2. **Acoustic Posterior Extraction (Emission Generation):** Producing frame-level probabilities over phonemes or characters for a known ground-truth transcript (used in Forced Alignment).

For our system, **we already possess the lyrics text** and need to determine the timestamps. Thus, understanding the acoustic capabilities and failure modes of ASR architectures on singing vocals—especially for Tamil—is critical.

---

## 2. Speech vs. Singing Acoustics: Why Standard ASR Fails on Music

Singing deviates drastically from conversational or read speech across multiple acoustic dimensions:

| Acoustic Dimension | Conversational Speech | Singing Voice | Impact on Standard ASR |
| :--- | :--- | :--- | :--- |
| **Vowel Duration** | 50ms – 250ms | 500ms – 4000ms+ (*Aalap*, Sustained Notes) | ASR models hallucinate repeated characters or prematurely terminate words. |
| **Pitch & Fundamental Frequency ($F_0$)** | Narrow range (80–300 Hz), relatively flat contour | Dynamic range (100–1200+ Hz), large octave jumps, vibrato (4–8 Hz modulation) | Formant shifts confuse standard acoustic models trained on neutral speech prosody. |
| **Phonetic Timing & Melisma** | Strict phoneme transitions with predictable cadence | Melisma (one syllable stretched across multiple musical notes) | Timing boundaries between syllables become smeared and non-linear. |
| **Acoustic Background** | Clean or stationary background noise | Polyphonic instrumentation, heavy percussion, reverberation, delay effects | High Word Error Rate (WER > 60%) if audio is not separated into vocal stems. |
| **Consonant-to-Vowel Energy Ratio** | Balanced energy across consonants and vowels | Vowels carry 90%+ of vocal energy; consonants are softened or shortened | Weak consonant emissions make word onset/offset detection challenging. |

---

## 3. Evaluation of Pre-trained ASR Models for Tamil Lyrics

### A. OpenAI Whisper Family (Whisper, faster-whisper, WhisperX)
- **Architecture:** Encoder-Decoder Transformer operating on 80-channel log-Mel spectrograms (25ms window, 10ms hop).
- **Tamil Capabilities:**
  - `whisper-large-v3` has broad multilingual exposure, including Tamil (~1,000+ hours in pre-training corpus).
  - Performs reasonably on clean spoken Tamil, but exhibits high Word Error Rate (WER > 45%) on sung Tamil.
- **Timestamping Mechanism in Vanilla Whisper:**
  - Uses internal cross-attention timestamp tokens (`<|0.00|>`, `<|0.02|>`, ...).
  - **Limitation:** Timestamps from vanilla Whisper are notoriously jittery, imprecise (often drifting by $\pm 1.5$ seconds), and prone to timestamp hallucination during long musical interludes.
- **WhisperX Enhancement:**
  - WhisperX decouples transcription from timestamping. It runs Whisper for initial text generation/segmentation, and then passes the audio + text to a phoneme-level Wav2Vec 2.0 / CTC model for forced alignment.
  - **Verdict for Our Pipeline:** Whisper's cross-attention is inadequate for line sync alone, but WhisperX's two-stage architecture (using CTC alignment on pre-existing text) is an effective architectural blueprint.

### B. Meta MMS (Massively Multilingual Speech)
- **Model Checkpoints:** `facebook/mms-1b-all`, `facebook/mms-300m`, `facebook/mms-1b-fl102`
- **Architecture:** Wav2Vec 2.0 backbone fine-tuned with CTC loss over 1,400+ languages, including Tamil (`tam`).
- **Tamil Alignment Suitability:**
  - MMS provides dedicated CTC alignment checkpoints (e.g., `mms-300m-1130-forced-aligner`).
  - Output is a frame-level probability distribution over character tokens (Tamil Unicode graphemes or Romanized phonemes).
  - **Advantage:** Unlike encoder-decoder models (Whisper), CTC models produce deterministic, non-autoregressive frame-by-frame emissions without hallucinating extra phrases.
  - **Verdict:** Primary candidate for acoustic emission extraction in our Tamil forced alignment pipeline.

### C. AI4Bharat Speech Models (IndicConformer & IndicWav2Vec)
- **Model Checkpoints:** `ai4bharat/indic-conformer-600m-multilingual`, `ai4bharat/indicconformer_stt_ta_hybrid_ctc_rnnt_large`
- **Trained Corpus:** Over 10,000+ hours of Indian language speech (Kathbath, Shrutilipi, IndicVoices).
- **Tamil Specifics:**
  - Exceptionally high phonetic fidelity for Tamil accents, regional variations (Chennai, Madurai, Coimbatore, Sri Lankan Tamil), and Indic phonetics.
  - Hybrid CTC/RNN-T architecture allows accessing the intermediate CTC linear layer to extract character/subword emissions.
  - **Verdict:** Highly promising candidate for native Tamil phonetic understanding; requires NeMo or ONNX runtime wrapper.

---

## 4. Singing-Specific ASR & Adaptation Techniques

Recent research (e.g., Durand et al., ICASSP 2023; Cífka et al., 2024) demonstrates that speech-trained models can be adapted for singing through specific strategies:

1. **Acoustic Pre-filtering:**
   Passing isolated vocal stems (from Demucs) rather than raw mixes improves CTC emission sharpness by over 300%.
2. **Temperature-Scaled Posterior Extraction:**
   In singing, because vowels are sustained, the model's confidence across consecutive frames for a single vowel character remains high. Applying temperature scaling $T > 1.0$ to the softmax layer smoothes out overconfident peak spikes and prevents premature state transitions during Viterbi decoding:
   $$\hat{P}(c_t | x) = \frac{\exp(z_{t, c} / T)}{\sum_{j} \exp(z_{t, j} / T)}$$
3. **Blank-Token Regularization:**
   During long sustained notes, CTC models naturally output the `<blank>` token between identical repeated characters or prolonged vowels. The alignment algorithm must treat `<blank>` as a neutral transition state rather than a word boundary.

---

## 5. Architectural Recommendations for the Tamil Pipeline

| Component | Selected Strategy | Rationale |
| :--- | :--- | :--- |
| **Acoustic Backbone** | Meta MMS-Tamil / AI4Bharat IndicConformer (CTC mode) | Deterministic frame emissions, zero autoregressive hallucination, native Tamil phonetic alignment. |
| **Audio Input Stream** | Isolated Vocal Stem (16 kHz, Mono) | Eliminates polyphonic accompaniment interference. |
| **Inference Framework** | Hugging Face `transformers` + PyTorch / ONNX Runtime | High throughput, cross-platform portability, low inference latency. |
| **Alignment Layer** | CTC-Segmentation with Viterbi Trellis Search | Accurately maps ground truth lyrics onto emission matrices despite elongated singing. |

