"""Контент медиакита для партнёров (mediakit/): цифры, тексты о компании, письма партнёрам, пресса.

Цифры = канон на 30.11.2026 (письмо QS 30.11 + письма вузам 29.10). Меняются только здесь,
потом `uv run --with playwright python src/build_mediakit.py`.
"""

UPDATED = "30.11.2026"

# (значение, подпись RU, подпись EN)
FIGURES = [
    ("5.6M+", "просмотров на YouTube, 695 роликов о поступлении", "YouTube views across 695 videos on admissions abroad"),
    ("1M+", "охват студентов через авторов-партнёров", "students reached through partner education creators"),
    ("40 000", "посетителей сайта в месяц, около 700 заявок", "website visitors a month, about 700 student applications"),
    ("1 000+", "успешных поступлений, поступают 98% студентов", "successful admissions, 98% of our students get admitted"),
    ("$30M+", "грантов и стипендий получили наши студенты", "in scholarships and financial aid received by our students"),
    ("100+", "человек в команде, менторы из Harvard, Stanford, Oxford, Cambridge", "people on the team, mentors from Harvard, Stanford, Oxford and Cambridge"),
    ("760+", "профилей университетов и гидов по рейтингам на сайте", "university profiles and ranking guides on our website"),
    ("30+", "стран: бакалавриат, магистратура и PhD", "countries: bachelor, master and PhD"),
    ("4.9", "средняя оценка в Google, 62 отзыва", "average Google rating, 62 reviews"),
]

# Партнёрства и признание: (RU, EN)
RECOGNITION = [
    ("Партнёры Skyeng и Т-Банка", "Partners of Skyeng and T-Bank"),
    ("Эксперты Forbes Education", "Experts of Forbes Education"),
    ("Партнёр Duolingo English Test (Global Partner Network) с ноября 2026", "Duolingo English Test Global Partner Network member since November 2026"),
    ("Аудитория: Россия, Казахстан, Узбекистан, Кыргызстан, Европа и США", "Audience: Russia, Kazakhstan, Uzbekistan, Kyrgyzstan, Europe and the US"),
]

ABOUT_SHORT = (
    "Global Generation - EdTech-компания из Нью-Йорка: помогаем русскоязычным студентам поступать в зарубежные университеты.",
    "Global Generation is a New York-based EdTech company that helps Russian-speaking students get into universities abroad.",
)

ABOUT_LONG = (
    "Global Generation - EdTech-компания из Нью-Йорка, которая помогает студентам из России и СНГ, в том числе из Казахстана и Узбекистана, "
    "поступать в зарубежные университеты на бакалавриат, магистратуру и PhD в 30+ странах. С каждым студентом работает ментор, выпускник "
    "топ-вуза: подбор университетов под профиль и бюджет, эссе, документы, заявки и стипендии. Наши студенты получили больше $30 млн грантов "
    "и стипендий. Мы ведущее русскоязычное медиа о поступлении за рубеж: YouTube-канал с 5.6M+ просмотров, сайт с 40 000 посетителей в месяц "
    "и сеть авторов-партнёров с охватом 1M+ студентов. В команде 100+ человек, компания работает с 2022 года.",
    "Global Generation is a New York-based EdTech company that helps students from Russia and the CIS, including Kazakhstan and Uzbekistan, "
    "apply to universities abroad at bachelor, master and PhD level in 30+ countries. Every student works with a mentor, a graduate of a top "
    "university, on choosing universities for their profile and budget, essays, documents, applications and scholarships. Our students have "
    "received more than $30 million in grants and scholarships. We are the leading Russian-language media on studying abroad: a YouTube channel "
    "with 5.6M+ views, a website with 40,000 visitors a month and a network of partner creators reaching 1M+ students. The team is 100+ people, "
    "the company has worked since 2022.",
)

FOUNDER = (
    "Лев Авдошин, основатель и CEO Global Generation, выпускник Duke University (Fuqua School of Business).",
    "Lev Avdoshin, founder and CEO of Global Generation, Duke University graduate (Fuqua School of Business).",
)

CONTACT = "info@global-generations.com"

