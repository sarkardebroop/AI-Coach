# src/ingest/extract_frames.py
import os, subprocess, shlex

def extract_frames(video_path, out_dir, fps=2):
    """
    Extract frames using ffmpeg at `fps` frames per second into out_dir.
    """
    os.makedirs(out_dir, exist_ok=True)
    output_pattern = os.path.join(out_dir, 'frame_%06d.jpg')
    # Ensure output path is quoted for ffmpeg
    cmd = f"ffmpeg -y -i {shlex.quote(video_path)} -vf fps={fps} {shlex.quote(output_pattern)}"
    print("Extracting frames:", cmd)
    subprocess.check_call(shlex.split(cmd))
