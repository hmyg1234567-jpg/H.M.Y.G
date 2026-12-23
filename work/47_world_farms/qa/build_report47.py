#!/usr/bin/env python3
"""Build single-file Arabic RTL HTML report for mod #47 (fixed jar 3.0.1) from QA JSON results."""
import base64, json, os, html

ROOT = "/home/user/H.M.Y.G/work/47_world_farms"
verify = json.load(open(f"{ROOT}/verify_results.json", encoding="utf-8"))
assets_fixed = json.load(open(f"{ROOT}/assets_results_fixed.json", encoding="utf-8"))
assets_orig = json.load(open(f"{ROOT}/assets_results.json", encoding="utf-8"))

def b64img(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()

img_caps = b64img(f"{ROOT}/previews/capsules_sheet.png")
img_block = b64img(f"{ROOT}/previews/block_texture.png")

harness_rows = [
    ("item_capsule_iron_farm", "PASS", "FarmCapsuleItem"),
    ("item_capsule_xp_farm", "PASS", "FarmCapsuleItem"),
    ("item_capsule_sugarcane_farm", "PASS", "FarmCapsuleItem"),
    ("item_capsule_forest_farm", "PASS", "FarmCapsuleItem"),
    ("item_capsule_wheat", "PASS", "net.minecraft.item.Item (plain)"),
    ("item_capsule_redstone", "PASS", "net.minecraft.item.Item (plain)"),
    ("item_farm_collector", "PASS", "BlockItem"),
    ("namespace_item_count", "PASS", "7"),
    ("block_farm_collector", "PASS", "MsgBlock · nsBlocks=1"),
    ("recipe_capsule_wheat", "PASS", "output=hmyg_world_farms:capsule_wheat"),
    ("recipe_capsule_redstone", "PASS", "output=hmyg_world_farms:capsule_redstone"),
    ("recipe_farm_collector", "PASS", "output=hmyg_world_farms:farm_collector"),
    ("saveddata_dragon_flag_fresh", "PASS", "instance=true dragonDefeated=false"),
    ("tab_and_expansion_block", "PASS", "TAB + FARM_COLLECTOR non-null"),
    ("command_hmygfarms_registered", "PASS", "child=LiteralCommandNode"),
]
def rows_runtime():
    return "".join(f"<tr><td dir='ltr'>{html.escape(n)}</td><td class='pass'>{r}</td><td dir='ltr'>{html.escape(v)}</td></tr>\n" for n, r, v in harness_rows)

def rows_assets(data):
    out = ""
    for c in data["checks"]:
        cls = "pass" if c["result"] == "PASS" else "fail"
        out += f"<tr><td dir='ltr'>{html.escape(c['check'])}</td><td class='{cls}'>{c['result']}</td><td>{html.escape(c['detail'])}</td></tr>\n"
    return out

def rows_refs():
    out = ""
    for r in verify["client_only_or_absent"]:
        out += f"<tr><td dir='ltr'>{html.escape(r['owner'])}</td><td dir='ltr'>{html.escape(r['name'])}</td></tr>\n"
    return out

css = """
body{font-family:'Segoe UI',Tahoma,Arial,sans-serif;background:#14101f;color:#eee;margin:0;padding:20px;line-height:1.75}
h1{color:#b78cff} h2{color:#6ef3ff;border-bottom:1px solid #444;padding-bottom:6px;margin-top:34px}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:14px}
th,td{border:1px solid #4a4266;padding:7px 10px;text-align:right}
th{background:#2a2145;color:#cfc4ff}
.pass{color:#4ade80;font-weight:bold}.fail{color:#f87171;font-weight:bold}
.badge{display:inline-block;padding:4px 14px;border-radius:14px;background:#14532d;color:#86efac;font-weight:bold}
.card{background:#1e1930;border:1px solid #4a4266;border-radius:12px;padding:16px 20px;margin:14px 0}
.warn{background:#3b2f04;border-color:#a16207}
img.prev{max-width:100%;border:1px solid #4a4266;border-radius:8px;background:#222}
code{direction:ltr;background:#00000055;padding:1px 6px;border-radius:4px}
"""

html_doc = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head><meta charset="utf-8"><title>تقرير QA — #47 World Farms</title><style>{css}</style></head>
<body>
<h1>تقرير فحص واعتماد — مود #47: H.M.Y.G World Farms &amp; Vein Chop</h1>
<p><span class="badge">الحكم: PASS بعد إصلاح موارد (v3.0.1) — بانتظار اعتمادك</span></p>
<div class="card">
<b>الملف الأصلي:</b> <code>47_hmyg_world_farms-forge-1.16.5-3.0.0.jar</code> (41,137 بايت · SHA-256 <code>25267d63…a4b8</code>)<br>
<b>النسخة المُصلحة المرشحة:</b> <code>47_hmyg_world_farms-forge-1.16.5-3.0.1.jar</code> (41,450 بايت · SHA-256 <code>cc9c9852…abd0</code>)<br>
<b>Mod ID:</b> <code>hmyg_world_farms</code> | <b>Drive ID (الأصلي):</b> <code>13Kbs5fpLlnqgjn6eqUAqVEe3p2thUjXO</code>
</div>

<h2>١) ما اكتُشف وأُصلح (ساكن)</h2>
<div class="card">
<p>الفحص الأولي على الأصلي: <b>12/14</b> — فشلان فقط، كلاهما في الموارد وليس الكود:</p>
<ul>
<li><b>ترجمات عربية ناقصة:</b> أسماء 4 كبسولات (أيرون/XP/قصب/غابة) غائبة من <code>ar_eg</code> و<code>ar_sa</code>.</li>
<li><b>غياب قسم dependencies</b> في <code>mods.toml</code> (Forge يعمل بدونها لكنها ممارسة ناقصة).</li>
</ul>
<p><b>الإصلاح (3.0.1):</b> إضافة الترجمات الأربع + قسم dependencies ‏(forge <code>[36,)</code> + minecraft <code>[1.16.5,1.17)</code>) + توحيد إصدار المانيفست — <b>4 ملفات موارد فقط تغيرت، وكل الـ classes بايت-لا-بايت متطابقة</b>. إعادة الفحص: <b>14/14</b>.</p>
</div>

