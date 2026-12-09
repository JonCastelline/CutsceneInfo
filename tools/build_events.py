import os
import re
from collections import defaultdict

CHRONICLE_PROGRESS_DIR = r"C:\FFXI\addons\chronicle\progress"
OUTPUT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "events.lua",
)

CATEGORY_LABELS = {
    "acp": "A Crystalline Prophecy",
    "abyssea": "Abyssea",
    "adoulin": "Seekers of Adoulin",
    "asa": "A Shantotto Ascension",
    "assault": "Assault",
    "bastok": "Bastok",
    "campaign": "Campaign",
    "coalition": "Coalition",
    "cop": "Chains of Promathia",
    "jeuno": "Jeuno",
    "mkd": "A Moogle Kupo d'Etat",
    "other": "Other",
    "outlands": "Outlands",
    "rov": "Rhapsodies of Vana'diel",
    "sandoria": "San d'Oria",
    "toau": "Treasures of Aht Urhgan",
    "tvr": "The Voracious Resurgence",
    "windurst": "Windurst",
    "wotg": "Wings of the Goddess",
    "zilart": "Rise of the Zilart",
}

TITLE_RE = re.compile(r"""^\s*title\s*=\s*(['"])((?:\\.|(?!\1).)*)\1""", re.MULTILINE)
EVENT_RE = re.compile(
    r"""\{\s*t\s*=\s*'(event|zonein)'\s*,\s*zone\s*=\s*(\d+)\s*,\s*event\s*=\s*(\d+)"""
)


def unescape_lua(s: str) -> str:
    return s.replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")


def escape_lua(s: str) -> str:
    return s.replace("\\", "\\\\").replace("'", "\\'")


def main() -> None:
    # events[zone][event_id] -> list of (kind, category, title)
    events: dict[int, dict[int, list[tuple[str, str, str]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    files_parsed = 0
    files_with_events = 0

    for root_name, kind in (("missions", "Mission"), ("quests", "Quest")):
        base_dir = os.path.join(CHRONICLE_PROGRESS_DIR, root_name)
        for dirpath, _, filenames in os.walk(base_dir):
            rel = os.path.relpath(dirpath, base_dir)
            if rel == ".":
                continue
            cat_key = rel.split(os.sep)[0]
            category = CATEGORY_LABELS.get(cat_key, cat_key)

            for fname in sorted(filenames):
                if not fname.endswith(".lua"):
                    continue
                files_parsed += 1
                fpath = os.path.join(dirpath, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    text = f.read()

                title_m = TITLE_RE.search(text)
                if not title_m:
                    continue
                title = unescape_lua(title_m.group(2))

                matches = EVENT_RE.findall(text)
                if not matches:
                    continue
                files_with_events += 1

                entry = (kind, category, title)
                for _, zone_str, event_str in matches:
                    zone_id = int(zone_str)
                    event_id = int(event_str)
                    bucket = events[zone_id][event_id]
                    if entry not in bucket:
                        bucket.append(entry)

    total_pairs = sum(len(ev_map) for ev_map in events.values())
    collisions = sum(
        1
        for ev_map in events.values()
        for entries in ev_map.values()
        if len(entries) > 1
    )

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as out:
        out.write("-- Auto-generated from C:\\FFXI\\addons\\chronicle\\progress\n")
        out.write(
            f"-- Files parsed: {files_parsed} | With events: {files_with_events} | "
            f"(zone, event) pairs: {total_pairs} | Shared/collisions: {collisions}\n"
        )
        out.write("return {\n")
        for zone_id in sorted(events):
            out.write(f"    [{zone_id}] = {{\n")
            for event_id in sorted(events[zone_id]):
                entries = events[zone_id][event_id]
                parts = []
                for kind, category, title in entries:
                    parts.append(
                        f"{{type='{escape_lua(kind)}', line='{escape_lua(category)}', title='{escape_lua(title)}'}}"
                    )
                out.write(f"        [{event_id}] = {{{', '.join(parts)}}},\n")
            out.write("    },\n")
        out.write("}\n")

    print(
        f"Generated {OUTPUT_PATH}\n"
        f"Files parsed: {files_parsed}, with events: {files_with_events}, "
        f"unique (zone, event) pairs: {total_pairs}, collisions: {collisions}"
    )


if __name__ == "__main__":
    main()
