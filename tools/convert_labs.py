"""Convert the vault lab guides (Obsidian Markdown) into Docusaurus docs for the hub site.

usage: python convert_labs.py <vault Labs folder> <site root>
Writes <site>/labs/<slug>/index.md (+ cheatsheet.md), <site>/labs/index.md and static/downloads/setup-workspace.ps1.
Personal worksheets (notes.md) are not published.
"""
import json, os, re, sys

SRC, SITE = sys.argv[1], sys.argv[2]
OUT = os.path.join(SITE, "labs")
SESSION = "https://ignite.microsoft.com/en-US/sessions/{}"

CALLOUT = {"note": "note", "tip": "tip", "info": "info", "important": "info", "warning": "warning",
           "caution": "warning", "danger": "danger", "example": "note", "question": "info", "abstract": "note",
           "success": "tip", "failure": "danger", "bug": "danger", "quote": "note"}


def slug(folder):
    return folder.lower()


def front(t):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", t, re.S)
    if not m:
        return {}, t
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    return meta, t[m.end():]


def links(t, folders):
    def wiki(m):
        target, label = m.group(1), m.group(2)
        target = target.replace("\\", "")
        lab = label or target
        sm = re.match(r"sessions/([A-Z0-9]+)$", target)
        if sm:
            return f"[{label or sm.group(1)}]({SESSION.format(sm.group(1))})"
        am = re.match(r"assets/([A-Z0-9]+)/slides-text$", target)
        if am:
            return f"[{lab}]({SESSION.format(am.group(1))})"
        lm = re.match(r"(?:Labs/)?(W\d-[^/]+)/(README|cheatsheet|notes)$", target)
        if lm and lm.group(1) in folders:
            page = "" if lm.group(2) in ("README", "notes") else "/cheatsheet"
            return f"[{label or lm.group(1)}](/labs/{slug(lm.group(1))}{page})"
        if target in ("README",):
            return f"[{label or 'the guide'}](./index.md)"
        if target in ("cheatsheet",):
            return f"[{label or 'the cheatsheet'}](./cheatsheet.md)"
        if target in ("notes",):
            return label or "your notes"
        return lab
    t = re.sub(r"\[\[([^\]|]+?)(?:\\?\|([^\]]+))?\]\]", wiki, t)
    t = re.sub(r"\[([^\]]+)\]\(file:///[^)]+\)", r"\1", t)
    t = re.sub(r"\]\((?:\./)?README\.md\)", "](./index.md)", t)
    t = re.sub(r"\]\((?:\./)?cheatsheet\.md\)", "](./cheatsheet.md)", t)
    t = re.sub(r"\[([^\]]+)\]\((?:\./)?notes\.md\)", r"\1", t)
    return t


