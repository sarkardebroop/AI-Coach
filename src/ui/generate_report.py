# src/ui/generate_report.py
import os, json
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

def generate_report(events_json_path, heatmap_path, out_html_path, player_name="MY_PLAYER"):
    with open(events_json_path) as f:
        events = json.load(f)
    metadata = {"player_name": player_name, "match_id": Path(events_json_path).stem}
    from src.processing.summary import map_rules_to_tips, compute_basic_stats
    computed = compute_basic_stats(events, player_name=player_name)
    tips = map_rules_to_tips(computed, events, player_name=player_name)

    env = Environment(loader=FileSystemLoader('templates'))
    tpl = env.get_template('report_template.html')
    html = tpl.render(metadata=metadata, stats=computed, tips=tips, heatmap_path=heatmap_path, events=events)
    os.makedirs(os.path.dirname(out_html_path) or ".", exist_ok=True)
    with open(out_html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("Wrote report to", out_html_path)
    return out_html_path
