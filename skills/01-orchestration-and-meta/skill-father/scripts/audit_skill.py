"""Mechanical skill checks. Usage: python -I audit_skill.py <skill-dir-or-SKILL.md> [...]
Prints one block per skill: FAIL (breaks the standard), WARN (probably wrong). Exit 1 if any FAIL."""
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
WHEN_RE = re.compile(r"\buse (this )?(when|for|if)\b|\bwhen (the user|you|asked)\b|\btrigger", re.I)
LINK_RE = re.compile(r"`([\w./-]+\.(?:md|py|sh|json|txt))`|\]\(((?!http|#)[^)\s]+)\)")


def front(lines):
    if not lines or lines[0].strip() != "---":
        return None, 0
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            data, key = {}, None
            for ln in lines[1:i]:
                m = re.match(r"^([\w-]+):\s*(.*)$", ln)
                if m:
                    key = m.group(1)
                    val = m.group(2).strip().strip("\"'")
                    data[key] = "" if val in (">", "|", ">-", "|-") else val
                elif key and ln.strip():
                    data[key] = (data[key] + " " + ln.strip()).strip()
            return data, i + 1
    return None, 0


def check(path):
    skill = path / "SKILL.md" if path.is_dir() else path
    out = []
    lines = skill.read_text(encoding="utf-8", errors="replace").splitlines()
    fm, body_at = front(lines)
    if fm is None:
        return skill, ["FAIL no front matter"], len(lines)
    name, desc = fm.get("name", ""), fm.get("description", "")
    if not NAME_RE.match(name) or len(name) > 64:
        out.append(f"FAIL name '{name}' must be lowercase-hyphen, at most 64 chars")
    if name and name != skill.parent.name:
        out.append(f"WARN name '{name}' differs from folder '{skill.parent.name}'")
    if not desc:
        out.append("FAIL no description")
    else:
        if len(desc) > 1024:
            out.append(f"FAIL description {len(desc)} chars (max 1024)")
        if "<" in desc or ">" in desc:
            out.append("FAIL description contains angle brackets")
        if not WHEN_RE.search(desc + " " + fm.get("when_to_use", "")):
            out.append("WARN description has no 'Use when' trigger")
        if re.search(r"\b(I can|I will|you can use)\b", desc, re.I):
            out.append("WARN description not in third person")
    body = lines[body_at:]
    if len(lines) > 500:
        out.append(f"FAIL {len(lines)} lines (max 500)")
    elif len(lines) > 350:
        out.append(f"WARN {len(lines)} lines (target under 200)")
    if len(lines) > 100:
        top = "\n".join(lines[:100]).lower()
        if not re.search(r"contents|map|pick one|checklist|\| need|navigation", top):
            out.append("WARN no navigation block in the first 100 lines")
    if len(re.findall(r"^\s*(?:\d+\.|- \[ \]|Step \d)", "\n".join(body), re.M)) > 3 and "- [ ]" not in "\n".join(body):
        out.append("WARN more than 3 steps but no tick-off checklist")
    if not re.search(r"\b(strict|guided|open)\b", "\n".join(body[:60]), re.I):
        out.append("WARN freedom level (strict/guided/open) not stated near the top")
    for m in LINK_RE.finditer("\n".join(body)):
        target = m.group(1) or m.group(2)
        if "/" not in target and not target.endswith((".md", ".py", ".sh", ".json", ".txt")):
            continue
        if not (skill.parent / target).exists() and not target.startswith(("~", "/")):
            out.append(f"WARN linked file not found: {target}")
    for sub in skill.parent.glob("*.md"):
        if sub.name == "SKILL.md":
            continue
        sl = sub.read_text(encoding="utf-8", errors="replace").splitlines()
        if len(sl) > 100 and not re.search(r"contents", "\n".join(sl[:12]), re.I):
            out.append(f"WARN {sub.name} ({len(sl)} lines) has no contents line")
        if len(sl) > 500:
            out.append(f"FAIL {sub.name} {len(sl)} lines")
    return skill, out, len(lines)


def main(argv):
    bad = 0
    for a in argv:
        p = Path(a)
        if p.is_dir() and not (p / "SKILL.md").exists():
            continue
        skill, issues, n = check(p)
        status = "FAIL" if any(i.startswith("FAIL") for i in issues) else ("WARN" if issues else "OK")
        bad += status == "FAIL"
        print(f"[{status}] {skill.parent.name} ({n} lines)")
        for i in issues:
            print("   ", i)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
