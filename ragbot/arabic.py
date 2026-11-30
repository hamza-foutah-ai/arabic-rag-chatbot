"""Arabic text normalization.

Arabic text is written in many equivalent ways (different alef forms,
optional diacritics, taa marbuta vs haa, tatweel). Normalizing both the
documents and the user's question makes search much more reliable.
"""
import re

_DIACRITICS = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭ]")
_TATWEEL = "ـ"
_ALEF_FORMS = re.compile(r"[آأإٱ]")  # آ أ إ ٱ -> ا
_NON_WORD = re.compile(r"[^\w\s]", re.UNICODE)
_SPACES = re.compile(r"\s+")

# Eastern Arabic digits -> Western digits, so "٢٠٢٥" matches "2025"
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def normalize(text: str) -> str:
    """Return a search-friendly version of Arabic or English text."""
    text = text.translate(_DIGITS)
    text = _DIACRITICS.sub("", text)
    text = text.replace(_TATWEEL, "")
    text = _ALEF_FORMS.sub("ا", text)
    text = text.replace("ى", "ي")  # ى -> ي
    text = text.replace("ة", "ه")  # ة -> ه
    text = text.replace("ؤ", "و")  # ؤ -> و
    text = text.replace("ئ", "ي")  # ئ -> ي
    text = _NON_WORD.sub(" ", text)
    return _SPACES.sub(" ", text).strip().lower()


STOPWORDS = set(
    "ما ماذا من هل كم كيف متى اين لماذا هو هي هم في على عن الى الي مع او و ثم ان انا انت نحن هذا هذه ذلك تلك كل اي التي الذي يوجد عند لدي لدينا "
    "what who how when where why which is are was were do does did can could would should the a an of to in on for with and or "
    "i you we they it this that there my your our me us please tell about".split()
)
_PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال", "و", "ب", "ل", "ف")
_SUFFIXES = ("ات", "ون", "ين", "يه", "ه", "s")


def stem(word: str) -> str:
    """Very light stemmer: strips common Arabic prefixes/suffixes and English plural 's'."""
    for p in _PREFIXES:
        if word.startswith(p) and len(word) - len(p) >= 3:
            word = word[len(p):]
            break
    for s in _SUFFIXES:
        if word.endswith(s) and len(word) - len(s) >= 3:
            word = word[: -len(s)]
            break
    return word


def keywords(text: str) -> set[str]:
    """Meaningful word stems of a text, without stop words."""
    return {stem(w) for w in normalize(text).split() if w not in STOPWORDS and len(w) > 2}


def shares_keyword(a: set[str], b: set[str]) -> bool:
    """True if any stem in a matches (or is a prefix of) a stem in b."""
    return any(x == y or (min(len(x), len(y)) >= 4 and (x.startswith(y) or y.startswith(x))) for x in a for y in b)


def is_arabic(text: str) -> bool:
    """True when most letters in the text are Arabic."""
    arabic = sum(1 for c in text if "؀" <= c <= "ۿ")
    latin = sum(1 for c in text if c.isascii() and c.isalpha())
    return arabic > latin
