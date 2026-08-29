import subprocess
import sys
import os
import torch

def isolate_vocals(audio_path, output_dir):
    print(f"Starting Demucs separation for: {audio_path}")
    print("This will extract the vocal stem to improve alignment accuracy.")
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Hardware Acceleration for Demucs: {device.upper()}")
    
    # Run Demucs using the 2-stem model (vocals + accompaniment)
    venv_python = os.path.abspath(os.path.join(os.getcwd(), "venv", "Scripts", "python.exe"))
    cmd = [
        venv_python,
        "-m", "demucs",
        "--two-stems=vocals",
        "-n", "htdemucs",
        "-d", device,
        "-o", output_dir,
        audio_path
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Demucs processing completed successfully!")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("Error running Demucs:")
        print(e.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python isolate_vocals.py <audio_path> <output_dir>")
        sys.exit(1)
        
    isolate_vocals(sys.argv[1], sys.argv[2])
