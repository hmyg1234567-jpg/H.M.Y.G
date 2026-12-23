#!/usr/bin/env python3
"""Repack #47 with resource-only fixes: add missing ar lang keys + mods.toml dependencies, bump 3.0.0 -> 3.0.1.
All class/binary entries copied byte-identical. Usage: fix_jar.py <in.jar> <out.jar>"""
import zipfile, json, sys

src, dst = sys.argv[1], sys.argv[2]
zin = zipfile.ZipFile(src)
AR_ADD = {
    "item.hmyg_world_farms.capsule_iron_farm": "كبسولة فارم الأيرون (Iron Farm)",
    "item.hmyg_world_farms.capsule_xp_farm": "كبسولة فارم الـ XP (3 عوالم)",
    "item.hmyg_world_farms.capsule_sugarcane_farm": "كبسولة فارم قصب السكر",
    "item.hmyg_world_farms.capsule_forest_farm": "كبسولة فارم الغابة والأشجار",
}
DEPS = '''
[[dependencies.hmyg_world_farms]]
    modId="forge"
    mandatory=true
    versionRange="[36,)"
    ordering="NONE"
    side="BOTH"
[[dependencies.hmyg_world_farms]]
    modId="minecraft"
    mandatory=true
    versionRange="[1.16.5,1.17)"
    ordering="NONE"
    side="BOTH"
'''
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename in ("assets/hmyg_world_farms/lang/ar_eg.json", "assets/hmyg_world_farms/lang/ar_sa.json"):
            lang = json.loads(data.decode("utf-8"))
            lang.update(AR_ADD)
            data = json.dumps(lang, ensure_ascii=False, indent=2).encode("utf-8")
        elif item.filename == "META-INF/mods.toml":
            txt = data.decode("utf-8").replace('version="3.0.0"', 'version="3.0.1"')
            if "[[dependencies." not in txt:
                txt = txt.rstrip() + "\n" + DEPS
            data = txt.encode("utf-8")
        elif item.filename == "META-INF/MANIFEST.MF":
            data = data.replace(b"Implementation-Version: 2.0.0", b"Implementation-Version: 3.0.1")
        zout.writestr(item.filename, data)
print("wrote", dst)
