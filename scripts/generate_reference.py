#!/usr/bin/env python3
"""Generate the /reference section from the parsed DDEX XML Schema data.

Input:  data/schemas/<id>.json   (made by scripts/xsd_to_json.py from the official XSDs)
        data/guidance/<id>.json  (optional hand-written plain-language notes)
Output: content/docs/reference/** (MDX pages + meta.json files)

Run:    python3 scripts/generate_reference.py
The output folder is deleted and rebuilt on every run, so never hand-edit it.
Write guidance in data/guidance/ instead.
"""

import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "schemas")
GUIDE = os.path.join(ROOT, "data", "guidance")
OUT = os.path.join(ROOT, "content", "docs", "reference")

# id, title, short name, version label, schema URL, one-line summary, guide link
STANDARDS = [
    ("ern-432", "ERN 4.3.2", "ERN", "4.3.2", "https://service.ddex.net/xml/ern/432/release-notification.xsd",
     "Electronic Release Notification: labels and distributors send releases, resources and deals to DSPs.", "/ern/overview"),
    ("ern-383", "ERN 3.8.3", "ERN", "3.8.3", "https://service.ddex.net/xml/ern/383/release-notification.xsd",
     "The last ERN 3 version. Still used by many legacy pipelines.", "/ern/legacy/ern-3"),
    ("ern-c-sftp-181", "ERN Choreography (cloud/SFTP) 1.8.1", "ERN-C", "1.8.1", "https://service.ddex.net/xml/ern-c-sftp/181/ern-choreography-sftp.xsd",
     "Batch manifests and acknowledgements for file-drop (SFTP / cloud bucket) ERN delivery.", "/ern/delivery/cloud-and-sftp"),
    ("ern-c-ws-18", "ERN Choreography (web services) 1.8", "ERN-C", "1.8", "https://service.ddex.net/xml/ern-c-ws/18/ern-choreography-ws.xsd",
     "Messages used when ERNs are exchanged through web-service calls.", "/ern/delivery/web-services"),
    ("mead-11", "MEAD 1.1", "MEAD", "1.1", "https://service.ddex.net/xml/mead/11/media-enrichment-and-description.xsd",
     "Media Enrichment and Description: extra descriptive metadata (moods, lyrics, awards, focus tracks...).", "/standards/mead"),
    ("pie-10", "PIE 1.0", "PIE", "1.0", "https://service.ddex.net/xml/pie/10/party-identification-and-enrichment.xsd",
     "Party Identification and Enrichment: biographies, images, identifiers and links for artists and other parties.", "/standards/pie"),
    ("rin-21", "RIN 2.1", "RIN", "2.1", "https://service.ddex.net/xml/rin/21/recording-information-notification.xsd",
     "Recording Information Notification: studio session data (who played what, where, when).", "/standards/rin"),
    ("mwn-131", "MWN 1.3.1 (choreography)", "MWN", "1.3.1", "https://service.ddex.net/xml/mc-notif/131/works-share-notification-choreography.xsd",
     "Musical Work Right Share Notification: publishers and societies exchanging work claims and shares.", "/standards/mwn"),
    ("mwl-212", "MWL 2.1.2", "MWL", "2.1.2", "https://service.ddex.net/xml/mwl/212/works-licensing.xsd",
     "Musical Works Licensing: requesting and granting licences or claims for musical works.", "/standards/mwl"),
    ("mwl-us-101", "US Musical Work Licensing Choreography 1.0.1", "MWL-US", "1.0.1", "https://service.ddex.net/xml/mc-us-lic/101/us-works-licensing-choreography.xsd",
     "US-specific mechanical licensing choreography (DSP ↔ publisher / licensing administrator).", "/standards/mwl"),
    ("lod-10", "US Letters of Direction 1.0", "LoD", "1.0", "https://service.ddex.net/xml/mc-us-lod/10/us-letter-of-direction-choreography.xsd",
     "Letters of Direction: telling a licensee who should be paid for a musical work in the US.", "/standards/lod"),
    ("rdr-n-15", "RDR-N 1.5", "RDR", "1.5", "https://service.ddex.net/xml/rdr-n/15/rdr-notification.xsd",
     "Recording Data and Rights Notification: claims, mandates and revenue between rights owners and MLCs.", "/standards/rdr"),
    ("rdr-c-11", "RDR-C 1.1", "RDR", "1.1", "https://service.ddex.net/xml/rdr-c/11/rdr-choreography.xsd",
     "Recording Data and Rights communication protocol (manifests and acknowledgements).", "/standards/rdr"),
    ("mlc-141", "MLC 1.4.1", "MLC", "1.4.1", "https://service.ddex.net/xml/mlc/141/music-licensing-companies.xsd",
     "Messages between record companies and music licensing companies (neighbouring-rights CMOs).", "/standards/rdr"),
    ("lraw-11", "LRAW 1.1", "LRAW", "1.1", "https://service.ddex.net/xml/lraw/11/link-resource-and-work.xsd",
     "Links between Resources and Musical Works: which recordings embody which works.", "/standards/lraw"),
    ("ct-10", "Catalogue Transfer 1.0", "CT", "1.0", "https://service.ddex.net/xml/ct/10/catalog-transfer.xsd",
     "Transferring catalogues between rights controllers by reassigning rights-controller information.", "/standards/catalogue-transfer"),
    ("dpid-20", "DPID 2.0", "DPID", "2.0", "https://service.ddex.net/xml/dpid/20/dpid.xsd",
     "The DDEX Party Identifier record format.", "/guide/identifiers/dpid"),
]

