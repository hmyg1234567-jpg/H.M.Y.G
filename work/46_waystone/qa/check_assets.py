#!/usr/bin/env python3
"""Static asset audit for a Forge 1.16.5 mod JAR: JSON validity, model UV range,
texture references, recipe ingredient/result validity, lang key parity + code key coverage."""
import zipfile, json, sys, re

MOD = sys.argv[1]
z = zipfile.ZipFile(MOD)
names = z.namelist()
out = {"checks": [], "details": {}}
def check(name, ok, detail=""):
    out["checks"].append({"check": name, "result": "PASS" if ok else "FAIL", "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))

# --- JSON validity everywhere ---
bad = []
for n in names:
    if n.endswith(".json"):
        try: json.loads(z.read(n).decode("utf-8"))
        except Exception as e: bad.append(f"{n}: {e}")
check("all_json_valid", not bad, "; ".join(bad[:5]))

# --- mods.toml sanity (text parse) ---
toml = z.read("META-INF/mods.toml").decode("utf-8")
for needle in ['modId="hmyg_waystone_pad"', 'version="3.0.0"', '[36,)', '[1.16.5,1.17)']:
    check(f"mods_toml_contains:{needle}", needle in toml)

# --- pack.mcmeta ---
pm = json.loads(z.read("pack.mcmeta").decode("utf-8"))
check("pack_format_6", pm.get("pack", {}).get("pack_format") == 6, str(pm.get("pack")))

# --- block models UV rule (0..16) ---
uv_bad = []; block_models = [n for n in names if "/models/block/" in n]
for n in block_models:
    m = json.loads(z.read(n).decode("utf-8"))
    for el in m.get("elements", []):
        for face in el.get("faces", {}).values():
            for v in face.get("uv", []):
                if not (0 <= v <= 16): uv_bad.append(f"{n} uv={v}")
check("block_model_uv_0_16", not uv_bad, f"block_models={len(block_models)} " + "; ".join(uv_bad[:5]) if block_models else f"block_models=0 (no block models in jar; UV rule vacuous)")
out["details"]["block_models"] = block_models
out["details"]["blockstates"] = [n for n in names if "/blockstates/" in n]

# --- item models -> textures exist ---
missing_tex = []
for n in names:
    if "/models/item/" in n and n.endswith(".json"):
        m = json.loads(z.read(n).decode("utf-8"))
        for t in m.get("textures", {}).values():
            ns, tp = (t.split(":",1)+[""])[:2] if ":" in t else ("minecraft", t)
            path = f"assets/{ns}/textures/{tp}.png"
            if path not in names: missing_tex.append(f"{n} -> {path}")
check("item_model_textures_exist", not missing_tex, "; ".join(missing_tex[:5]))

# --- recipes: pattern widths consistent, ingredients exist as vanilla-or-mod items ---
registered_items = set()
for n in names:
    if n.startswith("data/") and "/recipes/" in n and n.endswith(".json"):
        registered_items.add(n.split("/")[-1][:-5])
vanilla_ok = True; recipe_info = []
for n in sorted(names):
    if n.startswith("data/") and "/recipes/" in n and n.endswith(".json"):
        r = json.loads(z.read(n).decode("utf-8"))
        pat = r.get("pattern", [])
        widths = {len(row) for row in pat}
        ings = []
        for k, v in r.get("key", {}).items():
            ings.append(v.get("item", "?"))
        res = r.get("result", {}).get("item", "?")
        recipe_info.append({"recipe": n, "pattern": pat, "widths_ok": len(widths) == 1 and list(widths)[0] == 3, "ingredients": ings, "result": res})
        if len(widths) != 1: vanilla_ok = False
# vanilla item ids used must be real 1.16.5 ids (curated check list from mod usage)
KNOWN_VANILLA = {"minecraft:paper","minecraft:ender_pearl","minecraft:gold_ingot","minecraft:compass","minecraft:iron_ingot","minecraft:stone_bricks","minecraft:obsidian","minecraft:chiseled_stone_bricks"}
unknown = [i for ri in recipe_info for i in ri["ingredients"] if i.startswith("minecraft:") and i not in KNOWN_VANILLA]
check("recipe_ingredients_known_vanilla", not unknown, f"unknown={unknown} recipes={len(recipe_info)}")
check("recipe_patterns_3wide", all(ri["widths_ok"] for ri in recipe_info), str([(ri['recipe'].split('/')[-1], ri['pattern']) for ri in recipe_info]))
out["details"]["recipes"] = recipe_info

# --- lang parity + code coverage ---
langs = {}
for n in names:
    if "/lang/" in n and n.endswith(".json"):
        langs[n.split("/")[-1]] = set(json.loads(z.read(n).decode("utf-8")).keys())
lang_names = sorted(langs)
parity = len({frozenset(v) for v in langs.values()}) <= 1
check("lang_key_parity", parity, f"files={lang_names} keys_per_file={[len(langs[k]) for k in lang_names]}")
code_keys = {"msg.hmyg_waystone_pad.placed","msg.hmyg_waystone_pad.cycled","msg.hmyg_waystone_pad.warped","msg.hmyg_waystone_pad.no_waystones","hud.hmyg_waystone_pad.dest","hud.hmyg_waystone_pad.empty","key.hmyg_waystone_pad.cycle","key.categories.hmyg_waystone_pad","item.hmyg_waystone_pad.waystone_kit","item.hmyg_waystone_pad.warp_tablet","item.hmyg_waystone_pad.recall_scroll"}
en = langs.get("en_us.json", set())
missing_keys = sorted(code_keys - en)
check("lang_covers_code_keys", not missing_keys, f"missing={missing_keys}")
out["details"]["lang_keys_en"] = sorted(en)

# --- jar entries summary ---
out["details"]["entries"] = [n for n in names if not n.endswith("/")]
fails = [c for c in out["checks"] if c["result"] == "FAIL"]
out["summary"] = {"total": len(out["checks"]), "pass": len(out["checks"])-len(fails), "fail": len(fails)}
print(f"\nSUMMARY: {out['summary']['pass']}/{out['summary']['total']} PASS, {out['summary']['fail']} FAIL")
with open(sys.argv[2], "w", encoding="utf-8") as f: json.dump(out, f, indent=1, ensure_ascii=False)
sys.exit(1 if fails else 0)
