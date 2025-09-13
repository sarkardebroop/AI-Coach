# src/processing/summary.py
import json
from collections import Counter

def compute_basic_stats(events, player_name="MY_PLAYER"):
    stats = {}
    kills = [e for e in events if e.get("actor") == player_name]
    deaths = [e for e in events if e.get("target") == player_name]
    stats['kills'] = len(kills)
    stats['deaths'] = len(deaths)
    stats['kda'] = f"{len(kills)} / {len(deaths)} / 0"
    ks = 0
    longest_streak = 0
    last_kill_time = None
    for e in sorted(kills, key=lambda x: x['time']):
        if last_kill_time is None or (e['time'] - last_kill_time) <= 8.0:
            ks += 1
        else:
            ks = 1
        longest_streak = max(longest_streak, ks)
        last_kill_time = e['time']
    stats['longest_kill_streak'] = longest_streak
    killers = Counter([e['actor'] for e in deaths])
    stats['top_killers'] = killers.most_common(3)
    return stats

def map_rules_to_tips(stats, events, player_name="MY_PLAYER"):
    tips = []
    if stats['deaths'] > stats['kills'] + 2:
        tips.append("You died significantly more than you killed — consider improving positioning and trade awareness.")
    if stats['longest_kill_streak'] >= 3:
        tips.append(f"You had a longest kill streak of {stats['longest_kill_streak']} — leverage this aggression more often.")
    if stats['top_killers']:
        top = stats['top_killers'][0]
        tips.append(f"Be careful of {top[0]} — they killed you {top[1]} times.")
    if not tips:
        tips.append("Good match — keep practicing core aim and rotation timings.")
    return tips

def generate_summary(events_json_path, player_name="MY_PLAYER"):
    with open(events_json_path) as f:
        events = json.load(f)
    stats = compute_basic_stats(events, player_name=player_name)
    tips = map_rules_to_tips(stats, events, player_name=player_name)
    return {"stats": stats, "tips": tips, "events": events}
