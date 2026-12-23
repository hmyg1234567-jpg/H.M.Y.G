#!/usr/bin/env python3
"""Build single-file Arabic RTL HTML report for mod #46 from QA JSON results + preview images (base64)."""
import base64, json, os, html

ROOT = "/home/user/H.M.Y.G/work/46_waystone"
verify = json.load(open(f"{ROOT}/qa/verify_results.json", encoding="utf-8"))
assets = json.load(open(f"{ROOT}/qa/assets_results.json", encoding="utf-8"))

def b64img(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()

img_items = b64img(f"{ROOT}/previews/items_sheet.png")
img_crys = b64img(f"{ROOT}/previews/crystal_texture.png")
img_icon = b64img(f"{ROOT}/previews/icon_256.png")

harness_rows = [
    ("item_waystone_kit", "PASS", "com.hmyg.waystone.WaystoneForgeMod$WaystoneKitItem"),
    ("item_warp_tablet", "PASS", "com.hmyg.waystone.WaystoneForgeMod$WarpTabletItem"),
    ("item_recall_scroll", "PASS", "com.hmyg.waystone.WaystoneForgeMod$RecallScrollItem"),
    ("mod_namespace_item_count", "PASS", "3"),
    ("recipe_waystone_kit", "PASS", "present output=hmyg_waystone_pad:waystone_kit"),
    ("recipe_warp_tablet", "PASS", "present output=hmyg_waystone_pad:warp_tablet"),
    ("recipe_recall_scroll", "PASS", "present output=hmyg_waystone_pad:recall_scroll"),
    ("total_recipes_loaded", "PASS", "862"),
    ("obelisk_blocks_resolvable", "PASS", "chiseled_stone_bricks / polished_blackstone_bricks / sea_lantern / lodestone = true"),
    ("global_waystones_empty_at_boot", "PASS", "size=0"),
    ("channel_nonnull", "PASS", "SimpleChannel"),
]
def rows_runtime():
    out = ""
    for n, r, v in harness_rows:
        out += f"<tr><td dir='ltr'>{html.escape(n)}</td><td class='pass'>{r}</td><td dir='ltr'>{html.escape(v)}</td></tr>\n"
    return out

def rows_assets():
    out = ""
    for c in assets["checks"]:
        cls = "pass" if c["result"] == "PASS" else "fail"
        out += f"<tr><td dir='ltr'>{html.escape(c['check'])}</td><td class='{cls}'>{c['result']}</td><td>{html.escape(c['detail'])}</td></tr>\n"
    return out

def rows_client_refs():
    out = ""
    for r in verify["client_only_or_absent"]:
        out += f"<tr><td dir='ltr'>{html.escape(r['owner'])}</td><td dir='ltr'>{html.escape(r['name'])}</td><td dir='ltr'>{html.escape(r['desc'])}</td></tr>\n"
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
ul{margin:6px 0}
"""

html_doc = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head><meta charset="utf-8"><title>تقرير QA — #46 Waystone Pad</title><style>{css}</style></head>
<body>
<h1>تقرير فحص واعتماد — مود #46: H.M.Y.G 3D Teleport Waystones</h1>
<p><span class="badge">الحكم: PASS (خادم + ساكن) — بانتظار اعتمادك</span></p>
<div class="card">
<b>الملف:</b> <code>46_hmyg_waystone_pad-forge-1.16.5-3.0.0.jar</code> | <b>الحجم:</b> 31,268 بايت |
<b>SHA-256:</b> <code>6f8401d3402d6cc7de4061b2c63ce07b9a6b3173a59a6ce789c95c9343102f21</code><br>
<b>Mod ID:</b> <code>hmyg_waystone_pad</code> | <b>الإصدار:</b> 3.0.0 (لم يُعدَّل الكود — لا حاجة لإصدار جديد) |
<b>Forge:</b> <code>[36,)</code> | <b>Minecraft:</b> <code>[1.16.5,1.17)</code><br>
<b>Google Drive ID:</b> <code>17YxqPZpw4oXYtMr9SO8KWxabLnRdLLYK</code>
</div>

<h2>١) بيئة الاختبار — تكييفات موثقة بصدق</h2>
<div class="card warn">
<ul>
<li>هذه جلسة جديدة: الريبو فارغ والمسارات السابقة (<code>/home/user/.cache/hmyg_ports</code>) غير موجودة، فتم جلب المود من Google Drive، وجلب <b>Java 1.8.0_181</b> و<b>Forge 1.16.5-36.2.22</b> من GitHub/npm mirrors (الحزم الرسمية محجوبة في بيئة الـ sandbox).</li>
<li>الاختبار الحي تم على <b>Dedicated Server</b> حقيقي (Forge 36.2.22 + MCP 20210115.111550) بدل عميل Xvfb: لا يوجد X server/LWJGL في البيئة، لذا <b>لا توجد لقطات شاشة ولا فيديو داخل اللعبة</b> — لم يتم اختلاق أي صورة.</li>
<li>كود العرض العميل (<code>ClientOnly</code>: الكريستال العائم + HUD) تم التحقق منه ساكناً فقط (انظر القسم ٤). كل ما عدا ذلك اختُبر حياً فعلياً داخل الخادم.</li>
<li>فرق إصدار Forge (36.2.22 للاختبار مقابل 36.2.42 المستهدف) لا يؤثر على أسماء SRG في خط 1.16.5 — وتم التحقق ضد ملفات الـ runtime المُرقّعة فعلياً.</li>
</ul>
</div>

<h2>٢) جرد الـ JAR وطريقة عمل المود (من البايت كود)</h2>
<div class="card">
<ul>
<li><b>10 classes</b> (Java 8 — major 52): <code>WaystoneForgeMod</code> + <code>WaystoneKitItem</code> + <code>WarpTabletItem</code> + <code>RecallScrollItem</code> + <code>SyncMsg</code> + <code>CycleMsg</code> + <code>ClientOnly</code> + <code>WaystoneNode</code> + <code>WaystoneCrystalMesh</code> + <code>ForgeMech_hmygwaystonepad</code>.</li>
<li><b>لا يوجد بلوك خاص بالمود</b> (لا blockstates ولا models/block): أداة <code>waystone_kit</code> تبني مسلّة من بلوكات فانيلا — قاعدة <code>chiseled_stone_bricks</code>، جسم <code>polished_blackstone_bricks</code>، قمة <code>sea_lantern</code>، و<code>lodestone</code> — ثم تسجّل العقدة في <code>GLOBAL_WAYSTONES</code> وترسل <code>SyncMsg</code> لكل اللاعبين.</li>
<li><code>warp_tablet</code>: كليك يمين ينتقل للعقدة المفهرسة في NBT الخاص بالعنصر. <code>recall_scroll</code>: ينتقل لأول عقدة ويُستهلك (إلا في Creative).</li>
<li>مفتاح <code>J</code> يرسل <code>CycleMsg</code> فالخادم يبدّل الفهرس ويعرض رسالة. العميل يرسم HUD (الوجهة + المسافة) وكريستالاً ثلاثي الأبعاد دوّاراً فوق كل عقدة (<code>RenderWorldLastEvent</code> + شبكة مخصصة <code>WaystoneCrystalMesh</code> مع <code>sin/cos</code> ووقت العالم).</li>
<li>3 وصفات كرافتينج 3×3، و3 ملفات لغة (<code>en_us</code> + <code>ar_eg</code> + <code>ar_sa</code>) بـ 12 مفتاحاً لكل ملف.</li>
</ul>
</div>

<h2>٣) معاينات التكستر (مكبّرة بأقرب جار — ليست لقطات لعبة)</h2>
<p>من اليسار: حقيبة المسلّة، لوح النقل، لفافة العودة. الخلفية الشبكية = شفافية حقيقية في ملفات PNG ‏(16×16).</p>
<img class="prev" src="{img_items}" alt="item textures">
<table><tr><th style="width:50%">تكستر الكريستال العائم (entity)</th><th>أيقونة المود</th></tr>
<tr><td><img class="prev" src="{img_crys}" alt="crystal texture"></td>
<td><img class="prev" src="{img_icon}" alt="mod icon"></td></tr></table>

<h2>٤) فحص توافق SRG مقابل Runtime Forge الفعلي</h2>
<p>تم استخراج كل مرجع <code>net.minecraft*</code>/<code>net.minecraftforge*</code>/<code>com.mojang*</code> (172 مرجعاً فريداً) والتحقق من حله داخل ملفات Forge 1.16.5 المُرقّعة (<code>forge-...-server.jar</code> أولاً ثم <code>server-...-srg.jar</code> ثم universal وكل المكتبات)، مع تتبع الوراثة والواجهات:</p>
<table>
<tr><th>النتيجة</th><th>العدد</th></tr>
<tr><td class="pass">RESOLVED</td><td>{len(verify['resolved'])}</td></tr>
<tr><td class="fail">UNRESOLVED (أخطاء حقيقية)</td><td>{len(verify['unresolved'])}</td></tr>
<tr><td>CLIENT-ONLY (غير موجودة في جار الخادم بطبيعتها)</td><td>{len(verify['client_only_or_absent'])}</td></tr>
</table>
<p>ملاحظة دقيقة: المرجع <code>PacketBuffer.func_218666_n()String</code> غير موجود في جار SRG الخام لكنه موجود في الجار المُرقّع من Forge — أي أن المود صحيح على الـ runtime الحقيقي، والجار المرقّع هو المرجع الحاسم.</p>
<p>المراجع العشرة الخاصة بالعميل (تعمل خلف <code>DistExecutor</code> فلا تُلمس على الخادم المخصص):</p>
<table><tr><th>الكلاس</th><th>العضو</th><th>الوصف</th></tr>{rows_client_refs()}</table>

<h2>٥) فحص الأصول (Assets) — {assets['summary']['pass']}/{assets['summary']['total']}</h2>
<table><tr><th>الفحص</th><th>النتيجة</th><th>التفاصيل</th></tr>{rows_assets()}</table>
<p>قاعدة UV ‏(0..16): لا توجد موديلات بلوكات في هذا المود أصلاً — القاعدة مُتحققة فراغاً (المسلّة من بلوكات فانيلا ذات تكسترها الأصلي).</p>

<h2>٦) الاختبار الحي داخل خادم Forge 1.16.5 (إقلاع حقيقي + QA harness)</h2>
<p>إقلاعان كاملان: بدون harness ‏(Done في 27.1 ثانية، خروج نظيف) ومع harness ‏(Done في 28.6 ثانية). الـ harness المؤقت <code>hmyg_qa46</code> فحص السجلّات والوصفات لحظة <code>FMLServerStartingEvent</code> ثم حُذف من <code>mods/</code> فور انتهاء الاختبار:</p>
<table><tr><th>الفحص</th><th>النتيجة</th><th>القيمة الفعلية من اللوج</th></tr>{rows_runtime()}</table>
<div class="card">
<b>أدلة الإقلاع:</b> <code>Reloading ResourceManager: ..., 46_hmyg_waystone_pad-forge-1.16.5-3.0.0.jar</code> —
<code>Done (28.637s)! For help, type "help"</code> — <code>[Server] HMYG_QA_SERVER_BOOTED</code> — إيقاف نظيف مع حفظ العوالم الثلاثة. لا <code>NoSuchMethodError</code> ولا <code>NoSuchFieldError</code> ولا كراش. (الـ <code>SSLHandshakeException</code> الوحيد في اللوج خاص بمحاولة اتصال Mojang الخارجية المحجوبة في الـ sandbox ولا علاقة له بالمود.)
</div>

<h2>٧) قيود معروفة وملاحظات تصميم (ليست أخطاء كراش)</h2>
<div class="card warn"><ul>
<li><b>عدم الحفظ:</b> <code>GLOBAL_WAYSTONES</code> قائمة ساكنة في الذاكرة — تُفقد عند إعادة تشغيل الخادم، ومشتركة بين جميع اللاعبين والأبعاد (الانتقال يتم داخل بُعد اللاعب الحالي دون تغيير البُعد).</li>
<li><b>تبويب الإبداع:</b> مفتاح <code>itemGroup.hmyg_waystone_pad</code> في ملفات اللغة غير مستخدم — العناصر الثلاثة في تبويب <code>MISC</code> الافتراضي.</li>
<li><b>تصيير العميل غير مُختبَر حياً:</b> الكريستال العائم وHUD يعتمدان على كود عميل لم يُشغَّل في هذه البيئة (لا Xvfb)؛ تم التحقق ساكناً من شبكة المراجع وأسماء SRG فقط.</li>
<li><b>ForgeMech المشترك:</b> كل مودات H.M.Y.G تحمل كلاس الحارس نفسه (مراجع لمودات شقيقة مثل الطوارئ/المصعد). عند تركيب كل المودات معاً في المرحلة النهائية يجب فحص عدم تكرار آثاره — يُرحَّل للفحص الشامل الأخير.</li>
</ul></div>

<h2>٨) الخلاصة والخطوة التالية</h2>
<div class="card">
<p><b>النتيجة النهائية:</b> المود سليم للتسجيل والوصفات والخادم — <b>11/11 فحص حي، 12/12 فحص أصول، 0 أخطاء SRG حقيقية من 172 مرجعاً</b>. لم يُجرَ أي تعديل على الكود فلا حاجة لرقم إصدار جديد؛ النسخة الحالية <code>3.0.0</code> هي المرشحة للاعتماد.</p>
<p><b>بانتظار قرارك:</b> الاعتماد ← يُضاف المود للأرشيف المعتمد ويبدأ العمل على <b>#47 hmyg_world_farms</b>. عند رغبتك في إصلاح قيود القسم ٧ لاحقاً يمكن إصدار <code>3.1.0</code> (حفظ العقد في NBT العالم + تبويب مخصص).</p>
<p style="font-size:13px;color:#bbb">أدلة كاملة في الريبو: <code>work/46_waystone/qa/</code> (نتائج JSON، لوجات الخادم، سكربتات التحقق والـ harness) — والـ harness المؤقت حُذف من مجلد المودات كما هو منصوص.</p>
</div>
</body></html>
"""

out_path = f"{ROOT}/REPORT_46_waystone_pad.html"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html_doc)
print("wrote", out_path, os.path.getsize(out_path), "bytes")
