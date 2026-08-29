# Research Document 04: Tamil NLP, Phonetics & Singing Nuances

## 1. Tamil Script & Unicode Architecture

Tamil is an **abugida (alphasyllabary)** script where each written unit consists of a base consonant with an inherent vowel ($a$), which can be modified by diacritics to represent other vowels or silenced with a *pulli* (virama).

### Unicode Range & Block Anatomy
- **Unicode Block:** `U+0B80` to `U+0BFF`
- **Character Classes:**
  1. **Independent Vowels (உயிர் எழுத்துக்கள் - 12):** `அ`, `ஆ`, `இ`, `ஈ`, `உ`, `ஊ`, `எ`, `ஏ`, `ஐ`, `ஒ`, `ஓ`, `ஔ` (`U+0B85` – `U+0B94`)
  2. **Pure Consonants (மெய் எழுத்துக்கள் - 18):** `க்`, `ங்`, `ச்`, `ஞ்`, `ட்`, `ண்`, `த்`, `ந்`, `ப்`, `ம்`, `ய்`, `ர்`, `ல்`, `வ்`, `ழ்`, `ள்`, `ற்`, `ன்` (Consonant + Pulli `U+0BCD`)
  3. **Compound Syllables (உயிர்மெய் எழுத்துக்கள் - 216):** e.g., `க` (ka), `கா` (kaa), `கி` (ki), `கீ` (kee), `கு` (ku), `கூ` (koo), etc.
  4. **Special / Ayutha Ezhuthu (ஆய்த எழுத்து - 1):** `ஃ` (`U+0B83`)
  5. **Grantha Consonants (கிரந்த எழுத்துக்கள் - 6):** `ஜ` (ja), `ஷ` (sha), `ஸ` (sa), `ஹ` (ha), `க்ஷ` (ksha), `ஸ்ரீ` (sri)

### Unicode Normalization Critical Requirement
In raw Tamil text scraped from web sources, compound characters are frequently stored in non-standard sequence combinations:
- e.g., `கொ` (two codepoints: `U+0B95` + `U+0BCA`) vs `க` + `ெ` + `ா` (three codepoints: `U+0B95` + `U+0BC6` + `U+0BBE`).
- **Standard Rule:** All incoming Tamil text must undergo **Unicode Normalization Form C (NFC)** via `unicodedata.normalize('NFC', text)` prior to tokenization.

---

## 2. Tamil Phonetics & Grapheme-to-Phoneme (G2P)

Unlike languages like Hindi or English, traditional Tamil orthography uses a single grapheme for both voiceless and voiced consonants. The actual spoken and sung sound is governed by deterministic allophonic rules:

| Grapheme | Word-Initial / Doubled | Intervocalic (Between Vowels) | Post-Nasal (After Nasal) |
| :--- | :--- | :--- | :--- |
| **க** | $[k]$ (e.g., கண் $\to$ `[kʌɳ]`) | $[x]$ or $[ɣ]$ (e.g., பகல் $\to$ `[pʌɣʌl]`) | $[g]$ (e.g., தங்கம் $\to$ `[t̪ʌŋgʌm]`) |
| **ச** | $[s]$ or $[tʃ]$ (e.g., சொல் $\to$ `[sol]`) | $[s]$ or $[z]$ (e.g., பேச $\to$ `[peːsʌ]`) | $[dʒ]$ (e.g., நெஞ்சம் $\to$ `[nendʒʌm]`) |
| **ட** | Rarely initial; doubled $[ʈː]$ (பட்டம்) | $[ɽ]$ or $[ɖ]$ (e.g., படம் $\to$ `[pʌɖʌm]`) | $[ɖ]$ (e.g., வண்டு $\to$ `[vʌɳɖɯ]`) |
| **த** | $[t̪]$ (e.g., தமிழ் $\to$ `[t̪ʌmɨɻ]`) | $[ð]$ or $[d̪]$ (e.g., காதல் $\to$ `[kaːðʌl]`) | $[d̪]$ (e.g., அந்த $\to$ `[ʌnd̪ʌ]`) |
| **ப** | $[p]$ (e.g., பாட்டு $\to$ `[paːʈːɯ]`) | $[b]$ or $[β]$ (e.g., படம் $\to$ `[pʌβʌm]`) | $[b]$ (e.g., கம்பு $\to$ `[kʌmbɯ]`) |

