# رسومات من القرآن من السحابة — رسمتين كل خميس

Claude بيكتب `factory/art/<name>.py` بس (name حروف إنجليزي صغيرة). نص الآية والصوت والتوقيت والكابشن المصنع بيجيبهم من Quran.com. **ممنوع أي نص ديني في الملف.**

## قواعد رامي
- ممنوع رسم أي نبي أو صحابي أو أي شخص، ولا إيد ولا وش ولا ظل إنسان. حيوانات وطبيعة وأشياء بس.
- العنوان فوق = أول كلمات الآية (`open_words`). مفيش جملة من عندنا ولا إعجاز عددي.
- كل دفعة: رسمة خطوط رفيعة، ورسمة «دهبي مجسّم» (`"style": "gold3d"`).
- عنصر واحد واضح في النص + تفصيلة بتتحرك بعد الرسم. خطوط ناعمة، ومساحة فاضية. أحلى من اللي قبلها (بص على آخر 3 صور في art/art-*.jpg).
- رسمة من الصفر، ممنوع نقل رسمة حد. وممنوع شكل يشبه نوتة موسيقية أو صليب أو شعار.
- الترتيب المتفق عليه: الليل (92:1)، الرياح اللواقح (15:22)، النحل 16:8 (الخيل والبغال)، وبعدهم اختار آية قصيرة فيها طبيعة أو حيوان مش موجودة في art/index.json. الفراش (101:4) مؤجلة. الآية ≤ 25 كلمة، والأحسن ≤ 12.

## الملف
```python
META = {"key": "15:22", "title": "الرياح اللواقح", "icon": "🌬️", "open_words": 2}   # + "style": "gold3d" للمجسّم
def draw():               # يرجّع قايمة عناصر، كل واحد معدّي على seq/together بتوقيت 0..1
def fx(ctx, t, done):     # حركة كل فريم؛ done=None أثناء الرسم. يرجّع {grp: (زاوية, dx, dy)}
```
صندوق الرسم 1000×800 (الأرض حوالي y=720). كل دوال store/make_art.py متاحة من غير import: S, D, F, seq, together, cubic, quad, arc, chain, outline, _blob, _nleaf, _tuft, _herb, _star4, _star_pts, _gstar, _flower, _sprout, _pivot, sky, sea, crescent, sparkles, soft_glow, GOLD, LIGHT, math, cairo. اقرا مثالين: factory/art/layl.py (رفيع) ودالة samaa في make_art.py (مجسّم).
تحذيرات من التجربة: أي مساحة شفافة كبيرة في fx بتتحول لمربع باين (استخدم soft_glow بس). وأعلى نقطة تبقى y ≥ 45 علشان ماتلمسش العنوان.

## المراجعة بالعين (إجباري قبل الرفع)
`pip install --break-system-packages -q pillow numpy pycairo` وبعدها من فولدر factory: `python3 art.py --local <name> --text "<text_uthmani من رد https://api.quran.com/api/v4/verses/by_key/{آية}?fields=text_uthmani بـ WebFetch، بالحرف>"` ← Read لـ preview/art-<name>.jpg و preview/art-<name>-frames.jpg. راجع: العنصر واضح من أول نظرة؟ مفيش خط طاير أو مقطوع؟ مفيش مربع باين؟ مفيش حاجة شبه إنسان؟ مش لامس العنوان أو البرواز؟ أحلى من اللي فاتوا؟ صلّح وأعد لحد ما تبقى راضي.
`"preview": True` في META = تجربة بتتحط في factory/preview ومابتدخلش التطبيق.
النتيجة في factory/art_done.json: ok / reject / error.
