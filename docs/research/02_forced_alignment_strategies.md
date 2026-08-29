# Research Document 02: Forced Alignment Strategies

## 1. Forced Alignment Overview
**Forced Alignment (FA)** is the process of taking an audio recording of speech or singing and an exact text transcript, and computing the temporal start time ($t_{start}$) and end time ($t_{end}$) for every text segment (phoneme, word, or line).

Unlike unconstrained ASR (which predicts *what* was said), Forced Alignment knows *what* was said with certainty and solves the optimization problem of finding *when* it was uttered:

$$\arg\max_{\pi \in \mathcal{B}^{-1}(Y)} P(\pi | X)$$

where $X$ is the audio frame sequence, $Y$ is the ground-truth text sequence, $\pi$ is the alignment path through the trellis, and $\mathcal{B}$ is the sequence reduction mapping (collapsing repeats and blanks in CTC).

---

## 2. Deep Comparison of Alignment Methodologies

```
                        +----------------------------+
                        |  Forced Alignment Paradigms |
                        +--------------+-------------+
                                       |
          +----------------------------+----------------------------+
          |                            |                            |
          v                            v                            v
+--------------------+       +--------------------+       +--------------------+
| Traditional HMM/GMM|       |  CTC Segmentation  |       | Cross-Modal Latent |
| (e.g. Kaldi / MFA) |       | (Wav2Vec2/MMS/HuBERT|      | Contrastive / DTW  |
+--------------------+       +--------------------+       +--------------------+
| - Requires acoustic|       | - Direct frame     |       | - Joint embedding  |
|   lexicon (G2P)    |       |   emission matrix  |       |   space (audio/text|
| - Brittle on long  |       | - Robust to silence|       | - Tolerant to vocal|
|   singing vowels   |       |   and interludes   |       |   distortions      |
| - Heavy setup      |       | - SOTA for long-form|      | - Slower inference |
+--------------------+       +--------------------+       +--------------------+
```

### A. CTC Segmentation (The Gold Standard for Long-Form Audio)
- **Mechanism:** Introduced by Ludwig Kürzinger et al. (Interspeech 2020). Uses a pre-trained CTC acoustic model to compute frame-level character/phoneme posterior probabilities $\mathbf{M} \in \mathbb{R}^{T \times K}$, where $T$ is the number of audio frames and $K$ is the vocabulary size.
- **Why it Excels in Lyrics Alignment:**
  1. **Interlude Resilience:** Standard Viterbi alignment assumes audio is 100% speech. Long musical preludes/interludes cause standard Viterbi to stretch the first or last words across minutes of silence. CTC Segmentation explicitly models unaligned audio segments, allowing skips over non-vocal sections.
  2. **Linear Memory Scaling:** Uses windowed dynamic programming, preventing $O(T \cdot N)$ memory explosions for 4-minute songs.
  3. **Confidence Scoring:** Outputs a segmentation score per line:
     $$\text{Score}(s) = \frac{1}{|s|} \sum_{t \in s} \log P(\pi_t | x_t)$$
     Lines with low confidence scores can be automatically flagged for review.

### B. Dynamic Time Warping (DTW) & Soft-DTW
- **Mechanism:** Computes pairwise distance matrix between acoustic feature frames and text/phoneme embeddings, then finds the minimum-cost warping path.
- **Pros:** Conceptually simple; does not strictly require CTC blanks.
- **Cons:** Highly sensitive to speed variations in singing; quadratic time/memory complexity without tight sakoe-chiba band constraints.

### C. Montreal Forced Aligner (MFA)
- **Mechanism:** Built on Kaldi; relies on Hidden Markov Models (HMM) and acoustic phonetic models.
- **Evaluation for Tamil Singing:**
  - Requires high-quality pronunciation dictionaries (Lexicon).
  - Struggles heavily with singing vowels where a single vowel is held over 300+ HMM frames (exceeding typical Gaussian Mixture transition probabilities).
  - Slower setup and complex C++ dependencies compared to PyTorch-native CTC models.

### D. Contrastive Learning Alignment (Durand et al., ICASSP 2023)
- **Mechanism:** Maps audio frames and lyrics characters into a shared 512-dimensional embedding space using dual Transformer encoders, trained with InfoNCE loss.
- **Evaluation:** High precision on singing datasets (Jamendo/DALI), but requires training custom cross-modal encoders for Tamil which currently do not exist publicly off-the-shelf.

---

## 3. Granularity Levels: Line-Level vs. Word-Level vs. Phoneme-Level

For our product goals:
- **Phase 1 Target:** **Line-Level Synchronization** (e.g. `[00:14.25] மலரே மௌனமா`).
- **Phase 2 Expansion:** Word-Level Synchronization (`[00:14.25] மலரே <00:15.10> மௌனமா`).
- **Phase 3 Expansion:** Syllable / Phoneme-Level Synchronization for rich Karaoke bouncing-ball animations.

### The Hierarchical Alignment Principle
To achieve rock-solid line-level timestamps, our architecture uses a **bottom-up hierarchical approach**:
1. **Phoneme/Character Level:** The CTC model computes frame probabilities at the grapheme/phoneme level (every 20ms frame).
2. **Word Level:** Trellis backtracking groups characters into words based on whitespace tokens.
3. **Line Level:** Line boundaries are derived from the start time of the first word ($t_{start}^{w_1}$) and the end time of the last word ($t_{end}^{w_n}$) in each line.

```
Line:  [                    மலரே மௌனமா                    ]
Words: [       மலரே       ]             [      மௌனமா       ]
Chars: [ ம ][ ல ][ ரே ]                 [ மௌ ][ ன ][ மா ]
Frames: |---|---|---|---|---|---|---|---|---|---|---|---|---|
Time:   14.20s       15.10s              15.60s      16.80s
```

---

## 4. Singing-Specific Edge Cases & Solutions

### Case 1: Long Musical Interludes & Preludes
- **Problem:** Songs often have 30–60 seconds of flute/violin solos between Pallavi and Charanam.
- **Solution:** Integrate Voice Activity Detection (VAD) to slice the audio into active vocal islands. CTC segmentation aligns text chunks only within vocalized time intervals.

### Case 2: Elongated Final Syllables (*Aakaram*)
- **Problem:** Singer holds the last vowel of a line (e.g., `கண்ணே... ஏ... ஏ...`) for 6 seconds while the background strings play.
- **Solution:** The line start time is locked to the consonant onset; the line end time is bounded by either the decay of vocal energy in the separated stem or the VAD vocal offset.

### Case 3: Chorus and Strophe Repetitions
- **Problem:** In traditional lyrics, the chorus (Pallavi) is written once at the top, but sung 3 times (at the start, middle, and end).
- **Solution:** Lyrics Pre-Parser must detect repeated structure patterns or expand shorthand annotations (e.g., `(2x)` or `[Repeat Chorus]`) before feeding the text sequence to the aligner.

---

## 5. Summary of Selected Alignment Strategy
The core alignment engine will employ **CTC-Segmentation** over **Meta MMS-Tamil / AI4Bharat acoustic models** applied to **Demucs-isolated vocal audio**, followed by **VAD-bounded boundary post-processing**.