### G2P Pipeline Strategy
When acoustic models (e.g., Meta MMS or IndicConformer) operate on phonemic representations (IPA), converting Tamil text through a phonetic mapping layer (using `epitran` for `tam-Taml` or custom rule-based G2P built on `open-tamil`) dramatically boosts CTC alignment precision.

---

## 3. Colloquial vs. Literary Tamil in Song Lyrics

Song lyric websites and databases often publish lyrics in **formal/literary Tamil (செந்தமிழ்)**, whereas playback singers frequently articulate in **spoken/colloquial Tamil (கொடுந்தமிழ்)**:

| Literary Written Form | Colloquial Spoken/Sung Form | Romanized Tanglish | Phonetic Impact |
| :--- | :--- | :--- | :--- |
| **வருகிறேன்** | வர்றேன் / வாறேன் | varren | 4 syllables reduced to 2 |
| **போகிறேன்** | போறேன் | poren | 4 syllables reduced to 2 |
| **இருக்கிறேன்** | இருக்கேன் | irukken | Suffix contraction |
| **சொல்கிறார்** | சொல்றாரு | solraaru | Suffix replacement |
| **உன்னுடைய** | உன்னோட | unnoda | Genitive case shift |
| **என்னை** | என்ன | enna | Vowel reduction |

### Handling Contractions in Alignment:
1. **Fuzzy Trellis Expansion:** Allow optional phonetic paths for known colloquial contractions.
2. **Text Normalization Pre-pass:** Offer automated colloquial mapping rules before generating the CTC alignment string.

---

## 4. Singing Nuances Specific to Tamil Music

### A. Melisma, Aalap & *Aakaram* (Prolonged Vowels)
In Carnatic-influenced and contemporary Tamil cinema songs (Ilaiyaraaja, A.R. Rahman, Harris Jayaraj, Anirudh), singers extend vowels over complex melodic runs (*gamakas* and *sangathis*):
- Text: `கண்ணே` (kan-ne)
- Sung: `கண்... ணே... ஏ... ஏ... ஏ... (melodic contour)`
- **Alignment Implication:** Consonant onset (`k`, `n`) happens at $t_0$, but vowel emission persists for multiple seconds. The aligner must associate the full sustained energy window with that syllable.

### B. Vocables & Non-lexical Chants
Tamil songs frequently incorporate rhythmic vocables:
- Examples: `தன்னனானே`, `தந்தானே`, `லாலாலா`, `ஹேய்`, `ஹோய்`, `டண்டணக்கா`.
- **Handling:** If vocables are in the user's lyrics text, align normally. If vocables are singer improvisations omitted from the text, the CTC segmentation algorithm skips them gracefully.

---

## 5. Tanglish & Code-Switching (English in Tamil Songs)

Modern Tamil songs (e.g., "Why This Kolaveri Di", "Rowdy Baby", "Arabic Kuthu", "Hukum") heavily feature English words, Latinized spelling, or multilingual phrases.

```
Example Mixed Lyric:
"Rowdy baby unna paatha shock aaguren,
Don'u Don'u Don'u naan unakku mattum King'u!"
```

### The Dual-Script Strategy:
1. **Script Detection:** Detect whether input is Tamil Unicode (`\u0B80-\u0BFF`), Latin (Tanglish), or mixed.
2. **Transliteration Layer:** 
   - Convert Tanglish to standardized Tamil Unicode using phonetic transliteration dictionaries.
   - For pure English loan words (e.g., `baby`, `shock`, `King`), use CMUDict or English G2P to map to standard IPA phonemes.
3. **Unified Phonetic Sequence:** Align both Tamil and English tokens in a single shared phonetic space.

