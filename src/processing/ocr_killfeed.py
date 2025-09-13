# src/processing/ocr_killfeed.py
import os, cv2, pytesseract, json
import re
from pathlib import Path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def read_killfeed_from_frame(img, crop):
    x1,y1,x2,y2 = crop
    h, w = img.shape[:2]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w-1, x2), min(h-1, y2)
    crop_img = img[y1:y2, x1:x2]
    gray = cv2.cvtColor(crop_img, cv2.COLOR_BGR2GRAY)
    blur = cv2.medianBlur(gray, 3)
    th = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    text = pytesseract.image_to_string(th, config='--psm 6')
    return text

def aggregate_similar(events):
    if not events:
        return events
    out = []
    prev = None
    for e in events:
        if prev and prev['actor'] == e.get('actor') and prev['target'] == e.get('target') and abs(e['time'] - prev['time']) < 1.0:
            continue
        out.append(e)
        prev = e
    return out

def ocr_frames_to_events(frames_dir, out_json_path, fps=2, killfeed_crop=(820,620,1279,700)):
    frames = sorted([f for f in os.listdir(frames_dir) if f.lower().endswith(".jpg")])
    events = []
    for idx, fname in enumerate(frames):
        img_path = os.path.join(frames_dir, fname)
        img = cv2.imread(img_path)
        if img is None:
            continue
        text = read_killfeed_from_frame(img, killfeed_crop)
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        for line in lines:
            m = re.search(r"([A-Za-z0-9_.\-\[\]]+)\s+(?:killed|eliminated|elim|->|▶|x)\s+([A-Za-z0-9_.\-\[\]]+)", line, re.I)
            if m:
                actor = m.group(1)
                target = m.group(2)
                time_sec = idx / fps
                events.append({"type":"kill","time":time_sec,"actor":actor,"target":target,"frame_idx":idx,"raw_line":line})
            else:
                tokens = re.split(r'\s+', line)
                if len(tokens) >= 2:
                    actor = tokens[0]
                    target = tokens[-1]
                    time_sec = idx / fps
                    events.append({"type":"kill","time":time_sec,"actor":actor,"target":target,"frame_idx":idx,"raw_line":line})
    events = aggregate_similar(events)
    Path(os.path.dirname(out_json_path) or ".").mkdir(parents=True, exist_ok=True)
    with open(out_json_path, "w") as f:
        json.dump(events, f, indent=2)
    print(f"Wrote {len(events)} events to {out_json_path}")
    return events
