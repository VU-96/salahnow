"""Every word the site's own pages say, in one place.

Source of truth for tools/build-pages.py (which writes the pages) and for
check-site.py (which fails when a page no longer says it). English is the
approved 2.7.0 Google Play listing (docs/store/listings/en-US.json in the app repo), Arabic is
listings/ar.json, reusing its wording, except where marked NEW: those Arabic strings
were drafted by an AI model and are awaiting the two-model review. The Arabic
as a whole has no native-speaker review.

The name is written SalahNow (one word) in running text, in both languages.
Ids (T2, C3 ...) are the blueprint's, docs/architect/WEBSITE-2027-BLUEPRINT.md.
"""

NAME = 'SalahNow'
PLAY = 'https://play.google.com/store/apps/details?id=com.valeedlabs.salahnow'
SITE = 'https://vu-96.github.io/salahnow'
EMAIL = 'salahnowapp@gmail.com'

CSP = ("default-src 'none'; img-src 'self' data:; style-src 'self'; font-src 'self'; "
       "base-uri 'none'; form-action 'none'")

# (id, plate file stem, theme key) in chapter order
PLATES = ['now', 'privacy', 'quran', 'qibla', 'lesson', 'tracker']

T = {
 'en': {
  'title': 'SalahNow: prayer times, Qibla, Quran and lessons',
  'desc': 'Prayer times, Qibla, Quran and lessons. Free, no ads, no account, offline.',
  'og_alt': 'The Now screen of SalahNow beside its name',
  'skip': 'Skip to content',
  'lede': 'A quiet companion for the five daily prayers.',
  'support': 'It is free, with no ads, no account and no purchases, and it works offline.',
  'badge_alt': 'Get it on Google Play',
  'contents': 'Contents',
  'toc': ['Data & privacy', 'Prayer times', 'The Quran', 'Qibla', 'Learn', 'Your record', 'Made to be read'],
  'privacy': {
    'lede': 'The app has no internet permission at all.',
    'p1': 'It is not restricted or switched off; the permission is simply not in the app, so SalahNow itself cannot send anything. Google Play lists every permission an app uses on its page, under About this app, App permissions, so you need not take our word for it.',
    'p2': 'Your record, location and settings leave your phone only when you choose to send them:',
    'rows': ['a backup file you save', 'a problem report you send', 'something you share',
             "Android's phone-to-phone transfer when you set up a new phone"],
    'p3': 'No analytics, no tracking and no in-app purchases. You can report a problem from Settings, or a mistake in any source text, and you read what is sent before it goes.',
    'link': 'Read the Privacy Policy',
  },
  'prayer': [
    'Worked out on your phone from your location',
    'Eleven calculation methods, including Umm al-Qura, and both Asr opinions',
    'See where you are in the day, and how long is left',
    'Alerts when a prayer begins, a quieter one before it, and a warning before Fajr ends at sunrise',
    'Sunnah and voluntary prayers, each with what is reported about it',
    'Home-screen widgets showing the next prayer, and a Quick Settings tile',
    "The Hijri date, taken from Android's own Umm al-Qura calendar"],
  'quran': [
    'The complete Arabic text, 114 surahs and 6,236 verses, from the Tanzil Project, with an English translation published on QuranEnc.com',
    'Go to any surah, juz or page; search by name, by number such as 2:255, or in Arabic',
    'Your place is kept for you, and you can set a plan to finish the Quran by a date you choose',
    'In the English interface, the English meaning sits under each verse',
    'Memorise any surah, the whole of it or a part you choose: its verses stay hidden until you tap them, and a long surah can be practised by page or by verses'],
  'qibla': ['A compass that points only when the reading can be trusted', 'Corrected for magnetic declination', 'Masjids near your location, from OpenStreetMap, saved inside the app so the list works offline. It may be incomplete or out of date'],
  'learn': [
    'Short lessons on the pillars of Islam and the six pillars of faith, wudu and purification, prayer, fasting and Ramadan, zakat, Hajj and Umrah, the Islamic year and the two Eids, and becoming Muslim',
    'The words of the prayer in Arabic, with how to say them and their meaning',
    'What scholars agree on, and where the four schools differ. SalahNow takes no side, and each lesson names the books it rests on',
    'Report a mistake in any source text, and you read what is sent before it goes',
    'Duas and adhkar for the moments of the day, each showing its source',
    'A tasbih counter, with the words said after prayer',
    'A calendar, Ramadan times for suhoor and iftar, and a Friday reminder'],
  'record': [
    'Mark a prayer when you pray it. No scores and no pressure',
    'A prayer you missed can still be made up, and marked as prayed later',
    'Choose one small habit to keep beside a prayer on Tracker. It is extra, and never counted as missed',
    'Leave out days for menstruation, illness or any other reason; they never count against you',
    'A month at a glance, and a backup file that you keep'],
  'reading': [
    'Light and dark themes',
    'A text size setting for verses, hadith and duas',
    'A short tour of where things are when you first open the app',
    ('English and Arabic, one language at a time. The Arabic was written with the help of AI models and checked by two of them, not yet by a native speaker. If you find a mistake, please ', 'tell us')],
  'closing': 'Free. No ads. No account.',
  'links': ['Privacy Policy', 'Terms of Use', 'Contact', 'Masjid database'],
  'colophon': 'Set in Amiri, Inter and Noto Naskh Arabic.',
  'copy': '© 2026 Valeed Labs · SalahNow',
  'tm': 'Google Play and the Google Play logo are trademarks of Google LLC.',
  'captions': ['Now. Light theme.', 'Data & privacy, in Settings. Light theme.',
               'The Quran, at Al-Faatiha. Dark theme.', 'Qibla. Dark theme.',
               'A lesson page. Light theme.', 'Tracker. Light theme.'],
  'alts': [
    "The Now screen: a green header with the next prayer and the time left, then today's prayer times in a list, each with a circle to mark it.",
    'The Data & privacy page in Settings, with the headings "Nothing leaves this phone unless you send it" and "No account, no analytics, no ads".',
    "The Quran reader open at Al-Faatiha: the surah's name between two rules, then its verses in Arabic, each closed with a numbered mark.",
    'The Qibla screen: a compass ring with the Kaaba mark at the top and the words "Facing the Qibla", then the bearing, the distance to the Kaaba and "Compass trusted".',
    'A lesson page, "Shortening the prayer when travelling", page 1 of 10: a short paragraph with the book it is based on named beneath it.',
    'The Tracker screen: this week as a row of squares, then the month as rings, one for each day, with a key for Marked, Not marked and Exempt.'],
  'contact': {
    'title': 'SalahNow: Contact', 'desc': 'Contact SalahNow: a question, a privacy matter, or anything about the app.',
    'h1': 'Contact',
    'p1': 'For a question, a privacy matter, or anything about the app, write to:',
    'p2': 'You can report a problem from Settings, or a mistake in any source text, and you read what is sent before it goes.',
    'link': 'Read the Privacy Policy'},
  'nf': {'title': 'SalahNow: page not found', 'h1': 'Page not found', 'link': 'Back to SalahNow'},
  'switch_name': 'English', 'other_name': 'العربية',
 },
 'ar': {
  'title': 'SalahNow: أوقات الصلاة والقبلة والقرآن والدروس',
  'desc': 'أوقات الصلاة والقبلة والقرآن والدروس. مجاني، بلا إعلانات ولا حساب، دون إنترنت.',
  'og_alt': 'شاشة «الآن» في SalahNow بجانب اسم التطبيق',  # NEW
  'skip': 'تخطَّ إلى المحتوى',
  'lede': 'رفيق هادئ للصلوات الخمس.',
  'support': 'التطبيق مجاني، بلا إعلانات ولا حساب ولا مشتريات، ويعمل دون اتصال بالإنترنت.',
  'badge_alt': 'احصل عليه من Google Play',  # NEW
  'contents': 'المحتويات',  # NEW
  'toc': ['البيانات والخصوصية', 'أوقات الصلاة', 'القرآن', 'القبلة', 'تعلَّم', 'سجلّك', 'مُيسَّر للقراءة'],
  'privacy': {
    'lede': 'ليس في التطبيق إذن الإنترنت أصلًا.',
    'p1': 'لم نقيّده ولم نعطّله، بل الإذن غير موجود فيه، فلا يستطيع SalahNow نفسه أن يرسل شيئًا. يعرض Google Play كل إذن يستخدمه التطبيق في صفحته، ضمن «لمحة عن هذا التطبيق» ثم «أذونات التطبيق»، فلا حاجة إلى أن تصدّقنا بلا دليل.',
    'p2': 'لا يغادر هاتفك سجلُّك ولا موقعك ولا إعداداتك إلا حين تختار أنت ذلك:',
    'rows': ['ملف نسخة احتياطية تحفظه', 'تقرير مشكلة ترسله', 'شيء تشاركه',
             'النقل المباشر بين الهاتفين في أندرويد عند إعداد هاتف جديد'],
    'p3': 'لا تحليلات ولا تتبّع ولا مشتريات داخل التطبيق. يمكنك الإبلاغ عن مشكلة من الإعدادات، أو عن خطأ في أي نص مصدري، وتقرأ ما سيُرسل قبل أن يُرسل.',  # NEW (the mistake clause)
    'link': 'اقرأ سياسة الخصوصية',  # NEW
  },
  'prayer': [
    'تُحسب على هاتفك من موقعك',
    'إحدى عشرة طريقة للحساب، منها أم القرى، ورأيان في وقت العصر',
    'ترى أين أنت من اليوم وكم بقي من الوقت',
    'تنبيه عند دخول الصلاة، وتنبيه أهدأ قبلها، وتنبيه قبل أن ينتهي الفجر بالشروق',
    'السنن والنوافل، ومع كل منها ما ورد فيها',
    'أدوات على الشاشة الرئيسية تعرض الصلاة القادمة، وبلاطة في الإعدادات السريعة',
    'التاريخ الهجري من تقويم أم القرى المدمج في أندرويد'],
  'quran': [
    'النص العربي كاملًا، 114 سورة و6236 آية، من مشروع تنزيل (Tanzil)، مع ترجمة إنجليزية منشورة في QuranEnc.com',
    'انتقل إلى أي سورة أو جزء أو صفحة، وابحث بالاسم أو بالرقم مثل 2:255 أو بالعربية',
    'يحفظ لك التطبيق موضعك، ويمكنك وضع خطة لختم القرآن بحلول تاريخ تختاره',
    'في الواجهة الإنجليزية يظهر المعنى بالإنجليزية تحت كل آية',
    'احفظ أي سورة، كاملةً أو جزءًا تختاره منها: تبقى الآيات مخفية حتى تلمسها، ويمكن مراجعة السورة الطويلة بالصفحة أو بالآيات'],
  'qibla': ['بوصلة لا تشير إلا حين تكون قراءتها موثوقة', 'مصحَّحة بحسب الانحراف المغناطيسي', 'مساجد قريبة من موقعك، من OpenStreetMap، محفوظة داخل التطبيق فتعمل القائمة دون اتصال بالإنترنت. قد تكون ناقصة أو قديمة'],
  'learn': [
    'دروس قصيرة في أركان الإسلام وأركان الإيمان الستة، والوضوء والطهارة، والصلاة، والصيام ورمضان، والزكاة، والحج والعمرة، والسنة الهجرية والعيدين، والدخول في الإسلام',  # NEW
    'كلمات الصلاة بالعربية، مع طريقة نطقها ومعناها',  # NEW
    'ما اتفق عليه العلماء، وما اختلفت فيه المذاهب الأربعة. ولا يرجّح SalahNow قولًا، ويذكر كل درس الكتب التي يستند إليها',
    'أبلِغ عن خطأ في أي نص من النصوص المصدرية، وتقرأ ما سيُرسل قبل أن يُرسل',  # NEW
    'الأدعية والأذكار لأوقات اليوم، ومع كل منها مصدرها',
    'عدّاد للتسبيح، مع الأذكار التي تُقال بعد الصلاة',
    'تقويم، وأوقات السحور والإفطار في رمضان، وتذكير بيوم الجمعة'],
  'record': [
    'سجّل الصلاة حين تصلّيها. بلا درجات وبلا ضغط',
    'الصلاة الفائتة يمكن قضاؤها وتسجيلها بأنك صلّيتها لاحقًا',  # NEW
    'اختر عادة صغيرة واحدة إلى جانب صلاة في «المتابعة». هي إضافة، ولا تُحسب فائتة أبدًا',  # NEW
    'استثنِ أيامًا بسبب الحيض أو المرض أو أي سبب آخر؛ لا تُحسب عليك أبدًا',
    'نظرة على الشهر كله، وملف نسخة احتياطية تحتفظ به'],
  'reading': [
    'مظهر فاتح وآخر داكن',
    'إعداد لحجم الخط للآيات والأحاديث والأدعية',
    'جولة قصيرة تعرّفك بمواضع الأشياء عند أول فتح للتطبيق',  # NEW
    ('العربية والإنجليزية، لغة واحدة في كل مرة. كُتبت العربية بمساعدة نماذج ذكاء اصطناعي وراجعها اثنان منها، ولم يراجعها بعدُ متحدث أصلي. فإن وجدت خطأً فنرجو أن ', 'تخبرنا')],
  'closing': 'مجاني. بلا إعلانات. بلا حساب.',
  'links': ['سياسة الخصوصية', 'شروط الاستخدام', 'تواصل', 'قاعدة بيانات المساجد'],
  'colophon': 'الخطوط: Amiri وInter وNoto Naskh Arabic.',  # NEW
  'copy': '© 2026 Valeed Labs · SalahNow',
  'tm': 'Google Play وشعار Google Play علامتان تجاريتان لشركة Google LLC.',  # NEW
  'captions': ['الآن. المظهر الفاتح.', 'البيانات والخصوصية، في الإعدادات. المظهر الفاتح.',
               'القرآن، عند سورة الفاتحة. المظهر الداكن.', 'القبلة. المظهر الداكن.',
               'صفحة من درس. المظهر الفاتح.', 'المتابعة. المظهر الفاتح.'],  # NEW
  'alts': [  # NEW
    'شاشة «الآن»: ترويسة خضراء فيها الصلاة القادمة والوقت الباقي، ثم أوقات صلاة اليوم في قائمة، ومع كل صلاة دائرة لتسجيلها.',
    'صفحة «البيانات والخصوصية» في الإعدادات، وفيها العنوانان «لا شيء يغادر هذا الهاتف إلا إن أرسلته أنت» و«لا حساب، ولا تحليلات، ولا إعلانات».',
    'قارئ القرآن مفتوحًا على سورة الفاتحة: اسم السورة بين خطّين، ثم آياتها بالعربية، وفي آخر كل آية علامة برقمها.',
    'شاشة «القبلة»: حلقة بوصلة وعلامة الكعبة في أعلاها وعبارة «أنت باتجاه القبلة»، ثم الاتجاه والمسافة إلى الكعبة و«البوصلة موثوقة».',
    'صفحة من درس «قصر الصلاة في السفر»، الصفحة 1 من 10: فقرة قصيرة وتحتها اسم الكتاب الذي تستند إليه.',
    'شاشة «المتابعة»: هذا الأسبوع صفّ من المربعات، ثم الشهر حلقات، حلقة لكل يوم، ومفتاح يبيّن «مُسجَّلة» و«غير مُسجَّلة» و«مستثناة».'],
  'contact': {
    'title': 'SalahNow: تواصل', 'desc': 'تواصل بشأن SalahNow: سؤال، أو مسألة تخص الخصوصية، أو أي شيء عن التطبيق.',  # NEW
    'h1': 'تواصل',
    'p1': 'لأي سؤال، أو مسألة تخص الخصوصية، أو أي شيء عن التطبيق، راسلنا على:',
    'p2': 'يمكنك الإبلاغ عن مشكلة من الإعدادات، أو عن خطأ في أي نص مصدري، وتقرأ ما سيُرسل قبل أن يُرسل.',  # NEW (the mistake clause)
    'link': 'اقرأ سياسة الخصوصية'},
  'nf': {'title': 'SalahNow: الصفحة غير موجودة', 'h1': 'الصفحة غير موجودة', 'link': 'العودة إلى SalahNow'},  # NEW (title, link)
  'switch_name': 'English', 'other_name': 'العربية',
 },
}

# Chapters in page order: id, contents index, text key, plate index or None
CHAPTERS = [('privacy', 0, 'privacy', 1), ('prayer-times', 1, 'prayer', None),
            ('quran', 2, 'quran', 2), ('qibla', 3, 'qibla', 3), ('learn', 4, 'learn', 4),
            ('record', 5, 'record', 5), ('reading', 6, 'reading', None)]
