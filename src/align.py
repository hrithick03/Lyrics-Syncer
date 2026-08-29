import os
import sys
import torch
import torchaudio
import soundfile as sf
import numpy as np
from transformers import Wav2Vec2ForCTC, AutoProcessor

def align_lyrics(vocal_audio_path, tamil_lyrics_path, tanglish_lyrics_path):
    print(f"Loading acoustic model: facebook/mms-1b-all")
    
    # Limit PyTorch CPU threads to prevent 100% CPU lockup
    torch.set_num_threads(4)
    
    # Load processor and model
    processor = AutoProcessor.from_pretrained("facebook/mms-1b-all", target_lang="tam")
    model = Wav2Vec2ForCTC.from_pretrained("facebook/mms-1b-all", target_lang="tam")
    model.eval()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Hardware Acceleration for MMS Alignment: {device.type.upper()}")
    model.to(device)

    print(f"Loading vocal audio: {vocal_audio_path}")
    data, sample_rate = sf.read(vocal_audio_path)
    if data.ndim == 1:
        data = data[np.newaxis, :]
    else:
        data = data.T
    waveform = torch.from_numpy(data).float()
    
    if sample_rate != 16000:
        waveform = torchaudio.functional.resample(waveform, orig_freq=sample_rate, new_freq=16000)
        sample_rate = 16000

    if waveform.shape[0] > 1:
        waveform = torch.mean(waveform, dim=0, keepdim=True)
        
    print("Reading lyrics...")
    with open(tamil_lyrics_path, 'r', encoding='utf-8') as f:
        lines_tamil = [line.strip() for line in f.readlines() if line.strip()]
        
    with open(tanglish_lyrics_path, 'r', encoding='utf-8') as f:
        lines_tanglish = [line.strip() for line in f.readlines() if line.strip()]

    # To align, we combine the lines into a single transcript
    full_transcript = " ".join(lines_tamil)
    
    inputs_text = processor(text=full_transcript, return_tensors="pt")
    targets = inputs_text.input_ids.to(device)
    
    print("Extracting acoustic frame emissions (this may take a minute on CPU)...")
    with torch.no_grad():
        audio_input = waveform.squeeze(0).numpy()
        inputs = processor(audio_input, sampling_rate=16000, return_tensors="pt")
        inputs = {k: v.to(device) for k, v in inputs.items()}
        logits = model(**inputs).logits
        
        emissions = torch.log_softmax(logits, dim=-1)

    print("Running Native PyTorch Forced Alignment...")
    input_lengths = torch.tensor([emissions.shape[1]], dtype=torch.int32, device=device)
    target_lengths = torch.tensor([targets.shape[1]], dtype=torch.int32, device=device)
    
    blank_id = processor.tokenizer.pad_token_id

    alignments, scores = torchaudio.functional.forced_align(
        emissions, targets, input_lengths, target_lengths, blank=blank_id
    )

    token_spans = torchaudio.functional.merge_tokens(alignments[0], scores[0])
    frame_duration = 0.02 

    print("Grouping tokens into words...")
    words = []
    current_word = ""
    w_start = None
    w_end = None
    
    for span in token_spans:
        token_str = processor.tokenizer.convert_ids_to_tokens(span.token)
        if token_str == '|':
            if current_word:
                words.append({"word": current_word, "start": w_start, "end": w_end})
                current_word = ""
                w_start = None
        elif token_str not in ['<pad>', '<s>', '</s>']:
            if current_word == "":
                w_start = span.start * frame_duration
            current_word += token_str
            w_end = span.end * frame_duration
            
    if current_word:
        words.append({"word": current_word, "start": w_start, "end": w_end})

    output_lrc = "data/synced_lyrics.lrc"
    print(f"Saving to {output_lrc}...")
    
    w_idx = 0
    with open(output_lrc, "w", encoding="utf-8") as f_out:
        for i, tamil_line in enumerate(lines_tamil):
            tanglish_line = lines_tanglish[i] if i < len(lines_tanglish) else tamil_line
            line_words_count = len(tamil_line.split())
            
            if w_idx >= len(words):
                break
                
            l_start = words[w_idx]["start"]
            end_idx = min(w_idx + line_words_count - 1, len(words) - 1)
            l_end = words[end_idx]["end"]
            
            # Format to LRC: [mm:ss.xx]
            mm = int(l_start // 60)
            ss = int(l_start % 60)
            xx = int((l_start % 1) * 100)
            
            f_out.write(f"[{mm:02d}:{ss:02d}.{xx:02d}] {tanglish_line}\n")
            
            w_idx += line_words_count

    print("Success!")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python align.py <vocal_audio_path> <tamil_lyrics_path> <tanglish_lyrics_path>")
        sys.exit(1)
        
    align_lyrics(sys.argv[1], sys.argv[2], sys.argv[3])
