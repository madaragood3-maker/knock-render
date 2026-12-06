القرية بلا ظلال  (The Village Without Shadows)  -  مشروع جاهز بنفس صيغة projects/knock
9:16 ، 720x960 ، 30 إطارًا ، نحو 45-60 ثانية حسب تسجيلك ، كلمات عربية على الشاشة ، 39 لقطة.

الملفات
  script.txt          النص كما يُقرأ (الصقه في ElevenLabs كما هو، كل جملة في سطر)
  cast.json           الشخصيات: narrator (الراوي) ، shade (ظله الأسود) ، elder (كبير القرية) ، hostMan ، hostWoman ، boy
  sheet.json          ورقة وجوه الشخصيات (للمعاينة)
  make_story.py       يولّد story.json: كل لقطة تبدأ عند كلمة من النص، والفهرس يُحسب من script.txt بالدالة ix("كلمة") فلا يتأخر لو عدّلت النص
  make_words.py       توقيت احتياطي (من فواصل الصوت) إن لم يعمل المحاذي
  make_est_words.py   توقيت تقديري بلا تسجيل، لتجربة البناء فقط

الخطوات (من مجلد المشروع الرئيسي blocky-studio)
  0) مرة واحدة:   npm install      و      python -m venv .venv ; .venv/bin/python -m pip install -r requirements.txt
  1) سجّل الصوت من script.txt في ElevenLabs (مثلًا Abdullah Saadoun) واحفظه:
        projects/shadowless/audio/narration.wav        (لو كان mp3:  ffmpeg -i x.mp3 -ac 1 -ar 44100 narration.wav)
  2) توقيت الكلمات (لغة عربية):
        python scripts/align_ar.py projects/shadowless/audio/narration.wav projects/shadowless/script.txt projects/shadowless/words.json
        (للّهجة الثقيلة: set WHISPER_MODEL=medium قبل الأمر.  وإن تعذّر تنزيل النموذج:  python projects/shadowless/make_words.py)
  3) القصة:           python projects/shadowless/make_story.py
  4) البناء والتحقق:  npx tsx scripts/build-video.ts projects/shadowless      (يكتب final.json و sounds.json)
  5) مزج الصوت:       python scripts/mix_audio.py projects/shadowless/audio/narration.wav projects/shadowless/words.json public/audio/shadowless.wav --sounds projects/shadowless/sounds.json
  6) (اختياري) لوحة اللقطات قبل الريندر الكامل:
        npx tsx scripts/storyboard.ts projects/shadowless
        npx remotion render src/index.ts Final out/shadowless_board --props=projects/shadowless/storyboard.json --sequence --image-format=jpeg --gl=angle
        python scripts/board_sheet.py projects/shadowless out/shadowless_board out/shadowless_storyboard.jpg
  7) الريندر:         render_shadowless.bat  (ويندوز)   أو   bash render_shadowless.sh   ->  out/shadowless.mp4
        لو الصورة سوداء أو بطيئة: غيّر --gl=angle إلى --gl=swangle في ملف الريندر.

فكرة الإخراج (الظل هو الرعب)
  * مشاهد النهار: قرية رملية مضيئة بلا أي ظلال: ضوء الشمس مطفأ الظل (shadow:false) وكل أهل القرية contactShadow=0. الراوي وحده عنده ظل تحت قدميه (0.9)،
    ولقطة القدمين (04_feet) تُظهر ذلك: له ظل وهم بلا ظل. في الصباح الأخير (38_noshadow) يرجع نفس اللقطة وقد اختفى ظله.
  * "ظلي يمشي معي لحاله": شخصية سوداء كاملة (shade) تمشي بجانبه، ثم تركض نحو البئر (runLeaning) وتقفز (armsUp) وتختفي مع صوت splash.
  * الليل: شارع بمواقد (fireStreet) ثم ساحة بمشاعل (fireCourtyard) وفي وسطها البئر (props)، وأهل القرية حولها بوجوه stunned/blank.
  * كل لقطة بصوت: whoosh عند القصّات السريعة، riser قبل الصدمات (lead)، money عند "بعناها"، splash/drip للبئر، crowd_cheer تحت الضحك، transition عند تغيّر الزمن.

ما تغيّر عن knock
  * scripts/align_ar.py: محاذاة عربية (تطبيع الهمزات والتشكيل، لغة ar).  عدّ الكلمات مطابق لـ make_story.py.
  * render_shadowless.bat / .sh.
ملاحظات
  * التحقق هنا تمّ بالمدقق الأصلي (scripts/build-video.ts مع zod): 39 لقطة، 90 كلمة، 67 صوتًا، بلا أخطاء. لكنّي لم أرَ الصورة نفسها (لا يوجد three/remotion هنا)،
    فراجع لوحة اللقطات (الخطوة 6) قبل الريندر الكامل. أحتمل تعديل مواقع الكاميرا فقط لو بدا أي إطار فارغًا أو قريبًا جدًا.
