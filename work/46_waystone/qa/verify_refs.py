#!/usr/bin/env python3
"""Verify every Minecraft/Forge reference in a mod JAR resolves against the
real Forge 1.16.5 SRG runtime jars (server-srg + forge universal/server).

Usage: verify_refs.py <mod.jar> <mc-srg.jar> <forge-universal.jar> <forge-server.jar> <out.json>
Exit 0 = all verifiable refs resolve (client-only refs reported separately).
"""
import struct, zipfile, json, sys, os

def parse_class(data):
    assert data[:4] == b'\xca\xfe\xba\xbe'
    minor, major = struct.unpack(">HH", data[4:8])
    cp_count, = struct.unpack(">H", data[8:10])
    cp = [None]*cp_count; i = 10; idx = 1
    while idx < cp_count:
        tag = data[i]; i += 1
        if tag == 1:
            ln, = struct.unpack(">H", data[i:i+2]); i += 2
            cp[idx] = ("Utf8", data[i:i+ln].decode("utf-8", errors="replace")); i += ln
        elif tag == 7: v, = struct.unpack(">H", data[i:i+2]); i += 2; cp[idx] = ("Class", v)
        elif tag == 8: v, = struct.unpack(">H", data[i:i+2]); i += 2; cp[idx] = ("String", v)
        elif tag in (9,10,11): a,b = struct.unpack(">HH", data[i:i+4]); i += 4; cp[idx] = (tag,a,b)
        elif tag == 12: a,b = struct.unpack(">HH", data[i:i+4]); i += 4; cp[idx] = ("NT",a,b)
        elif tag in (3,4): i += 4; cp[idx] = (tag,)
        elif tag in (5,6): i += 8; cp[idx] = (tag,); idx += 1
        elif tag == 15: i += 3; cp[idx] = (tag,)
        elif tag in (16,19,20): i += 2; cp[idx] = (tag,)
        elif tag in (17,18): i += 4; cp[idx] = (tag,)
        else: raise ValueError(f"bad tag {tag}")
        idx += 1
    def utf(n): e = cp[n]; return e[1] if e and e[0] == "Utf8" else f"#{n}"
    def cls(n): e = cp[n]; return utf(e[1]) if e and e[0] == "Class" else f"#{n}"
    access,thisc,superci,niface = struct.unpack(">HHHH", data[i:i+8]); i += 8
    ifaces = []
    for _ in range(niface):
        v, = struct.unpack(">H", data[i:i+2]); i += 2; ifaces.append(cls(v))
    def members():
        nonlocal i
        cnt, = struct.unpack(">H", data[i:i+2]); i += 2; out = []
        for _ in range(cnt):
            acc,nj,ds,nattr = struct.unpack(">HHHH", data[i:i+8]); i += 8
            out.append((utf(nj), utf(ds)))
            for _ in range(nattr):
                ai,al = struct.unpack(">HI", data[i:i+6]); i += 6+al
        return out
    fields = members(); methods = members()
    refs = []
    for e in cp:
        if e and e[0] in (9,10,11):
            kind = {9:"FIELD",10:"METHOD",11:"IMETHOD"}[e[0]]
            refs.append((kind, cls(e[1]), utf(cp[e[2]][1]), utf(cp[e[2]][2])))
    return dict(major=major, this=cls(thisc), super=cls(superci) if superci else None,
                ifaces=ifaces, fields=fields, methods=methods, refs=refs)

class JarIndex:
    def __init__(self, paths):
        self.zips = []
        self.names = set()
        for p in paths:
            z = zipfile.ZipFile(p); self.zips.append(z)
            for n in z.namelist():
                if n.endswith(".class"): self.names.add(n[:-6])
        self.cache = {}
    def get(self, internal):
        if internal in self.cache: return self.cache[internal]
        entry = internal + ".class"; info = None
        for z in self.zips:
            try: data = z.read(entry)
            except KeyError: continue
            info = parse_class(data); break
        self.cache[internal] = info
        return info

def resolves(index, owner, name, desc, is_field):
    seen = set(); queue = [owner]
    while queue:
        c = queue.pop(0)
        if c in seen: continue
        seen.add(c)
        info = index.get(c)
        if info is None: continue  # e.g. java/lang/Object, JDK, netty classes not in jars
        pool = info["fields"] if is_field else info["methods"]
        if (name, desc) in pool: return (True, c)
        if info["super"]: queue.append(info["super"])
        queue.extend(info["ifaces"])
    return (False, None)

def main():
    mod_jar, mc_srg, forge_uni = sys.argv[1], sys.argv[2], sys.argv[3]
    extra = sys.argv[4:]  # optional extra jars + out.json last handled below
    out_path = "/home/user/H.M.Y.G/work/46_waystone/qa/verify_results.json"
    jars = [mc_srg, forge_uni] + [a for a in extra if a.endswith(".jar")]
    if extra and not extra[-1].endswith(".jar"): out_path = extra[-1]
    index = JarIndex(jars)
    mz = zipfile.ZipFile(mod_jar)
    results = {"resolved": [], "unresolved": [], "client_only_or_absent": [], "checked": 0}
    seen_refs = set()
    for n in sorted(mz.namelist()):
        if not n.endswith(".class"): continue
        info = parse_class(mz.read(n))
        for kind, owner, name, desc in info["refs"]:
            if not (owner.startswith("net/minecraft") or owner.startswith("net/minecraftforge")
                    or owner.startswith("com/mojang/")):
                continue
            key = (kind, owner, name, desc)
            if key in seen_refs: continue
            seen_refs.add(key)
            results["checked"] += 1
            is_field = kind == "FIELD"
            ok, where = resolves(index, owner, name, desc, is_field)
            rec = {"from": n, "kind": kind, "owner": owner, "name": name, "desc": desc, "declared_in": where}
            if ok: results["resolved"].append(rec)
            elif owner not in index.names and not any(owner.startswith(p) for p in ("net/minecraft/client", "com/mojang/blaze3d")):
                # owner class itself absent from server jars (client-only / lib class)
                results["client_only_or_absent"].append(rec)
            elif owner.startswith(("net/minecraft/client", "com/mojang/blaze3d")):
                results["client_only_or_absent"].append(rec)
            else:
                results["unresolved"].append(rec)
    # dedup counts by ref key for report
    results["unique_refs"] = results["checked"]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f: json.dump(results, f, indent=1, ensure_ascii=False)
    print(f"TOTAL unique mc/forge refs: {results['checked']}")
    print(f"RESOLVED (server jars):    {len(results['resolved'])}")
    print(f"UNRESOLVED (real errors):  {len(results['unresolved'])}")
    print(f"CLIENT-ONLY / ABSENT:      {len(results['client_only_or_absent'])}")
    for r in results["unresolved"]:
        print("  FAIL:", r["kind"], r["owner"], r["name"], r["desc"], "from", r["from"])
    for r in results["client_only_or_absent"][:40]:
        print("  CLIENT:", r["kind"], r["owner"], r["name"], r["desc"])
    return 1 if results["unresolved"] else 0

if __name__ == "__main__":
    sys.exit(main())
