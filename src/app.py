import gradio as gr
import subprocess
import os
import shutil
import sys
from transliterate import transliterate_tanglish_to_tamil

def sync_lyrics(audio_file, tanglish_text):
    if not audio_file or not tanglish_text:
        return "Please provide both the audio file and Tanglish lyrics.", None

    print("Auto-transliterating Tanglish to Tamil...")
    tamil_text = transliterate_tanglish_to_tamil(tanglish_text)
    
    # Save inputs to data directory
    os.makedirs("data", exist_ok=True)
    audio_path = os.path.join("data", "upload_song.mp3") 
    shutil.copy(audio_file, audio_path)
    
    with open("data/upload_tanglish.txt", "w", encoding="utf-8") as f:
        f.write(tanglish_text.strip())
        
    with open("data/upload_tamil.txt", "w", encoding="utf-8") as f:
        f.write(tamil_text.strip())

    # Run the main pipeline (Demucs -> Meta MMS -> LRC)
    lrc_path = "data/synced_lyrics.lrc"
    if os.path.exists(lrc_path):
        os.remove(lrc_path)

    venv_python = os.path.abspath(os.path.join(os.getcwd(), "venv", "Scripts", "python.exe"))
    cmd = [venv_python, "src/main.py", audio_path, "data/upload_tamil.txt", "data/upload_tanglish.txt"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            return f"Error occurred during processing:\n\n{result.stderr}\n\n{result.stdout}", None
    except Exception as e:
        return f"An exception occurred:\n{str(e)}", None

    if os.path.exists(lrc_path):
        with open(lrc_path, "r", encoding="utf-8") as f:
            lrc_content = f.read()
        return lrc_content, lrc_path
    else:
        return "Failed to generate LRC. The pipeline did not output the expected file.", None

# Create the Gradio interface
with gr.Blocks(title="Tamil Lyrics Sync Engine") as app:
    gr.Markdown("# 🎵 Tamil Lyrics Synchronization Engine")
    gr.Markdown("Upload a song and its Tanglish lyrics. The engine will automatically transliterate, isolate vocals via GPU, and generate a synchronized `.lrc` file.")
    
    with gr.Row():
        with gr.Column(scale=1):
            audio_input = gr.Audio(type="filepath", label="Upload Song (MP3/WAV)")
            tanglish_input = gr.Textbox(lines=15, label="Lyrics (Tanglish)")
            btn = gr.Button("Synchronize Lyrics", variant="primary")
            
        with gr.Column(scale=1):
            lrc_output_text = gr.Textbox(lines=20, label="Synchronized LRC Output")
            lrc_output_file = gr.File(label="Download .lrc File")
            
    btn.click(
        fn=sync_lyrics, 
        inputs=[audio_input, tanglish_input], 
        outputs=[lrc_output_text, lrc_output_file]
    )

if __name__ == "__main__":
    print("Launching Web App UI...")
    # Leaving parameters empty allows Gradio to automatically find an open port (7860, 7861, etc.)
    app.launch()