<h2>٢) جرد المود وآلية عمله (من البايت كود)</h2>
<div class="card"><ul>
<li><b>بلوك واحد حقيقي:</b> <code>farm_collector</code> (صندوق تجميع — كلاس <code>MsgBlock</code> يعرض رسالة عند التفاعل)، له blockstate + موديل 9 عناصر + loot-table تسقط نفسها. <b>UV من 0 إلى 16 بالكامل ✓</b> (لا خلل 0..64).</li>
<li><b>7 عناصر مسجلة:</b> 6 كبسولات + أيتم البلوك. الكبسولات الأربع الكبيرة (<code>FarmCapsuleItem</code>) تبني مزارع فورية عبر <code>FarmBuilder</code>: أيرون (قرويين+هوبرات)، XP ثلاثي العوالم (Overworld/Nether Blaze+Piglin/End Enderman)، قصب سكر (مكابس ومراقبات)، غابة — مع فحص مسافة 14 بلوكة بين المزارع وفحص تداخل المباني المحمية.</li>
<li><b>كبسولتا القمح والريدستون</b> مسجلتان كعناصر فانيلا عادية (<code>net.minecraft.item.Item</code>) دون وظيفة بناء — قابلة للتصنيع بوصفتين، وتكستراتها أيقونات بلوكات مبسطة.</li>
<li><b>بوابة التنين:</b> قتل الـ Ender Dragon يفعّل <code>DragonFarmsSavedData</code> (محفوظ فعلياً في NBT العالم مع قائمة مواقع المزارع) ويمنح اللاعب الكبسولات. الأمر <code>/hmygfarms give</code> مسجل ومشروط بهزيمة التنين أولاً.</li>
<li><b>قطع الشجرة وكسر الخام (Vein):</b> <code>TreeAndOreBreaker</code> مسجل من منشئ المود — عند كسر جذع يسقط الشجرة كاملة، والخامات (<code>_ore</code> + <code>ancient_debris</code>) تُكسَر كعروق مع فحص الحصاد ومنع التكرار (ThreadLocal). معالج عميل لمفاتيح F/Z.</li>
</ul></div>

<h2>٣) معاينات التكستر (مكبّرة — ليست لقطات لعبة)</h2>
<p>الصف العلوي: أيرون، XP، قصب سكر. السفلي: غابة، قمح (أيقونة بلوك ذهبية)، ريدستون (أيقونة حمراء). يميناً: تكستر وجه صندوق التجميع.</p>
<table><tr><td style="width:62%"><img class="prev" src="{img_caps}" alt="capsule textures"></td>
<td><img class="prev" src="{img_block}" alt="farm collector texture"></td></tr></table>