XS_TYPES = {
    "xs:string": "string",
    "xs:normalizedString": "string",
    "xs:token": "string",
    "xs:boolean": "boolean (`true` / `false`)",
    "xs:date": "date (`YYYY-MM-DD`)",
    "xs:dateTime": "date-time (`YYYY-MM-DDThh:mm:ss`, add a time zone)",
    "xs:time": "time",
    "xs:duration": "duration (ISO 8601, e.g. `PT3M25S`)",
    "xs:decimal": "decimal number",
    "xs:integer": "integer",
    "xs:int": "integer",
    "xs:positiveInteger": "positive integer",
    "xs:nonNegativeInteger": "integer ≥ 0",
    "xs:anyURI": "URI",
    "xs:gYear": "year (`YYYY`)",
    "xs:ID": "ID",
    "xs:IDREF": "ID reference",
    "xs:IDREFS": "ID references",
    "xs:base64Binary": "base64 data",
    "xs:hexBinary": "hex data",
    "xs:float": "number",
    "xs:double": "number",
    "xs:language": "language code",
}


def slug(name: str) -> str:
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", name)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1-\2", s)
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s or "item"


URL_RE = re.compile(r"https?://[^\s)\]]+[^\s)\].,;:]")


def _esc_plain(t: str) -> str:
    t = t.replace("\\", "\\\\")
    for a, b in (("{", "\\{"), ("}", "\\}"), ("<", "&lt;"), (">", "&gt;"), ("|", "\\|"), ("*", "\\*"), ("_", "\\_"), ("[", "\\["), ("]", "\\]"), ("`", "'")):
        t = t.replace(a, b)
    return t


def esc(text) -> str:
    """Escape free text for MDX (including inside table cells); bare URLs become links."""
    if not text:
        return ""
    t = " ".join(str(text).split())
    out, pos = [], 0
    for m in URL_RE.finditer(t):
        out.append(_esc_plain(t[pos:m.start()]))
        url = m.group(0).replace("|", "%7C")
        out.append(f"[{url}]({url})")
        pos = m.end()
    out.append(_esc_plain(t[pos:]))
    return "".join(out)


def code(text) -> str:
    """Inline code that is safe inside tables."""
    t = str(text).replace("|", "\\|").replace("`", "'")
    return f"`{t}`"


def yaml_str(text) -> str:
    t = " ".join((text or "").split())
    return json.dumps(t, ensure_ascii=False)


def first_sentence(text, limit=180) -> str:
    if not text:
        return ""
    t = " ".join(text.split())
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    s = m.group(1) if m else t
    if len(s) > limit:
        s = s[: limit - 1].rsplit(" ", 1)[0] + "…"
    return s


def card(mn, mx):
    mn = str(mn)
    mx = "n" if str(mx) == "unbounded" else str(mx)
    if mn == mx:
        c = mn
    else:
        c = f"{mn}–{mx}"
    req = "Required" if mn != "0" else "Optional"
    rep = ", repeatable" if mx not in ("0", "1") else ""
    return c, req + rep


