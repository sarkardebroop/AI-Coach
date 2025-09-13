# # src/ingest/ffmpeg_utils.py
# import subprocess
# import os
# import shutil
# from typing import Optional, List

# def find_ffmpeg(ffmpeg_path: Optional[str] = None) -> Optional[str]:
#     """
#     Return the path to ffmpeg executable.
#     Priority:
#       1) ffmpeg_path argument
#       2) system PATH (shutil.which)
#     """
#     if ffmpeg_path:
#         ff = os.path.expanduser(os.path.expandvars(ffmpeg_path))
#         if os.path.isfile(ff):
#             return ff
#         candidate = os.path.join(ff, "bin", "ffmpeg.exe")
#         if os.path.isfile(candidate):
#             return candidate
#     ff = shutil.which("ffmpeg")
#     if ff:
#         return ff
#     return None

# def standardize_video(in_path: str, out_path: str,
#                       width: int = 1280, height: int = 720, fps: int = 30,
#                       ffmpeg_path: Optional[str] = None) -> None:
#     """
#     Transcode and standardize video to mp4 1280x720 @ fps.
#     Raises RuntimeError with helpful message if ffmpeg is not found.
#     """
#     ffmpeg_exe = find_ffmpeg(ffmpeg_path)
#     if not ffmpeg_exe:
#         raise RuntimeError(
#             "ffmpeg executable not found. Install FFmpeg and ensure it's on PATH, "
#             "or set 'ffmpeg_path' in config.yaml to the ffmpeg.exe full path."
#         )

#     os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

#     args: List[str] = [
#         ffmpeg_exe,
#         "-y",
#         "-i", in_path,
#         "-vf", f"scale={width}:{height}",
#         "-r", str(fps),
#         "-c:v", "libx264",
#         "-preset", "fast",
#         out_path
#     ]

#     proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
#     if proc.returncode != 0:
#         raise RuntimeError(f"ffmpeg failed (rc={proc.returncode}). stderr:\\n{proc.stderr}")
#     return
# src/ingest/ffmpeg_utils.py
import subprocess
import os
import shutil
from typing import Optional, List

def find_ffmpeg(ffmpeg_path: Optional[str] = None) -> Optional[str]:
    """
    Return the path to ffmpeg executable.
    Priority:
      1) ffmpeg_path argument
      2) system PATH (shutil.which)
    """
    if ffmpeg_path:
        ff = os.path.expanduser(os.path.expandvars(ffmpeg_path))
        if os.path.isfile(ff):
            return ff
        candidate = os.path.join(ff, "bin", "ffmpeg.exe")
        if os.path.isfile(candidate):
            return candidate
    ff = shutil.which("ffmpeg")
    if ff:
        return ff
    return None

def standardize_video(in_path: str, out_path: str,
                      width: int = 1280, height: int = 720, fps: int = 30,
                      ffmpeg_path: Optional[str] = None) -> None:
    """
    Transcode and standardize video to mp4 1280x720 @ fps.
    Raises RuntimeError with helpful message if ffmpeg is not found.
    """
    ffmpeg_exe = find_ffmpeg(ffmpeg_path)
    if not ffmpeg_exe:
        raise RuntimeError(
            "ffmpeg executable not found. Install FFmpeg and ensure it's on PATH, "
            "or set 'ffmpeg_path' in config.yaml to the ffmpeg.exe full path."
        )

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    args: List[str] = [
        ffmpeg_exe,
        "-y",
        "-i", in_path,
        "-vf", f"scale={width}:{height}",
        "-r", str(fps),
        "-c:v", "libx264",
        "-preset", "fast",
        out_path
    ]

    proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed (rc={proc.returncode}). stderr:\n{proc.stderr}")
    return