# Письма партнёрам, как отправлял Лёв (обращения обобщены, подписи без телефона).
# (ключ, язык, дата, заголовок RU, заголовок EN, кому RU, кому EN, пометка RU, пометка EN, текст)
LETTERS = [
    (
        "qs", "EN", "30.11.2026",
        "Партнёрство с рейтингами и медиа", "Partnership with rankings and media",
        "QS, THE, U.S. News, Niche, ShanghaiRanking", "QS, THE, U.S. News, Niche, ShanghaiRanking",
        "Актуальные цифры", "Current figures",
        """Dear [Team],

My name is Lev Avdoshin, I am the founder of Global Generation (global-generations.com), an EdTech company that helps Russian-speaking students from Russia and the CIS apply to universities abroad. We are the leading education media on studying abroad in the Russian-speaking market and in the CIS.

A few numbers about us:
- 5.6M+ views and 21K+ subscribers on our YouTube channel, 695 videos on admissions abroad
- 1,000+ successful admission cases, 98% of our students get admitted
- $30M+ in scholarships and financial aid received by our students
- 100+ people on the team, mentors from Harvard, Stanford, Oxford and Cambridge
- 760+ university profiles and ranking guides on our website
- Partners of Skyeng and T-Bank, experts of Forbes Education

University rankings are at the core of how our students choose where to apply. We would like to turn this into an official partnership:

1. Use your data on our website and in our products under a proper licence, with the attribution and branding you require.
2. Promote your brand to our audience across our website, media and student consultations.
3. Become your official partner and representative for the Russian-speaking market in Russia and the CIS.

We are already building partnerships with official exam providers, including IDP for IELTS in Uzbekistan and Kazakhstan. Rankings are our next step, and we are looking for one strong long-term partner to build this with.

Would you be open to a short call to discuss formats that could work for you?

Kind regards,
Lev Avdoshin
Founder, Global Generation
global-generations.com
lev@global-generations.com""",
    ),
    (
        "universities", "EN", "29.10.2026",
        "Запрос на партнёрство вузу", "Recruitment partnership request",
        "Вузы Европы и Азии (Венгрия, Польша, Турция, Корея и др.)", "Universities in Europe and Asia (Hungary, Poland, Turkey, Korea and more)",
        "Актуальные цифры", "Current figures",
        """Dear [Name],

My name is Lev Avdoshin, CEO of Global Generation. Many of our students plan to study in [Country], and we would like to become an official recruitment partner of [University].

Global Generation is a New York-based admissions company built by 100+ graduates of top universities. We reach 1M+ students through our partner education creators, our YouTube channel (5.5M views, ~400K views per month) and global-generations.com (~40,000 visitors and ~700 student applications per month). Our audience is Russian-speaking students in Kazakhstan, Uzbekistan, Kyrgyzstan, Europe and the US. We prepare them end to end for study in [Country]: tests, documents and applications.

We are ready to send you prepared applicants and to feature your programmes on our platform and channels.

Could you share how to become your recruitment agent and the partnership terms, or forward this to the person who handles agent relations?

Best regards,
Lev Avdoshin
CEO, Global Generation
lev@global-generations.com
global-generations.com""",
    ),
    (
        "mel", "RU", "31.10.2026",
        "Предложение медиа: серия колонок", "Media pitch: column series",
        "Редакции медиа для родителей", "Media for parents",
        "Актуальные цифры", "Current figures",
        """[Имя], здравствуйте!

Меня зовут Лев Авдошин, я основатель Global Generation. Мы помогаем семьям из России и СНГ с поступлением в зарубежные университеты: с каждым учеником работает ментор, выпускник топ-вуза. Наши ученики получили больше $30 млн грантов и стипендий.

Родители пишут нам одни и те же вопросы, и на них почти нет честных ответов на русском. Предлагаю серию из трёх колонок под вашу аудиторию:

1. Сколько на самом деле стоит учёба за рубежом и почему ценник не равен цене.
2. Гранты и стипендии: кому их дают, за что и с какого класса к ним готовиться.
3. План поступления по классам с 8-го по 11-й: что делать каждый год, чтобы не опоздать.

Тексты напишу сам, без рекламы, с расчётами по конкретным вузам. Пройду вашу редактуру и фактчек.

С уважением,
Лев Авдошин
CEO Global Generation
global-generations.com""",
    ),
    (
        "forbes", "RU", "16.07.2025",
        "Кто мы: письмо в Forbes", "Who we are: letter to Forbes",
        "Forbes Russia", "Forbes Russia",
        "Архив: цифры на июль 2025", "Archive: figures as of July 2025",
        """Добрый день,

Меня зовут Лев Авдошин, я выпускник Duke University (Fuqua School of Business) и основатель Global Generation - онлайн-школы и digital-платформы, объединяющей русскоязычных студентов и выпускников ведущих мировых вузов (Harvard, Oxford, Stanford, Cambridge и др.).

Кто мы?

Global Generation - первая продакшн-команда выпускников топ-вузов мира, вышедшая в лидеры русскоязычного YouTube по теме поступления в США:
- Канал Global Generation занимает топ-позиции по ключевым запросам «поступить в США» и смежным темам на русскоязычном YouTube
- Наша реферальная сеть медиапартнёров (студенты и преподаватели в США) охватывает аудиторию 250k+ подписчиков
- Запустили второй канал WRLD об образовании и жизни в разных странах: 8 роликов в неделю
- За последний год мы выросли в 20 раз; $30M+ грантов при 98% поступаемости клиентов
- Мы создаём полноценную edtech-экосистему: медиаплатформу и собственные AI-сервисы, которые закрывают весь путь абитуриента от идеи до зачисления

Почему это интересно?
- Феномен комьюнити: сеть выпускников топ-вузов мира, объединённых вокруг одной образовательной миссии
- Тренд образовательной миграции и перетока интеллектуального капитала
- Edtech-рост: редкий случай стартапа, набравшего x20 по лидам за год в нише премиального образования
- Контент-экономика: как продакшн-команда превращается в платформу и медиахолдинг

С уважением,
Лев Авдошин
global-generations.com""",
    ),
]