def load_json(path):
    with open(path) as f:
        return json.load(f)


AVS = load_json(os.path.join(DATA, "avs.json"))["simpleTypes"]
AVS_USED = {}  # avs name -> list of (std_id, std_title, type, element)


class Std:
    def __init__(self, spec):
        (self.id, self.title, self.short, self.version, self.url, self.summary, self.guide) = spec
        d = load_json(os.path.join(DATA, self.id + ".json"))
        self.ns = d["targetNamespace"]
        self.elements = d["elements"]
        self.types = d["complexTypes"]
        self.simple = d["simpleTypes"]
        gpath = os.path.join(GUIDE, self.id + ".json")
        self.guidance = load_json(gpath) if os.path.exists(gpath) else {}
        self.used_in = {}  # type name -> set of (parent page name, element name)
        self.pages = {}  # page name -> (kind, data)
        for name, el in self.elements.items():
            self.pages[name] = ("message", el)
        for name, t in self.types.items():
            if name in self.pages:
                self.pages[name + "Type"] = ("composite", t)
            else:
                self.pages[name] = ("composite", t)
        self.index_usage()

    # ---- usage index -------------------------------------------------
    def walk(self, children, cb, path=()):
        for c in children:
            if c["kind"] == "element":
                cb(c, path)
                if c.get("inline"):
                    self.walk(c["inline"]["children"], cb, path + (c["name"],))
            elif c["kind"] in ("choice", "sequence"):
                self.walk(c["children"], cb, path)

    def index_usage(self):
        for page, (kind, data) in self.pages.items():
            body = data.get("inline", data) if kind == "message" else data
            if not body:
                continue

            def cb(el, path, page=page):
                t = el.get("type") or ""
                local = t.split(":", 1)[-1]
                if t.startswith(("ern:", "mead:", "pie:", "rin:", "mwn:", "mwl:", "lod:", "rdr:", "mlc:", "echo:", "lraw:", "ct:", "dpid:")) or (":" in t and t.split(":")[0] not in ("xs", "avs", "ds", "ddex")):
                    self.used_in.setdefault(local, set()).add((page, "/".join(path + (el["name"],))))
                if t.startswith("avs:"):
                    AVS_USED.setdefault(local, set()).add((self.id, self.title, page, el["name"]))

            self.walk(body.get("children", []), cb)
            for a in body.get("attrs", []):
                t = a.get("type") or ""
                if t.startswith("avs:"):
                    AVS_USED.setdefault(t[4:], set()).add((self.id, self.title, page, "@" + (a["name"] or "")))
        # simpleContent bases referencing AVS
        for name, t in self.types.items():
            b = t.get("base") or ""
            if b.startswith("avs:"):
                AVS_USED.setdefault(b[4:], set()).add((self.id, self.title, name, "(value)"))

    # ---- rendering helpers -------------------------------------------
    def href(self, page):
        return f"/reference/{self.id}/{slug(page)}"

    def type_cell(self, t, inline_simple=None, inline=None, el_name=None):
        if inline is not None:
            return f"composite ([below](#{slug(el_name or 'inline')}))"
        if inline_simple:
            return self.simple_desc(inline_simple)
        if not t:
            return "string"
        if t in XS_TYPES:
            return XS_TYPES[t]
        prefix, _, local = t.partition(":")
        if prefix == "avs":
            if local in AVS:
                return f"[{local}](/reference/allowed-values/{slug(local)}) (allowed values)"
            return f"{local} (allowed values)"
        if prefix in ("ds",):
            return "XML signature"
        if local in self.types:
            return f"[{local}]({self.href(local)})"
        if local in self.simple:
            return self.simple_desc(self.simple[local])
        return esc(local)

    def simple_desc(self, s):
        if s.get("enum"):
            vals = ", ".join(code(e["value"]) for e in s["enum"][:12])
            more = " …" if len(s["enum"]) > 12 else ""
            return f"one of {vals}{more}"
        parts = [XS_TYPES.get(s.get("base", ""), "string")]
        if s.get("pattern"):
            parts.append(f"matching {code(s['pattern'])}")
        if s.get("minLength") or s.get("maxLength"):
            parts.append(f"length {s.get('minLength', '0')}–{s.get('maxLength', '∞')}")
        if s.get("union"):
            parts = ["one of: " + esc(s["union"])]
        return " ".join(parts)

    def note(self, key):
        g = self.guidance.get(key)
        if not g:
            return ""
        if isinstance(g, str):
            return g
        return g.get("note", "")

    def rows(self, page, children, out, depth=0, inline_blocks=None):
        pad = "↳ " * depth
        for c in children:
            if c["kind"] == "element":
                cc, word = card(c["min"], c["max"])
                desc = esc(c.get("def"))
                n = self.note(f"{page}/{c['name']}")
                if n:
                    desc = f"{desc}<br/>💡 {esc(n)}" if desc else f"💡 {esc(n)}"
                tcell = self.type_cell(c.get("type"), c.get("inline_simple"), c.get("inline"), c["name"])
                out.append(f"| {pad}{code(c['name'])} | {cc} | {word} | {tcell} | {desc} |")
                if c.get("inline") is not None and inline_blocks is not None:
                    inline_blocks.append((c["name"], c))
            elif c["kind"] in ("choice", "sequence"):
                cc, word = card(c["min"], c["max"])
                label = "**Choose one of:**" if c["kind"] == "choice" else "**Group (together):**"
                out.append(f"| {pad}{label} | {cc} | {word} | | |")
                self.rows(page, c["children"], out, depth + 1, inline_blocks)
            elif c["kind"] == "any":
                cc, word = card(c["min"], c["max"])
                out.append(f"| {pad}*any element* | {cc} | {word} | from namespace {code(c.get('namespace') or '##any')} | Extension point for elements from other schemas. |")

    def attr_rows(self, attrs):
        out = []
        for a in attrs:
            req = "Required" if a.get("use") == "required" else "Optional"
            out.append(f"| {code('@' + (a['name'] or ''))} | {req} | {self.type_cell(a.get('type'))} | {esc(a.get('def'))} |")
        return out

    def body_md(self, page, data, level=2):
        lines = []
        h = "#" * level
        if data.get("base") and not data.get("children"):
            lines.append(f"{h} Value\n")
            lines.append(f"The element's text content is: {self.type_cell(data['base'])}.\n")
        elif data.get("base"):
            lines.append(f"This composite extends {self.type_cell(data['base'])} and adds the elements below.\n")
        inline_blocks = []
        if data.get("children"):
            lines.append(f"{h} Elements\n")
            lines.append("Elements must appear in the order listed (XML Schema sequence).\n")
            lines.append("| Element | Card. | Required? | Type | What it means |")
            lines.append("| --- | --- | --- | --- | --- |")
            self.rows(page, data["children"], lines, 0, inline_blocks)
            lines.append("")
        if data.get("attrs"):
            lines.append(f"{h} Attributes\n")
            lines.append("| Attribute | Required? | Type | What it means |")
            lines.append("| --- | --- | --- | --- |")
            lines.extend(self.attr_rows(data["attrs"]))
            lines.append("")
        for name, el in inline_blocks:
            lines.append(f"{h}# {name}\n")
            if el.get("def"):
                lines.append(esc(el["def"]) + "\n")
            lines.extend(self.body_md(f"{page}/{name}", el["inline"], level + 1))
        return lines

    # ---- pages --------------------------------------------------------
    def write_page(self, page, kind, data):
        body = data.get("inline", data) if kind == "message" else data
        definition = data.get("def") or body.get("def") or ""
        comment = data.get("comment") or body.get("comment")
        g = self.guidance.get(page)
        title = page
        desc = first_sentence(definition) or f"{page} in {self.title}."
        lines = [
            "---",
            f"title: {yaml_str(title)}",
            f"description: {yaml_str(desc)}",
            "---",
            "",
            f"**{self.title}** · {'Message' if kind == 'message' else 'Composite'} · namespace {code(self.ns)}",
            "",
        ]
        if definition:
            lines += [f"> {esc(definition)}", ">", "> — official DDEX definition", ""]
        if g and not isinstance(g, str):
            lines.append('<Callout type="info" title="In plain English">\n')
            if g.get("summary"):
                lines.append(esc(g["summary"]) + "\n")
            for key, label in (("when", "Use it when"), ("skip", "You can skip it when"), ("impact", "What happens downstream"), ("tip", "Tip")):
                if g.get(key):
                    lines.append(f"**{label}:** {esc(g[key])}\n")
            lines.append("</Callout>\n")
        elif isinstance(g, str):
            lines.append(f'<Callout type="info" title="In plain English">\n{esc(g)}\n</Callout>\n')
        if comment:
            lines.append(f"**Note from the schema:** {esc(comment)}\n")
        lines += self.body_md(page, body)
        uses = sorted(self.used_in.get(page, set()) | (self.used_in.get(page[:-4], set()) if page.endswith("Type") and kind == "composite" and page[:-4] in self.elements else set()))
        if uses:
            lines.append("## Used in\n")
            for parent, el in uses[:60]:
                lines.append(f"- [{parent}]({self.href(parent)}) → {code(el)}")
            if len(uses) > 60:
                lines.append(f"- …and {len(uses) - 60} more")
            lines.append("")
        with open(os.path.join(OUT, self.id, slug(page) + ".mdx"), "w") as f:
            f.write("\n".join(lines))

    def write(self):
        os.makedirs(os.path.join(OUT, self.id), exist_ok=True)
        for page, (kind, data) in self.pages.items():
            self.write_page(page, kind, data)
        # index
        msgs = [p for p, (k, _) in self.pages.items() if k == "message"]
        comps = sorted(p for p, (k, _) in self.pages.items() if k == "composite")
        lines = [
            "---",
            f"title: {yaml_str(self.title + ' reference')}",
            f"description: {yaml_str(self.summary)}",
            "---",
            "",
            f"| | |\n| --- | --- |\n| Namespace | {code(self.ns)} |\n| Schema (XSD) | [{self.url.split('/')[-1]}]({self.url}) |\n| Plain-language guide | [{self.guide}]({self.guide}) |\n| Composites | {len(comps)} |",
            "",
            "## Messages (root elements)\n",
        ]
        for m in msgs:
            lines.append(f"- [{m}]({self.href(m)}): {esc(first_sentence(self.pages[m][1].get('def')))}")
        lines.append("")
        lines.append("## All composites (A–Z)\n")
        lines.append("| Composite | What it is |")
        lines.append("| --- | --- |")
        for c in comps:
            lines.append(f"| [{c}]({self.href(c)}) | {esc(first_sentence(self.pages[c][1].get('def'), 160))} |")
        with open(os.path.join(OUT, self.id, "index.mdx"), "w") as f:
            f.write("\n".join(lines) + "\n")
        meta = {"title": self.title, "pages": ["index"] + msgs}
        with open(os.path.join(OUT, self.id, "meta.json"), "w") as f:
            json.dump(meta, f, indent=2)