def callouts(t):
    out, lines, i = [], t.split("\n"), 0
    while i < len(lines):
        m = re.match(r"^>\s*\[!(\w+)\][+-]?\s*(.*)$", lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        kind = CALLOUT.get(m.group(1).lower(), "note")
        title = m.group(2).strip()
        body = []
        i += 1
        while i < len(lines) and lines[i].startswith(">"):
            body.append(re.sub(r"^>\s?", "", lines[i]))
            i += 1
        out.append(f":::{kind}" + (f"[{title}]" if title else ""))
        out.extend(body)
        out.append(":::")
    return "\n".join(out)


def localise(t):
    t = re.sub(r"the vault's Labs folder|the vault `Labs` folder|the vault Labs folder", "the folder where you saved `setup-workspace.ps1`", t)
    t = re.sub(r"From the vault's? `?Labs`? folder", "From the folder where you saved `setup-workspace.ps1`", t)
    t = t.replace("IgniteCapture\\repos", "your reference clone").replace("the IgniteCapture clone", "the reference clone")
    t = t.replace("IgniteCapture clone", "reference clone").replace("capture clone", "reference clone").replace("`IgniteCapture`", "the reference clone")
    t = t.replace("IgniteCapture", "reference clone")
    t = re.sub(r"outside OneDrive", "outside any synced folder (OneDrive, Dropbox)", t)
    t = t.replace("The vault transcript", "The published transcript").replace("the vault transcript", "the published transcript").replace("vault clone", "reference clone")
    return t


def convert(md, folders, title=None, label=None, pos=None, banner=None):
    meta, body = front(md)
    body = re.sub(r"^# .*\n", "", body.lstrip(), count=1)
    body = callouts(links(localise(body), folders))
    fm = ["---", f"title: {json.dumps(title or meta.get('title', ''))}"]
    if label:
        fm.append(f"sidebar_label: {json.dumps(label)}")
    if pos is not None:
        fm.append(f"sidebar_position: {pos}")
    fm.append("---")
    return "\n".join(fm) + "\n\n" + (banner or "") + body


folders = sorted(d for d in os.listdir(SRC) if os.path.isdir(os.path.join(SRC, d)) and re.match(r"W\d-", d))
os.makedirs(OUT, exist_ok=True)
index_rows = []
for n, d in enumerate(folders, start=1):
    readme = open(os.path.join(SRC, d, "README.md"), encoding="utf-8").read()
    meta, _ = front(readme)
    code = meta.get("lab", d.split("-")[1])
    title = meta.get("title", d)
    week = meta.get("week", d[1])
    dest = os.path.join(OUT, slug(d))
    os.makedirs(dest, exist_ok=True)
    repo, sha = meta.get("repo", ""), meta.get("repo_commit", "")
    facts = [f"**Week {week}** in the learning path", f"**Time:** {meta.get('time', '')}", f"**Needs:** {meta.get('needs', '')}"]
    if repo:
        facts.append(f"**Repo:** [{repo.replace('https://github.com/', '')}]({repo}) at commit `{sha[:7]}`")
    banner = ":::info[At a glance]\n" + "  \n".join(facts) + "\n\n[One-page cheatsheet](./cheatsheet.md)\n:::\n\n"
    open(os.path.join(dest, "index.md"), "w", encoding="utf-8").write(
        convert(readme, folders, title=f"{code}: {title}", label="Guide", pos=1, banner=banner))
    cs = os.path.join(SRC, d, "cheatsheet.md")
    if os.path.exists(cs):
        open(os.path.join(dest, "cheatsheet.md"), "w", encoding="utf-8").write(
            convert(open(cs, encoding="utf-8").read(), folders, title=f"{code} cheatsheet", label="Cheatsheet", pos=2))
    json.dump({"label": f"{code}: {title}"[:70], "position": n, "link": {"type": "doc", "id": f"{slug(d)}/index"}},
              open(os.path.join(dest, "_category_.json"), "w", encoding="utf-8"), indent=1)
    index_rows.append((week, code, title, slug(d), meta.get("time", ""), meta.get("needs", "")))

idx = ["---", 'title: "Hands-on labs from Microsoft Ignite 2026"', "sidebar_label: Overview", "sidebar_position: 0", "slug: /", "---", "",
       "Sixteen self-paced lab guides, written for running each Ignite 2026 lab or session demo in **your own Azure subscription**. "
       "Each guide covers concepts, a Mermaid architecture diagram, prerequisites, step-by-step instructions with checkpoints, "
       "go-further exercises, troubleshooting, clean-up, self-check questions and a customer talk track, with citations to the "
       "lab repo (pinned commit), Microsoft Learn and the Ignite session recordings.", "",
       ":::tip[Get working copies]", "Download [`setup-workspace.ps1`](pathname:///downloads/setup-workspace.ps1) and run it in PowerShell 7. "
       "It clones each lab repo into `%USERPROFILE%\\IgniteLabs\\<lab>` at the commit the guide was written against. "
       "Run labs outside synced folders such as OneDrive.", ":::", "",
       ":::warning[Previews change]", "The guides were written on 12–13 Dec 2026 and the labs were not executed while writing them. "
       "Preview features move quickly: check each guide's troubleshooting table, then the repo's issues.", ":::", "",
       "| Week | Lab | Time | Needs |", "|---|---|---|---|"]
for week, code, title, s, time, needs in sorted(index_rows):
    idx.append(f"| {week} | [{code}: {title}](/labs/{s}) | {time} | {needs} |")
open(os.path.join(OUT, "index.md"), "w", encoding="utf-8").write("\n".join(idx) + "\n")

ps = open(os.path.join(SRC, "setup-workspace.ps1"), encoding="utf-8").read()
ps = re.sub(r"# Sources tried in order:.*?\n\$bundles = [^\n]*\n", "", ps, flags=re.S)
ps = re.sub(r"\s*\$src = \$null\n\s*if \(Test-Path \(Join-Path \$archive[^\n]*\n\s*elseif \(Test-Path \(Join-Path \$bundles[^\n]*\n\s*else \{ \$src = (\"[^\"]+\") \}",
            r"\n  $src = \1", ps)
ps = ps.replace("and follow the README.md in the matching vault folder.", "and follow the matching guide on the site.")
os.makedirs(os.path.join(SITE, "static", "downloads"), exist_ok=True)
open(os.path.join(SITE, "static", "downloads", "setup-workspace.ps1"), "w", encoding="utf-8").write(ps)
print("labs:", len(index_rows))
