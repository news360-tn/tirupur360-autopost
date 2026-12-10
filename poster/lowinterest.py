"""owner 10 Dec ("the categories with very low views and low audience - post them this way"): which news goes into the evening
news carousel (poster/lowcar.py) instead of a reel of its own.

The news types and how they did come from the 30-day study of 3,599 news reels on all pages (views of a reel divided by the
page's normal views in the same week; 1.00 = normal). Each page has its own weakest types in config.json lowcar.groups; the three
types that are weak on EVERY page (sports 0.52, awareness 0.56, welfare aid 0.59) are always added (COMMON).
Urgent kinds of news never wait for the carousel, whatever words they share (NEVER): a death, an accident, a crime, a power cut,
rain / flood, fire, jobs."""
import re
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))

# key: (Tamil label for the slide, words in the Tamil headline, icon name in lowcar_render.ICONS)
GROUPS = {
    "sports": ("விளையாட்டு", r"போட்டி|சாம்பியன்|பதக்கம்|விளையாட்டு|கோப்பை", "trophy"),
    "awareness": ("விழிப்புணர்வு", r"விழிப்புணர்வு", "megaphone"),
    "welfare": ("நலத்திட்டம்", r"நலத்திட்ட|வழங்கினார்|வழங்கப்பட்ட|வழங்கல்", "gift"),
    "minister": ("அமைச்சர் / MLA", r"அமைச்சர்|எம்எல்ஏ|எம்\.எல்\.ஏ|எம்பி|எம்\.பி|சட்டமன்ற உறுப்பினர்", "mic"),
    "function": ("விழா", r"விழா|பாராட்டு|விருது|கௌரவ", "star"),
    "consult": ("ஆலோசனை", r"ஆலோசனை|அறிவுறுத்|அறிவுரை", "chat"),
    "inaug": ("திறப்பு விழா", r"திறப்பு|திறந்து வைத்|அடிக்கல்|தொடங்கி வைத்", "ribbon"),
    "market": ("சந்தை நிலவரம்", r"ஏலம்|விலை|சந்தை|மார்க்கெட்|முட்டை|கோழி", "cart"),
    "camp": ("முகாம் / பயிற்சி", r"பயிற்சி|முகாம்", "tent"),
    "temple": ("ஆன்மிகம்", r"கோவில்|கோயில்|கும்பாபிஷேக|திருவிழா|பூஜை", "temple"),
    "school": ("கல்வி", r"பள்ளி|கல்லூரி|மாணவ", "school"),
    "officials": ("அரசு நிர்வாகம்", r"ஆட்சியர்|கலெக்டர்", "building"),
    "review": ("ஆய்வு", r"ஆய்வு", "search"),
    "protest": ("போராட்டம்", r"ஆர்ப்பாட்டம்|போராட்டம்|மறியல்|முற்றுகை", "flag"),
    "petition": ("மனு", r"மனு|குறைதீர்", "doc"),
    "meeting": ("கூட்டம்", r"கூட்டம்", "people"),
    "politics": ("அரசியல்", r"திமுக|அதிமுக|பாஜக|காங்கிரஸ்|தவெக|நாதக|கட்சி", "flag"),
    "scheme": ("அரசு திட்டம்", r"திட்ட", "building"),
    "notice": ("அறிவிப்பு", r"தேர்வு|விண்ணப்ப|கடைசி நாள்|அவகாசம்", "doc"),
}
COMMON = ("sports", "awareness", "welfare")
NEVER = re.compile(r"உயிரிழ|பலி|விபத்து|சடலம்|மரண|இறந்|தற்கொலை|கொலை|கைது|போலீஸ்|போலீசார்|திருட|கொள்ளை|மோசடி|கஞ்சா|பாலியல்|போக்சோ|"
                   r"மின் தடை|மின்தடை|மின் நிறுத்த|மழை|வெள்ள|புயல்|வானிலை|எச்சரிக்கை|அவசர|தீ விபத்து|தீப்பிடி|காணவில்லை|"
                   r"வேலைவாய்ப்பு|காலிப்பணி|பணியிட|ஆட்சேர்ப்பு")


def keys_for(cfg, page):
    """the news types this page sends to the carousel: its own (config lowcar.groups[page]) + the three weak on every page"""
    own = ((cfg or {}).get("groups") or {}).get(page) or []
    return [k for k in dict.fromkeys(list(own) + list(COMMON)) if k in GROUPS]


def group(headline, keys):
    """the first of `keys` whose words are in the Tamil headline; '' for urgent kinds of news or when none matches"""
    h = str(headline or "")
    if not h or NEVER.search(h):
        return ""
    return next((k for k in keys if re.search(GROUPS[k][1], h)), "")


def cutoff(cfg, day):
    """the carousel time on `day` (IST datetime), config lowcar.at (default 19:30)"""
    hh, mm = (str((cfg or {}).get("at") or "19:30") + ":00").split(":")[:2]
    return datetime(day.year, day.month, day.day, int(hh), int(mm), tzinfo=IST)


def waits(filed, cfg, now=None):
    """True while a low-interest news filed at `filed` (IST datetime) waits for today's carousel: it was filed today before the
    carousel time, and the carousel time + release_min has not passed (a carousel that failed never keeps news back: after that it is
    posted as a normal reel). News filed after the carousel time is a normal reel (it would be a day old by the next carousel)."""
    if filed is None:
        return False
    now = (now or datetime.now(IST)).astimezone(IST)
    f = filed.astimezone(IST)
    if f.date() != now.date():
        return False
    cut = cutoff(cfg, now)
    return f < cut and now < cut + timedelta(minutes=int((cfg or {}).get("release_min", 90)))