PUBLICATIONS = [
    ("https://www.forbes.ru/education/572808-ii-ne-obespecit-postuplenia-kak-zarubeznye-vuzy-ocenivaut-esse-abiturientov",
     "23.11.2026", "«ИИ не обеспечит поступления: как зарубежные вузы оценивают эссе абитуриентов»", "Колонка Льва Авдошина и Яна Николаева"),
    ("https://www.forbes.ru/education/552129-postuplenie-v-zarubeznyj-vuz-pocemu-global-naa-missia-stala-vaznym-kriteriem-otbora",
     "24.12.2025", "«Поступление в зарубежный вуз: почему глобальная миссия стала важным критерием отбора»", "Колонка Льва Авдошина"),
]

# Цитаты Льва для прессы (с текущей страницы /mediakit)
QUOTES = [
    ("Поступление за рубеж", "Главная ошибка абитуриента - выбирать вуз по рейтингу, а не по себе. Сильная заявка собирается вокруг одной честной истории студента, а не вокруг бренда университета. Выигрывают не самые правильные, а самые понятные приемной комиссии кандидаты."),
    ("Стипендии и гранты", "Миф о том, что за границей денег не дают, держится на незнании. Наши студенты в сумме привлекли более 30 миллионов долларов грантов. Финансирование получают не те, кто просит, а те, кто заранее выстроил под это всю заявку."),
    ("SAT и экзамены", "Test-optional не значит, что SAT больше не нужен. Для студента из СНГ, чью школу приемная комиссия не знает, сильный балл SAT остается редким объективным сигналом уровня и часто помогает не только с поступлением, но и с финансированием."),
]

# Голос бренда: (заголовок RU, текст RU, заголовок EN, текст EN)
VOICE = [
    ("Тепло и по делу", "Говорим со студентом и родителем как старший друг: поддерживаем, объясняем, не пугаем. Тон как у Duolingo, но без сюсюканья.",
     "Warm and to the point", "We talk to students and parents like an older friend: supportive, clear, never scary. Duolingo-warm, never childish."),
    ("Ментор, не наставник", "С каждым студентом работает ментор, выпускник топ-вуза. Слова «наставник» и «куратор» не используем.",
     "Mentor, not tutor", "Every student works with a mentor, a graduate of a top university. We never say tutor or curator."),
    ("Джи-джи, не ИИ", "Наш помощник называется Джи-джи. В текстах для клиентов не пишем «ИИ» и «нейросеть».",
     "Gigi, not AI", "Our assistant is called Gigi. In client-facing texts we do not say AI or neural network."),
    ("Цифры с источником", "Используем только цифры из раздела «Цифры». Никаких «100% поступления» и обещаний конкретного вуза.",
     "Figures with a source", "Use only the figures from the Key figures section. No 100% admission claims and no promises of a specific university."),
    ("Без длинного тире и эмодзи", "Только дефис или перестройка фразы. Вместо эмодзи линейные иконки.",
     "No em dashes, no emoji", "Use a hyphen or rephrase. Use line icons instead of emoji."),
    ("Название пишем полностью", "Global Generation, латиницей, два слова с заглавной. Не GG в текстах для внешней аудитории, не «Глобал Дженерейшн».",
     "Write the full name", "Global Generation, two words, both capitalised. Not GG in external texts."),
]