def write_avs():
    d = os.path.join(OUT, "allowed-values")
    os.makedirs(d, exist_ok=True)
    std_titles = {s[0]: s[1] for s in STANDARDS}
    names = sorted(AVS)
    for name in names:
        s = AVS[name]
        enum = s.get("enum", [])
        lines = [
            "---",
            f"title: {yaml_str(name)}",
            f"description: {yaml_str(first_sentence(s.get('def')) or 'Allowed value set ' + name)}",
            "---",
            "",
            f"**Allowed value set** · {len(enum)} values · namespace {code('http://ddex.net/xml/allowed-value-sets')}",
            "",
        ]
        if s.get("def"):
            lines += [f"> {esc(s['def'])}", ">", "> — official DDEX definition", ""]
        if s.get("comment"):
            lines.append(f"**Note:** {esc(s['comment'])}\n")
        has_userdef = any(e["value"] == "UserDefined" for e in enum)
        if has_userdef:
            lines.append('<Callout title="Need a value that is not listed?">\nUse `UserDefined` together with the `UserDefinedValue` and `Namespace` attributes (the namespace is usually your DPID). Only do this when no listed value fits: many recipients ignore user-defined values. See [Allowed value sets](/guide/concepts/allowed-value-sets).\n</Callout>\n')
        if enum:
            lines.append("## Values\n")
            lines.append("| Value | Meaning |")
            lines.append("| --- | --- |")
            for e in enum:
                m = esc(e.get("def"))
                if e.get("comment"):
                    m += f" <br/>*Note:* {esc(e['comment'])}"
                lines.append(f"| {code(e['value'])} | {m} |")
            lines.append("")
        else:
            lines.append(f"This set is defined as: {esc(s.get('base') or s.get('union') or 'string')}.\n")
        used = sorted(AVS_USED.get(name, set()))
        if used:
            lines.append("## Where this list is used\n")
            lines.append("| Standard | Composite | Element / attribute |")
            lines.append("| --- | --- | --- |")
            for sid, stitle, page, el in used[:120]:
                lines.append(f"| {esc(stitle)} | [{page}](/reference/{sid}/{slug(page)}) | {code(el)} |")
            if len(used) > 120:
                lines.append(f"| … | {len(used) - 120} more | |")
            lines.append("")
        with open(os.path.join(d, slug(name) + ".mdx"), "w") as f:
            f.write("\n".join(lines))
    # index
    lines = [
        "---",
        'title: "Allowed value sets (AVS)"',
        f'description: "All {len(names)} DDEX allowed value sets: the closed code lists used by every standard."',
        "---",
        "",
        "These are the code lists DDEX messages use for things like `ReleaseType`, `UseType`, `CommercialModelType`, `ContributorRole` or `ParentalWarningType`. "
        "They live in one shared schema (`http://ddex.net/xml/allowed-value-sets`, AVS version **12**) that ERN 4, MEAD, PIE, RIN, RDR and the other modern standards import. "
        "ERN 3.x uses an older, separate AVS file, so a few values differ there.",
        "",
        "Read [Allowed value sets explained](/guide/concepts/allowed-value-sets) for how `UserDefined`, `Namespace` and `AvsVersionId` work.",
        "",
        "| List | Values | What it classifies |",
        "| --- | --- | --- |",
    ]
    for name in names:
        s = AVS[name]
        lines.append(f"| [{name}](/reference/allowed-values/{slug(name)}) | {len(s.get('enum', []))} | {esc(first_sentence(s.get('def'), 140))} |")
    with open(os.path.join(d, "index.mdx"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(d, "meta.json"), "w") as f:
        json.dump({"title": "Allowed value sets", "pages": ["index"]}, f, indent=2)


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    stds = [Std(s) for s in STANDARDS]
    for s in stds:
        s.write()
    write_avs()
    lines = [
        "---",
        'title: "Reference overview"',
        'description: "Element-by-element reference for every current DDEX XML standard, generated from the official XML Schema files."',
        "---",
        "",
        "Everything in this section is generated from the official DDEX XML Schema Definition (XSD) files, so it is complete: every message, composite, element, attribute and allowed value is here.",
        "Each composite page shows the elements in schema order, whether they are required or repeatable, their type and the official definition. Some also add a 💡 plain-language note.",
        "Every page also lists where the composite is used.",
        "",
        "<Callout type=\"warn\" title=\"Reading cardinality\">\n`1` = exactly one (required) · `0–1` = optional · `1–n` = at least one (required, repeatable) · `0–n` = optional, repeatable. Elements must appear in the order shown.\n</Callout>",
        "",
        "## Standards\n",
        "| Standard | Version | What it's for |",
        "| --- | --- | --- |",
    ]
    for s in stds:
        lines.append(f"| [{s.title}](/reference/{s.id}) | {s.version} | {esc(s.summary)} |")
    lines.append(f"| [Allowed value sets](/reference/allowed-values) | AVS 12 | {len(AVS)} shared code lists used by all standards above |")
    lines.append("")
    lines.append("Flat-file standards (DSR, CDM, BWARM) have no XSD. Their record layouts are covered in [Other Standards](/standards/overview).")
    with open(os.path.join(OUT, "overview.mdx"), "w") as f:
        f.write("\n".join(lines) + "\n")
    meta = {
        "title": "Reference",
        "icon": "FileCode",
        "root": True,
        "pages": ["overview", "---XML standards---"] + [s.id for s in stds] + ["---Code lists---", "allowed-values"],
    }
    with open(os.path.join(OUT, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
    total = sum(len(s.pages) for s in stds) + len(AVS)
    print(f"generated {total} reference pages")


if __name__ == "__main__":
    main()
