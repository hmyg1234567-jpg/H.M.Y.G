#!/usr/bin/env python3
"""Generic static asset audit for any Forge 1.16.5 mod JAR.
Usage: check_assets_generic.py <mod.jar> <out.json>
Derives modId from mods.toml; checks JSON validity, pack_format, block-model UV 0..16,
texture/model/blockstate/loot references, lang parity + registry-name coverage, recipes."""
import zipfile, json, sys, re

MOD, OUT = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(MOD)
names = [n for n in z.namelist() if n and not n.endswith("/")]
name_set = set(names)
checks = []
def check(name, ok, detail=""):
    checks.append({"check": name, "result": "PASS" if ok else "FAIL", "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))

toml = z.read("META-INF/mods.toml").decode("utf-8")
m = re.search(r'modId="([^"]+)"', toml)
modid = m.group(1) if m else "?"
ver = re.search(r'^\s*version="([^"]+)"', toml, re.M)
check("mods_toml_modid", bool(m), modid)
check("mods_toml_version", bool(ver), ver.group(1) if ver else "?")
check("mods_toml_has_dependencies", "[[dependencies." in toml, "dependencies section present" if "[[dependencies." in toml else "MISSING dependencies section")
logo = re.search(r'logoFile="([^"]+)"', toml)
if logo:
    check("logoFile_exists", logo.group(1) in name_set, logo.group(1))
else:
    print("INFO logoFile not declared (ok)")

try:
    pm = json.loads(z.read("pack.mcmeta").decode("utf-8"))
    check("pack_format_6", pm.get("pack", {}).get("pack_format") == 6, str(pm.get("pack")))
except Exception as e:
    check("pack_format_6", False, str(e))

bad = []
for n in names:
    if n.endswith(".json"):
        try: json.loads(z.read(n).decode("utf-8"))
        except Exception as e: bad.append(f"{n}: {e}")
check("all_json_valid", not bad, "; ".join(bad[:5]))

def resolve_tex(t):
    if ":" in t: ns, tp = t.split(":", 1)
    else: ns, tp = "minecraft", t
    return f"assets/{ns}/textures/{tp}.png"

# block models: UV rule + from/to sanity + texture refs
uv_bad, tex_missing, elem_info = [], [], {}
block_models = [n for n in names if "/models/block/" in n and n.endswith(".json")]
for n in block_models:
    model = json.loads(z.read(n).decode("utf-8"))
    for el in model.get("elements", []):
        for v in list(el.get("from", [])) + list(el.get("to", [])):
            if not (-16 <= v <= 32): uv_bad.append(f"{n} from/to={v}")
        for face in el.get("faces", {}).values():
            for v in face.get("uv", []):
                if not (0 <= v <= 16): uv_bad.append(f"{n} uv={v}")
    for t in model.get("textures", {}).values():
        if t.startswith("#"): continue
        p = resolve_tex(t)
        if p not in name_set and not t.startswith("minecraft:"): tex_missing.append(f"{n} -> {p}")
    elem_info[n] = {"elements": len(model.get("elements", [])), "textures": model.get("textures", {})}
check("block_model_uv_0_16", not uv_bad, f"block_models={len(block_models)} " + "; ".join(uv_bad[:6]))
check("block_model_textures_exist", not tex_missing, "; ".join(tex_missing[:6]))

# item models texture refs (skip parents that are block models handled above)
item_tex_missing = []
item_stems = set()
for n in names:
    if "/models/item/" in n and n.endswith(".json"):
        stem = n.split("/")[-1][:-5]; item_stems.add(stem)
        model = json.loads(z.read(n).decode("utf-8"))
        for t in model.get("textures", {}).values():
            p = resolve_tex(t)
            if p not in name_set and not t.startswith("minecraft:"): item_tex_missing.append(f"{n} -> {p}")
check("item_model_textures_exist", not item_tex_missing, "; ".join(item_tex_missing[:6]))

# blockstates -> models exist
bs_missing = []
block_stems = set()
for n in names:
    if "/blockstates/" in n and n.endswith(".json"):
        block_stems.add(n.split("/")[-1][:-5])
        bs = json.loads(z.read(n).decode("utf-8"))
        for var in bs.get("variants", {}).values():
            mr = var.get("model", "")
            if ":" in mr:
                ns, mp = mr.split(":", 1)
                if f"assets/{ns}/models/{mp}.json" not in name_set: bs_missing.append(f"{n} -> {mr}")
check("blockstate_models_exist", not bs_missing, "; ".join(bs_missing[:6]))

# loot tables: mod items referenced must have item model or be block item
loot_missing = []
for n in names:
    if "/loot_tables/blocks/" in n and n.endswith(".json"):
        lt = json.loads(z.read(n).decode("utf-8"))
        for pool in lt.get("pools", []):
            for e in pool.get("entries", []):
                nm = e.get("name", "")
                if nm.startswith(modid + ":"):
                    item_name = nm.split(":", 1)[1]
                    if item_name not in item_stems and item_name not in block_stems:
                        loot_missing.append(f"{n} -> {nm} (no item/block model)")
check("loot_table_refs_have_models", not loot_missing, "; ".join(loot_missing[:6]))

# recipes
recipe_info = []
for n in sorted(names):
    if n.startswith("data/") and "/recipes/" in n and n.endswith(".json"):
        r = json.loads(z.read(n).decode("utf-8"))
        pat = r.get("pattern", [])
        widths = {len(row) for row in pat}
        ings = [v.get("item", "?") for v in r.get("key", {}).values()]
        res = r.get("result", {}).get("item", "?")
        recipe_info.append({"recipe": n.split("/")[-1], "widths": sorted(widths), "ingredients": ings, "result": res})
check("recipe_patterns_consistent", all(len(r["widths"]) == 1 for r in recipe_info), str([(r["recipe"], r["widths"]) for r in recipe_info]))
mod_recipe_results = {r["result"].split(":",1)[1] for r in recipe_info if r["result"].startswith(modid + ":")}
check("recipe_results_have_item_models", all(x in item_stems or x in block_stems for x in mod_recipe_results),
      f"results={sorted(mod_recipe_results)} item_models={sorted(item_stems)}")

# lang parity + coverage of registry names (item/block model stems)
langs = {}
for n in names:
    if "/lang/" in n and n.endswith(".json"):
        langs[n.split("/")[-1]] = set(json.loads(z.read(n).decode("utf-8")).keys())
en = langs.get("en_us.json", set())
parity_detail = {k: (len(v), sorted(en - v) if k != "en_us.json" else []) for k, v in langs.items()}
all_parity = all(not v[1] for v in parity_detail.values())
check("lang_key_parity_vs_en", all_parity, str(parity_detail))
needed = {f"item.{modid}.{s}" for s in item_stems if s not in block_stems} | {f"block.{modid}.{s}" for s in block_stems}
missing_en = sorted(needed - en)
check("lang_en_covers_registry_names", not missing_en, f"missing_in_en={missing_en} needed={sorted(needed)}")

fails = [c for c in checks if c["result"] == "FAIL"]
out = {"modid": modid, "version": ver.group(1) if ver else "?", "checks": checks,
       "summary": {"total": len(checks), "pass": len(checks) - len(fails), "fail": len(fails)},
       "details": {"block_models": elem_info, "recipes": recipe_info, "langs": {k: sorted(v) for k, v in langs.items()},
                   "item_models": sorted(item_stems), "blocks": sorted(block_stems)}}
print(f"\nSUMMARY: {out['summary']['pass']}/{out['summary']['total']} PASS, {out['summary']['fail']} FAIL")
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
sys.exit(1 if fails else 0)
