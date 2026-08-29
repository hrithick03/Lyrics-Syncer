import os
import sys
import subprocess

def main(audio_path, lyrics_tamil_path, lyrics_tanglish_path):
    output_dir = os.path.join("data", "separated")
    print("\n--- STEP 1: VOCAL ISOLATION ---")
    print(f"Audio: {audio_path}")
    print("Running Demucs... (This might take a few minutes)")
    
    song_name = os.path.basename(audio_path).rsplit(".", 1)[0]
    expected_vocals_path = os.path.join(output_dir, "htdemucs", song_name, "vocals.wav")
    
    venv_python = os.path.abspath(os.path.join(os.getcwd(), "venv", "Scripts", "python.exe"))
    
    if not os.path.exists(expected_vocals_path):
        cmd_demucs = [
            venv_python,
            "src/isolate_vocals.py",
            audio_path,
            output_dir
        ]
        subprocess.run(cmd_demucs, check=True)
    else:
        print(f"Vocals already separated at {expected_vocals_path}. Skipping demucs.")
        
    print("\n--- STEP 2: FORCED ALIGNMENT ---")
    cmd_align = [
        venv_python,
        "src/align.py",
        expected_vocals_path,
        lyrics_tamil_path,
        lyrics_tanglish_path
    ]
    subprocess.run(cmd_align, check=True)

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python src/main.py <audio_path> <lyrics_tamil_path> <lyrics_tanglish_path>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
