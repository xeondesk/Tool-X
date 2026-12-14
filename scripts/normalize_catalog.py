#!/usr/bin/env python3
"""
normalize_catalog.py
Normalizes core/data.json categories to match core/cat.json keys and merges
enriched fields from core/data_enhanced.json back into data.json.

- Lowercases, strips, and deduplicates category values.
- Maps spaced/title-case variants to the canonical cat.json key.
- Adds genuinely-distinct categories (not in cat.json) to cat.json so no tool
  is orphaned from category browsing.
- Merges stars/forks/license/archived from data_enhanced.json into data.json.
"""
import json
import os

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "core"))
DATA_FILE = os.path.join(BASE, "data.json")
CAT_FILE = os.path.join(BASE, "cat.json")
ENHANCED_FILE = os.path.join(BASE, "data_enhanced.json")

# Canonical target keys = cat.json keys.
# Maps every observed variant -> canonical cat.json key.
CATEGORY_MAP = {
    # Title-case / spaced variants
    "exploitation tools": "exploitation_tools",
    "forensics tools": "forensics_tools",
    "ip-tracking tools": "ip_tracking",
    "information gathering": "information_gathering",
    "maintaining access": "maintaining_access",
    "password attacks": "password_attack",
    "sniffing & spoofing": "sniffing_spoofing",
    "sniffing_and_spoofing": "sniffing_spoofing",
    "termux os": "termux_os",
    "vulnerability scanner": "vulnerability_scanner",
    "web hacking": "web_hacking",
    "wireless testing": "wireless_testing",
    # Already-canonical snake_case (kept for explicitness)
    "exploitation_tools": "exploitation_tools",
    "forensics_tools": "forensics_tools",
    "information_gathering": "information_gathering",
    "ip_tracking": "ip_tracking",
    "maintaining_access": "maintaining_access",
    "password_attack": "password_attack",
    "programming_language": "programming_language",
    "sniffing_spoofing": "sniffing_spoofing",
    "stress_testing": "stress_testing",
    "termux_os": "termux_os",
    "vulnerability_scanner": "vulnerability_scanner",
    "web_hacking": "web_hacking",
    "web_server": "web_server",
    "wireless_testing": "wireless_testing",
    "ddos": "ddos",
    # Multi-label / near-equivalents
    "ddos_stress_testing": ["ddos", "stress_testing"],
    "scanner": "vulnerability_scanner",
    "scanning": "network_scanning",
    "security": "security",
    "web_application_security": "web_hacking",
    # Genuinely distinct categories -> added to cat.json below
    "mobile_security": "mobile_security",
    "network_scanning": "network_scanning",
    "package": "package",
    "post_exploitation": "post_exploitation",
    "privacy_anonymization": "privacy_anonymization",
    "remote_access": "remote_access",
    "social_engineering": "social_engineering",
}

# New categories to add to cat.json (key -> display label).
NEW_CATEGORIES = {
    "security": "Security",
    "mobile_security": "Mobile Security",
    "network_scanning": "Network Scanning",
    "package": "Package",
    "post_exploitation": "Post Exploitation",
    "privacy_anonymization": "Privacy & Anonymization",
    "remote_access": "Remote Access",
    "social_engineering": "Social Engineering",
}

UNCATEGORIZED = "uncategorized"


def normalize_cats(raw):
    """Return a deduplicated list of canonical category keys."""
    if not raw:
        return [UNCATEGORIZED]
    if isinstance(raw, str):
        raw = [raw]
    out = []
    for c in raw:
        if c is None:
            continue
        c = str(c).strip().lower()
        if not c:
            continue
        mapped = CATEGORY_MAP.get(c, c)
        if isinstance(mapped, list):
            out.extend(mapped)
        else:
            out.append(mapped)
    # dedupe preserving order
    seen = set()
    result = []
    for c in out:
        if c not in seen:
            seen.add(c)
            result.append(c)
    return result or [UNCATEGORIZED]


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    with open(CAT_FILE, "r", encoding="utf-8") as f:
        cat = json.load(f)

    # Add new categories to cat.json
    added = []
    for key, label in NEW_CATEGORIES.items():
        if key not in cat:
            cat[key] = label
            added.append(key)

    # Normalize categories in data.json
    for key, item in data.items():
        item["category"] = normalize_cats(item.get("category"))

    # Merge enriched fields from data_enhanced.json
    merged = 0
    if os.path.exists(ENHANCED_FILE):
        with open(ENHANCED_FILE, "r", encoding="utf-8") as f:
            enhanced = json.load(f)
        for key, item in data.items():
            src = enhanced.get(key, {})
            for field in ("stars", "forks", "license", "archived", "latest_version"):
                if field in src and src[field] is not None:
                    item[field] = src[field]
                    merged += 1

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")

    with open(CAT_FILE, "w", encoding="utf-8") as f:
        json.dump(cat, f, indent=2)
        f.write("\n")

    # Report
    all_cats = set()
    for item in data.values():
        all_cats.update(item["category"])
    print(f"[OK] Normalized {len(data)} tools")
    print(f"[OK] Added {len(added)} categories to cat.json: {added}")
    print(f"[OK] Merged {merged} enriched fields into data.json")
    print(f"[OK] Total distinct categories: {len(all_cats)} -> {sorted(all_cats)}")


if __name__ == "__main__":
    main()
