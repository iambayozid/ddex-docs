"""Validate the XML sample files against the official DDEX XSDs.

Usage:
    python3 scripts/validate_samples.py            # check every XML file in data/samples/manifest.json
    python3 scripts/validate_samples.py --write    # ...and store the result in the manifest ("valid" field)
    python3 scripts/validate_samples.py FILE...    # check individual files

The schema for a file is taken from its xsi:schemaLocation (or, for ERN
messages without one, from the ERN namespace). Schemas and everything they
import are downloaded once from https://service.ddex.net/xml/ into
.cache/xsd/ (gitignored). Needs `curl` and `xmllint` (libxml2) on PATH.
"""
import json, os, posixpath, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache", "xsd")
MANIFEST = os.path.join(ROOT, "data", "samples", "manifest.json")
SAMPLES = os.path.join(ROOT, "public")
BASE = "https://service.ddex.net/xml/"
DDEX_URL = re.compile(r"^https?://(service\.)?ddex\.net/xml/")

# Schema file names for namespaces whose samples carry no usable schemaLocation
DEFAULT_SCHEMA = {
    "ern": "release-notification.xsd",
    "mc-notif": "works-share-notification-choreography.xsd",
}

_mirrored = {}


def _local(url):
    return os.path.join(CACHE, DDEX_URL.sub("", url))


def mirror(url):
    """Download a schema and its imports, rewriting schemaLocations to local paths."""
    url = DDEX_URL.sub(BASE, url)
    if url in _mirrored:
        return _mirrored[url]
    dest = _local(url)
    _mirrored[url] = dest
    if os.path.exists(dest):
        # Already cached; still walk imports so they are registered
        data = open(dest, encoding="utf-8").read()
        for loc in re.findall(r'<xs:(?:import|include)[^>]*schemaLocation="([^"]+)"', data):
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(dest), loc))):
                os.remove(dest)
                _mirrored.pop(url)
                return mirror(url)
        return dest
    try:
        data = subprocess.run(["curl", "-sfL", url], check=True, capture_output=True).stdout.decode("utf-8")
    except subprocess.CalledProcessError:
        _mirrored[url] = None
        return None

    def fix(m):
        loc = m.group(2)
        if re.match(r"https?://", loc):
            target = loc
        else:
            target = posixpath.normpath(posixpath.join(posixpath.dirname(url), loc)).replace("https:/", "https://")
        d = mirror(target)
        if not d:
            return m.group(0)
        return m.group(1) + os.path.relpath(d, os.path.dirname(dest)) + m.group(3)

    data = re.sub(r'(<xs:(?:import|include)[^>]*schemaLocation=")([^"]+)(")', fix, data)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(data)
    return dest


def schema_url(path):
    head = open(path, encoding="utf-8", errors="replace").read(4000)
    m = re.search(r'schemaLocation="\s*(\S+)\s+(\S+)\s*"', head)
    if m and DDEX_URL.match(m.group(2)):
        return m.group(2)
    if m and DDEX_URL.match(m.group(1)):
        # Relative location (e.g. "../schema.xsd"): look it up next to the namespace
        return m.group(1).rstrip("/") + "/" + posixpath.basename(m.group(2))
    m = re.search(r'xmlns(?::\w+)?="http://ddex\.net/xml/([a-z-]+)/(\w+)"', head)
    if m and m.group(1) in DEFAULT_SCHEMA:
        return f"{BASE}{m.group(1)}/{m.group(2)}/{DEFAULT_SCHEMA[m.group(1)]}"
    if m and m.group(1) == "f-rin":
        return f"{BASE}rin/{m.group(2)}/full-recording-information-notification.xsd"
    return None


def validate(path):
    """Return (status, message): status is True, False or None (no schema found)."""
    url = schema_url(path)
    xsd = mirror(url) if url else None
    if not xsd:
        return None, f"no schema found ({url or 'unknown namespace'})"
    r = subprocess.run(["xmllint", "--noout", "--nonet", "--schema", xsd, path], capture_output=True, text=True)
    if r.returncode == 0:
        return True, os.path.relpath(xsd, CACHE)
    errors = [l.split(": ", 1)[-1] for l in r.stderr.splitlines() if "fails to validate" not in l]
    msg = "; ".join(e.replace("Schemas validity error : ", "") for e in errors[:2])
    return False, msg if len(msg) < 400 else msg[:397] + "..."


def main(args):
    write = "--write" in args
    files = [a for a in args if not a.startswith("--")]
    manifest = None
    if not files:
        manifest = json.load(open(MANIFEST, encoding="utf-8"))
        entries = [s for s in manifest["samples"] if s["file"].endswith(".xml")]
        files = [os.path.join(SAMPLES, s["file"].lstrip("/")) for s in entries]
    failures = 0
    for i, path in enumerate(files):
        status, msg = validate(path)
        label = {True: "VALID  ", False: "INVALID", None: "NO XSD "}[status]
        print(f"{label} {os.path.relpath(path, ROOT)}  {msg}")
        failures += status is False
        if manifest is not None and write:
            entries[i]["valid"] = status
            entries[i]["validationErrors"] = msg if status is False else None
    if manifest is not None and write:
        with open(MANIFEST, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
            f.write("\n")
    print(f"\n{len(files)} files, {failures} invalid")


if __name__ == "__main__":
    main(sys.argv[1:])