<h2>٤) فحص SRG مقابل Runtime الفعلي</h2>
<table><tr><th>النتيجة</th><th>العدد</th></tr>
<tr><td class="pass">RESOLVED</td><td>{len(verify['resolved'])}</td></tr>
<tr><td class="fail">UNRESOLVED</td><td>{len(verify['unresolved'])}</td></tr>
<tr><td>CLIENT-ONLY / مكتبة (Brigadier)</td><td>{len(verify['client_only_or_absent'])}</td></tr></table>
<table><tr><th>المرجع المؤجل للعميل/المكتبة</th><th>العضو</th></tr>{rows_refs()}</table>
<p>مراجع Brigadier الأربعة تخص مكتبة <code>brigadier</code> المرافقة لـ Forge (الأمر <code>/hmygfarms</code> ثبت تسجيله حياً أدناه)، ومرجعا <code>InputMappings</code> عميل صرف خلف معالج عميل.</p>

<h2>٥) فحص الأصول — الأصلي 12/14 ← المُصلح 14/14</h2>
<table><tr><th>الفحص</th><th>النتيجة (3.0.1)</th><th>التفاصيل</th></tr>{rows_assets(assets_fixed)}</table>

<h2>٦) الاختبار الحي (خادم Forge مخصص + harness مؤقت)</h2>
<p>إقلاع الأصلي 3.0.0: <code>Done (29.414s)</code> بلا أخطاء. وإقلاع المُصلح 3.0.1 مع الـ harness: <code>Done (29.268s)</code> — <b>15/15 PASS</b> (حُذف الـ harness من mods بعد الاختبار):</p>
<table><tr><th>الفحص</th><th>النتيجة</th><th>القيمة الفعلية</th></tr>{rows_runtime()}</table>

<h2>٧) قيود وملاحظات</h2>
<div class="card warn"><ul>
<li><b>تنفيذ البناء الفعلي غير مُشغَّل حياً:</b> بناء المزارع فعلياً (<code>FarmBuilder.buildFarm</code>) ووضع الكبسولات وقتل التنين وقطع الشجرة تتطلب لاعباً/عالماً تفاعلياً — تم التحقق من تسجيل كل شيء ومن سلامة المراجع ساكناً، لكن التنفيذ التفاعلي لم يُجرَّب (لا عميل في البيئة).</li>
<li><b>كود ميت:</b> <code>RamDiagItem</code> (تشخيص RAM) موجود ككلاس لكنه غير مسجل إطلاقاً (لا أيتم ولا لغة له) — غير ضار.</li>
<li><b>مسار ويندوز ثابت:</b> حزمة التوسعة تنشئ مجلد <code>D:\\HMYG_Data\\hmyg_world_farms</code> — على لينكس يظهر كمجلد غريب الاسم في مجلد التشغيل (غير ضار).</li>
<li><b>ForgeMech المشترك</b> بين مودات H.M.Y.G — فحص تكرار آثاره مؤجل للمرحلة النهائية الشاملة.</li>
<li>أسماء الكبسولات الأربع الكبيرة عربية داخل <code>en_us</code> أيضاً (قرار المؤلف الأصلي — تُرك كما هو).</li>
</ul></div>

<h2>٨) الخلاصة</h2>
<div class="card">
<p><b>النتيجة:</b> النسخة المُصلحة <code>3.0.1</code> جاهزة للاعتماد: <b>SRG ‏233/233 محلول على الخادم (0 خطأ)، أصول 14/14، اختبار حي 15/15</b>. الكود لم يُلمس — الإصلاح موارد فقط.</p>
<p><b>بانتظار قرارك:</b> اعتماد 3.0.1 ← يُسجَّل معتمداً (المود 21) وننتقل لـ <b>#48 problem_recorder</b>.</p>
<p style="font-size:13px;color:#bbb">الأدلة في الريبو: <code>work/47_world_farms/</code> (نتائج JSON · لوجات الإقلاع · أدوات الفحص <code>work/qa_tools/</code>).</p>
</div>
</body></html>
"""

out_path = f"{ROOT}/REPORT_47_world_farms.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html_doc)
print("wrote", out_path, os.path.getsize(out_path), "bytes")
