"""Convert a DDEX XML Schema (XSD) into the JSON used by generate_reference.py.

Usage: python3 scripts/xsd_to_json.py path/to/schema.xsd data/schemas/<id>.json
The XSDs are published by DDEX at https://service.ddex.net/xml/ .
"""
import sys, json, xml.etree.ElementTree as ET
XS="{http://www.w3.org/2001/XMLSchema}"
def docs(n):
    d={"def":None,"comment":None}
    a=n.find(XS+"annotation")
    if a is None: return d
    for x in a.findall(XS+"documentation"):
        s=(x.get("source") or "").replace("ddex:","").lower()
        t=" ".join((x.text or "").split())
        if s=="definition": d["def"]=t
        elif s=="comment": d["comment"]=(d["comment"]+" " if d["comment"] else "")+t
    return d
def occ(n):
    return {"min":n.get("minOccurs","1"),"max":n.get("maxOccurs","1")}
def walk(node,out,group=None):
    for c in node:
        tag=c.tag.replace(XS,"")
        if tag=="element":
            e={"kind":"element","name":c.get("name") or c.get("ref"),"type":c.get("type"),**occ(c),**docs(c)}
            if group: e["group"]=group
            ct=c.find(XS+"complexType"); st=c.find(XS+"simpleType")
            if ct is not None: e["inline"]=ctype(ct)
            if st is not None: e["inline_simple"]=stype(st)
            out.append(e)
        elif tag in("sequence","all"):
            if group or c.get("minOccurs") or c.get("maxOccurs"):
                g={"kind":"sequence",**occ(c),"children":[]}; walk(c,g["children"]); out.append(g)
            else: walk(c,out,group)
        elif tag=="choice":
            g={"kind":"choice",**occ(c),"children":[]}; walk(c,g["children"],"choice"); out.append(g)
        elif tag=="any":
            out.append({"kind":"any","namespace":c.get("namespace"),**occ(c)})
def attrs(n):
    r=[]
    for a in n.iter(XS+"attribute"):
        r.append({"name":a.get("name") or a.get("ref"),"type":a.get("type"),"use":a.get("use","optional"),**docs(a)})
    return r
def ctype(c):
    t={"children":[],"attrs":[],**docs(c)}
    sc=c.find(XS+"simpleContent")
    if sc is not None:
        ext=sc[0]; t["base"]=ext.get("base"); t["attrs"]=attrs(ext); return t
    cc=c.find(XS+"complexContent")
    if cc is not None:
        ext=cc[0]; t["base"]=ext.get("base"); walk(ext,t["children"]); t["attrs"]=attrs(ext); return t
    walk(c,t["children"])
    t["attrs"]=[ {"name":a.get("name") or a.get("ref"),"type":a.get("type"),"use":a.get("use","optional"),**docs(a)} for a in c.findall(XS+"attribute")]
    return t
def stype(s):
    r=s.find(XS+"restriction"); t={**docs(s)}
    if r is not None:
        t["base"]=r.get("base")
        en=[{"value":e.get("value"),**docs(e)} for e in r.findall(XS+"enumeration")]
        if en: t["enum"]=en
        for f in("pattern","minLength","maxLength","minInclusive","maxInclusive","length","totalDigits"):
            x=r.find(XS+f)
            if x is not None: t[f]=x.get("value")
    u=s.find(XS+"union")
    if u is not None: t["union"]=u.get("memberTypes")
    return t
root=ET.parse(sys.argv[1]).getroot()
out={"targetNamespace":root.get("targetNamespace"),"elements":{},"complexTypes":{},"simpleTypes":{}}
for c in root:
    tag=c.tag.replace(XS,"")
    if tag=="element":
        ct=c.find(XS+"complexType")
        out["elements"][c.get("name")]={"type":c.get("type"),**docs(c),**({"inline":ctype(ct)} if ct is not None else {})}
    elif tag=="complexType": out["complexTypes"][c.get("name")]=ctype(c)
    elif tag=="simpleType": out["simpleTypes"][c.get("name")]=stype(c)
json.dump(out,open(sys.argv[2],"w"),indent=1)
print(sys.argv[1],len(out["elements"]),len(out["complexTypes"]),len(out["simpleTypes"]))
