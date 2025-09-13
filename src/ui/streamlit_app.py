# src/ui/streamlit_app.py
# --- AUTOMATIC ADD: ensure project root appears on python path so "from src..." imports work ---
import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
# --- end auto add ---

import traceback
from pathlib import Path
import streamlit as st
import time
import json

# Try YAML first, fallback to JSON or defaults
def load_config(path: str = "config.yaml"):
    cfg = {}
    try:
        import yaml
        with open(path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
    except Exception:
        # YAML not available or failed — try JSON config
        try:
            with open("config.json", "r", encoding="utf-8") as f:
                cfg = json.load(f) or {}
        except Exception:
            cfg = {}
    # Provide defaults for required keys
    defaults = {
        "fps": 2,
        "standardize_width": 1280,
        "standardize_height": 720,
        "standardize_fps": 30,
        "killfeed_crop": [820, 620, 1279, 700],
        "minimap_crop": [20, 500, 220, 720],
        "player_name": "MY_PLAYER",
        "frames_dir": "data/frames",
        "raw_dir": "data/raw",
        "events_dir": "events",
        "reports_dir": "reports",
        "ffmpeg_path": None,  # optionally set to full path to ffmpeg.exe
    }
    # merge defaults
    for k, v in defaults.items():
        cfg.setdefault(k, v)
    return cfg

# Local imports from project src (should work because we ensured ROOT on sys.path)
from src.ingest.ffmpeg_utils import standardize_video
from src.ingest.extract_frames import extract_frames
from src.processing.ocr_killfeed import ocr_frames_to_events
from src.processing.heatmap import make_heatmap_from_positions
from src.ui.generate_report import generate_report
from src.processing.summary import generate_summary

# Utility functions
def ensure_dirs(cfg):
    Path(cfg["raw_dir"]).mkdir(parents=True, exist_ok=True)
    Path(cfg["frames_dir"]).mkdir(parents=True, exist_ok=True)
    Path(cfg["events_dir"]).mkdir(parents=True, exist_ok=True)
    Path(cfg["reports_dir"]).mkdir(parents=True, exist_ok=True)

def human_ts():
    return str(int(time.time()))

# Streamlit UI
st.set_page_config(page_title="Esports AI Coach — MVP", layout="wide")
st.title("Esports AI Coach — MVP")

st.markdown(
    "Upload a match video (small clips recommended for testing). "
    "The app will standardize, extract frames, run OCR on killfeed, build a heatmap (if positions CSV present), and generate an HTML coaching report."
)

cfg = load_config("config.yaml")
ensure_dirs(cfg)

uploaded = st.file_uploader("Upload match (mp4, mkv, avi)", type=["mp4", "mkv", "avi"])
process_button = st.button("Process latest upload")

# Helpful debug / config view (collapsible)
with st.expander("Configuration / Debug"):
    st.json({
        "python_executable": sys.executable,
        "project_root": ROOT,
        "ffmpeg_path_config": cfg.get("ffmpeg_path"),
        "killfeed_crop": cfg.get("killfeed_crop"),
        "frames_dir": cfg.get("frames_dir"),
        "raw_dir": cfg.get("raw_dir"),
        "events_dir": cfg.get("events_dir"),
        "reports_dir": cfg.get("reports_dir"),
    })

def run_pipeline(local_path: Path, cfg):
    ts = human_ts()
    raw_dir = Path(cfg.get("raw_dir", "data/raw"))
    frames_base = Path(cfg.get("frames_dir", "data/frames")) / ts
    events_dir = Path(cfg.get("events_dir", "events"))
    reports_dir = Path(cfg.get("reports_dir", "reports"))

    report_html_path = reports_dir / f"report_{ts}.html"
    heatmap_path = reports_dir / f"heatmap_{ts}.png"
    events_json_path = events_dir / f"events_{ts}.json"

    stages = [
        "standardize",
        "extract_frames",
        "ocr_events",
        "heatmap",
        "summary_report",
    ]
    progress = st.progress(0)
    status = st.empty()
    try:
        # 1) Standardize
        status.text("Standardizing video...")
        progress.progress(5)
        std_path = raw_dir / f"{ts}_std.mp4"
        standardize_video(
            str(local_path),
            str(std_path),
            width=cfg.get("standardize_width", 1280),
            height=cfg.get("standardize_height", 720),
            fps=cfg.get("standardize_fps", 30),
            ffmpeg_path=cfg.get("ffmpeg_path"),
        )
        progress.progress(20)
        status.text("Standardization complete.")

        # 2) Extract frames
        status.text("Extracting frames...")
        extract_frames(str(std_path), str(frames_base), fps=cfg.get("fps", 2))
        progress.progress(40)
        status.text("Frames extracted.")

        # 3) OCR -> events
        status.text("Running killfeed OCR and parsing events...")
        killfeed_crop = tuple(cfg.get("killfeed_crop", [820, 620, 1279, 700]))
        events = ocr_frames_to_events(str(frames_base), str(events_json_path), fps=cfg.get("fps", 2), killfeed_crop=killfeed_crop)
        progress.progress(60)
        status.text(f"OCR complete — {len(events)} events detected.")

        # 4) Heatmap (best-effort)
        status.text("Generating heatmap (if positions CSV exists)...")
        positions_csv = reports_dir / f"{ts}_positions.csv"
        make_heatmap_from_positions(str(positions_csv), out_path=str(heatmap_path))
        progress.progress(75)
        status.text("Heatmap generated.")

        # 5) Summary & report generation
        status.text("Generating summary and HTML report...")
        player_name = cfg.get("player_name", "MY_PLAYER")
        summary = generate_summary(str(events_json_path), player_name=player_name)
        generate_report(str(events_json_path), str(heatmap_path), str(report_html_path), player_name=player_name)
        progress.progress(95)
        status.text("Report generated.")

        # final
        progress.progress(100)
        status.text("Done.")
        return {
            "frames_folder": str(frames_base),
            "events_json": str(events_json_path),
            "heatmap": str(heatmap_path),
            "report_html": str(report_html_path),
            "summary": summary,
        }

    except Exception as e:
        tb = traceback.format_exc()
        st.error("Pipeline error — see details below.")
        st.code(tb)
        raise

# Handle upload immediately (preferred UX)
if uploaded:
    ts = human_ts()
    raw_dir = Path(cfg.get("raw_dir", "data/raw"))
    raw_dir.mkdir(parents=True, exist_ok=True)
    local_path = raw_dir / f"{ts}_{uploaded.name}"
    with open(local_path, "wb") as f:
        f.write(uploaded.getbuffer())
    st.success(f"Saved upload to {local_path}")
    st.info("Click the 'Process latest upload' button to run the pipeline.")
    st.video(str(local_path))

# If user clicks process, find the latest file in raw_dir and run pipeline
if process_button:
    raw_dir = Path(cfg.get("raw_dir", "data/raw"))
    uploads = list(raw_dir.glob("*"))
    if not uploads:
        st.warning("No uploaded files found in raw_dir. Upload a file first.")
    else:
        latest = sorted(uploads, key=lambda p: p.stat().st_mtime, reverse=True)[0]
        st.info(f"Processing latest upload: {latest.name}")
        try:
            result = run_pipeline(latest, cfg)
            st.success("Pipeline finished successfully.")
            st.markdown("### Report preview")
            html_path = result["report_html"]
            try:
                html = Path(html_path).read_text(encoding="utf-8")
                st.components.v1.html(html, height=700, scrolling=True)
            except Exception:
                st.write(f"Report saved to: {html_path}")
            with open(html_path, "rb") as fh:
                st.download_button("Download report (HTML)", fh, file_name=Path(html_path).name, mime="text/html")
        except Exception as e:
            st.error("Processing failed. Check the traceback above for details.")

# Footer / quick tips
st.markdown("---")
st.markdown(
    "Tips: if OCR returns no events, open one extracted frame (data/frames/<ts>/frame_*.jpg), "
    "locate the killfeed region and update `killfeed_crop` in `config.yaml` (x1,y1,x2,y2). "
    "If ffmpeg is not found, set `ffmpeg_path` in config.yaml to the full `C:\\ffmpeg\\bin\\ffmpeg.exe` path."
)
