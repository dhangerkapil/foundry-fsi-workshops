"""Pre-publish safety scan for the Foundry FSI Workshops site. Run before every push or publish.

usage: python tools/publish_check.py [site root]   (exit 1 when anything is found)
Scans text files under docs/, workshops/, labs/, src/, static/ and root config, plus binary Office/PDF files in static/
for Microsoft Information Protection labels or encryption.
"""
import os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN_DIRS = ["docs", "workshops", "labs", "src", "static"]
ROOT_FILES = ["docusaurus.config.js", "workshops.config.js", "README.md"]
TEXT_EXT = {".md", ".mdx", ".js", ".jsx", ".ts", ".tsx", ".json", ".css", ".svg", ".ps1", ".yml", ".yaml", ".txt", ".html"}
BIN_EXT = {".pdf", ".docx", ".pptx", ".xlsx", ".doc", ".ppt", ".xls"}

CUSTOMERS = ["American Express", "Amex", "Visa", "PayPal", "Charles Schwab", "Schwab", "Northern Trust", "Blackstone",
             "Brookfield", "Goldman Sachs", "S&P Global", "Willis Towers Watson", "WTW", "New York Life", "NYL",
             "Everest Re", "Everest", "Mercer", "Dexko", "Network International", "Harvey AI"]

PATTERNS = {
    "internal-term": r"\b(MSX|TPID|internal only|Microsoft internal|Microsoft Confidential|Microsoft Extended)\b",
    "mip-label": r"MSIP_Label_|Microsoft\.InformationProtection",
    "local-path": r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+|OneDrive - Microsoft|Microsoft_Kapil|ObsidianVault|IgniteCapture",
    "email": r"\b[A-Za-z0-9._%+-]+@(?!example\.(?:com|org)\b|contoso\.com\b|fabrikam\.com\b|users\.noreply\.github\.com\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "azure-host": r"\b(?!your-)[a-z0-9-]{3,}\.(?:azurecontainerapps\.io|openai\.azure\.com|cognitiveservices\.azure\.com|services\.ai\.azure\.com|search\.windows\.net|azurecr\.io|azurewebsites\.net|blob\.core\.windows\.net|vault\.azure\.net|azure-api\.net)\b",
    "secret": r"AccountKey=|InstrumentationKey=[0-9a-f]{8}|sk-[A-Za-z0-9]{20,}|Bearer [A-Za-z0-9._-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY",
    "guid": r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b",
}
# Lines that only mention the documented Azure endpoint *shape* are fine.
ALLOW_LINE = re.compile(r"<[^>]+>\.(?:openai|cognitiveservices|services\.ai)|\{[^}]+\}\.(?:openai|services\.ai)")


def load_allow():
    p = os.path.join(ROOT, "tools", "publish_allow.txt")
    allow = set()
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#"):
                value, _, reason = line.partition("#")
                if not reason.strip():
                    sys.exit(f"publish_allow.txt: entry without a reason: {line}")
                allow.add(value.strip().lower())
    return allow


ALLOW = set()


def placeholder_guid(g):
    hexes = g.replace("-", "").lower()
    return len(set(hexes)) <= 2 or hexes.startswith("00000000")


def scan_text(rel, text, findings):
    for n, line in enumerate(text.splitlines(), 1):
        for name in CUSTOMERS:
            if re.search(rf"(?<![A-Za-z]){re.escape(name)}(?![A-Za-z])", line):
                findings.append((rel, n, "customer-name", name))
        for kind, pat in PATTERNS.items():
            for m in re.finditer(pat, line):
                val = m.group(0)
                if val.lower() in ALLOW:
                    continue
                if kind == "guid" and placeholder_guid(val):
                    continue
                if kind == "azure-host" and ALLOW_LINE.search(line):
                    continue
                findings.append((rel, n, kind, val[:60]))


def scan_binary(rel, path, findings):
    data = open(path, "rb").read()
    if b"MSIP_Label_" in data or b"Microsoft.InformationProtection" in data:
        findings.append((rel, 0, "mip-label-binary", "Microsoft Information Protection label"))
    if data[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" and rel.lower().endswith((".docx", ".pptx", ".xlsx")):
        findings.append((rel, 0, "encrypted-office", "OLE container instead of OOXML (likely IRM-encrypted)"))
    if rel.lower().endswith(".pdf") and b"/Encrypt" in data:
        findings.append((rel, 0, "encrypted-pdf", "PDF has an /Encrypt dictionary"))


def main():
    ALLOW.update(load_allow())
    findings = []
    paths = [os.path.join(ROOT, f) for f in ROOT_FILES if os.path.exists(os.path.join(ROOT, f))]
    for d in SCAN_DIRS:
        for base, dirs, files in os.walk(os.path.join(ROOT, d)):
            dirs[:] = [x for x in dirs if x not in ("node_modules", ".docusaurus", "build")]
            paths += [os.path.join(base, f) for f in files]
    for p in paths:
        rel = os.path.relpath(p, ROOT)
        ext = os.path.splitext(p)[1].lower()
        if ext in BIN_EXT:
            scan_binary(rel, p, findings)
        elif ext in TEXT_EXT:
            scan_text(rel, open(p, encoding="utf-8", errors="replace").read(), findings)
    for rel, n, kind, val in findings:
        print(f"{kind:18} {rel}:{n}  {val}")
    print(f"\n{len(findings)} finding(s) in {len(paths)} files")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
