# Architecture Document 03: Evaluation & Benchmarks

## 1. Quantitative Evaluation Metrics

To rigorously measure and benchmark the performance of the lyrics synchronization engine, we define standardized metrics adapted from the Music Information Retrieval (MIR) literature and the MIREX Lyrics Alignment task.

### A. Line-Level Mean Absolute Error (MAE)
Measures the average temporal deviation (in seconds) between the predicted line start timestamp ($\hat{t}_{i}$) and the human ground-truth timestamp ($t_{i}^*$):

$$\text{MAE} = \frac{1}{N} \sum_{i=1}^N | \hat{t}_{i} - t_{i}^* |$$

### B. Percentage of Correct Onsets within Tolerance ($\text{PCC}_{\tau}$)
The primary metric used by Spotify and commercial streaming platforms. Calculates the percentage of lines whose predicted start time falls within a tolerance window $\tau$:

$$\text{PCC}_{\tau} = \frac{1}{N} \sum_{i=1}^N \mathbb{I}\left( | \hat{t}_{i} - t_{i}^* | \le \tau \right) \times 100\%$$

We evaluate across two key industry thresholds:
- **$\text{PCC}_{200\text{ms}}$ (Strict Karaoke Quality):** Error $\le 0.20$ seconds. Imperceptible to human viewers; smooth karaoke jumping.
- **$\text{PCC}_{500\text{ms}}$ (Streaming UI Quality):** Error $\le 0.50$ seconds. Acceptable for automatic lyrics scrolling on mobile apps.

### C. Line Error Rate (LER)
The percentage of lines that fail catastrophically (deviation $> 1.5$ seconds or completely unaligned):

$$\text{LER} = \frac{N_{\text{errors}}}{N_{\text{total}}} \times 100\%$$

### D. Monotonicity Violation Rate (MVR)
Measures if any predicted line starts before the preceding line ($t_{i+1} < t_{i}$), which indicates severe alignment breakdown. In a healthy system, $\text{MVR} = 0.0\%$.

---

## 2. Tamil Benchmark Dataset Construction Plan (TamilSync-50)

Because no public benchmark exists for Tamil lyrics synchronization, we specify the creation of **TamilSync-50**, a curated evaluation corpus of 50 fully annotated Tamil songs designed to test every acoustic and linguistic stress case:

```
+---------------------------------------------------------------------------------------+
|                          TamilSync-50 Benchmark Composition                           |
+---------------------------------------------------------------------------------------+
| Category 1: Classical & Orchestral (10 Songs)                                         |
| - Ilaiyaraaja, M.S. Viswanathan                                                       |
| - Stress Factors: Complex live orchestration, long Aalap/Aakaram, acoustic strings    |
+---------------------------------------------------------------------------------------+
| Category 2: 90s/2000s Pop & Electronic Fusion (10 Songs)                              |
| - A.R. Rahman, Deva, Vidyasagar                                                       |
| - Stress Factors: Multi-layered synths, high dynamic range, background choral loops   |
+---------------------------------------------------------------------------------------+
| Category 3: Contemporary Melodies (10 Songs)                                          |
| - Harris Jayaraj, Yuvan Shankar Raja, D. Imman                                        |
| - Stress Factors: Vocal processing (auto-tune/reverb), code-mixed English lyrics      |
+---------------------------------------------------------------------------------------+
| Category 4: Fast Kuthu, Gaana & Dance (10 Songs)                                      |
| - Anirudh Ravichander, Santhosh Narayanan                                             |
| - Stress Factors: Heavy 4-on-the-floor beat, syncopated rhythms, fast syllables       |
+---------------------------------------------------------------------------------------+
| Category 5: Tamil Rap & Hip-Hop (10 Songs)                                            |
| - Arivu, Yogi B, ADK, Brodha V                                                        |
| - Stress Factors: High syllabic speed (6-9 syll/sec), heavy slang, rapid transitions  |
+---------------------------------------------------------------------------------------+
```

---

## 3. Ground-Truth Annotation Protocol

1. **Audio Ingestion:** Uncompressed 44.1kHz / 16-bit WAV files.
2. **Text Standardization:** Verified, full-length lyrics with proper verse repetition and stanza breaks.
3. **Annotation Tooling:** Ground truth labeled using Sonic Visualiser / Audacity / Reaper.
4. **Boundary Definition:**
   - **Line Start:** Defined as the initial acoustic consonant burst or vocal attack of the first word in the line.
   - **Line End:** Defined as the point where vocal energy drops into the noise floor or before the subsequent line onset.
5. **Storage Schema:** Stored in standardized JSON format for automated CI/CD regression benchmarking:

```json
{
  "song_id": "TS_001",
  "title": "Malare Mounama",
  "composer": "Vidyasagar",
  "annotator": "expert_verifier_1",
  "lines": [
    {
      "line_id": 1,
      "text": "மலரே மௌனமா மௌனமே வேதமா",
      "start_time": 18.450,
      "end_time": 25.800
    }
  ]
}
```

---

## 4. Target Performance Acceptance Criteria

| Benchmark Metric | Phase 2 (PoC Target) | Phase 3 (Production Target) |
| :--- | :--- | :--- |
| **Line MAE** | $\le 0.45\text{ s}$ | $\le 0.18\text{ s}$ |
| **$\text{PCC}_{500\text{ms}}$** | $\ge 82.0\%$ | $\ge 96.5\%$ |
| **$\text{PCC}_{200\text{ms}}$** | $\ge 60.0\%$ | $\ge 88.0\%$ |
| **Monotonicity Violations** | $0.0\%$ | $0.0\%$ |
| **Inference Speed** | $< 0.25\times$ Real-Time (GPU) | $< 0.10\times$ Real-Time (GPU) |

