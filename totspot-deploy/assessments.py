"""Learning check-ins (paperless assessment) for The Tot Spot.

Admin: pick a child, walk through The Tot Spot's assessment pages on the iPad
(the child points, the teacher taps what they identified), fill in the Teacher
Record, then see growth charts, a practice list, and email results to parents.
Family portal: a "Progress" tab shows check-ins the teacher chose to share.

The pages, wording and order follow The Tot Spot's printed assessment exactly.
Page 10 was not supplied, so "Language & storytelling" and "Science inquiry"
are rated from the teacher's observations on the Teacher Record page.
"""

from __future__ import annotations

import html as _html
import uuid
from datetime import date as _date

import streamlit as st

# ----------------------------------------------------------------- content
NAVY = "#26405E"
COLOR_ITEMS = [("RED", "#E85A5A"), ("ORANGE", "#F0954F"), ("YELLOW", "#F9C74F"), ("GREEN", "#5DAE72"),
               ("BLUE", "#5A9BD4"), ("PURPLE", "#9B7FC0"), ("PINK", "#EC96B4"), ("BROWN", "#966549"),
               ("BLACK", "#222222"), ("WHITE", "#FFFFFF"), ("GRAY", "#A3A7AD")]
SHAPES = ["CIRCLE", "SQUARE", "TRIANGLE", "RECTANGLE", "OVAL", "STAR"]
UPPER = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
LOWER = [chr(c) for c in range(ord("a"), ord("z") + 1)]
NUMBERS = [str(n) for n in range(1, 11)]
COUNT_ROWS = ["2", "4", "6", "8"]
FEELINGS = ["HAPPY", "SAD", "MAD", "SURPRISED"]
TALK = ["What could you do if you wanted to play with a friend?",
        "What could you do if two friends wanted the same toy?",
        "Who could you ask for help if you felt upset?"]
HELPERS = ["FIREFIGHTER", "DENTIST", "MAIL CARRIER", "TEACHER"]
MOVES = ["Jump forward", "Walk along a line", "Copy a simple movement",
         "Stand on one foot briefly", "Toss a soft ball into a basket"]

AREAS = ["Color recognition", "Shape recognition", "Number recognition & counting", "Uppercase letters",
         "Lowercase letters", "Patterns & sorting", "Feelings / social problem solving",
         "Language & storytelling", "Science inquiry", "Community / social studies", "Approaches to learning",
         "Gross-motor movement", "Fine-motor / creative arts", "Health & safety routines"]
RATINGS = ["I", "S", "NY", "NA"]
RATING_LABEL = {"I": "I · Independent", "S": "S · With support", "NY": "NY · Not yet", "NA": "NA · Not assessed"}
PARENT_WORDS = {"I": "On their own", "S": "With a little help", "NY": "Still growing", "NA": "Not checked this time"}
RATING_COLOR = {"I": "#5FAE4B", "S": "#F0B429", "NY": "#E8875A", "NA": "#A3A7AD"}
SCORE = {"I": 3, "S": 2, "NY": 1}
THREE = ["Independent", "With support", "Not yet"]

PAGES = [  # (printed page number, title, frame color)
    ("2", "A Note for Teachers", NAVY), ("3", "Color Detective", "#E85A5A"), ("4", "Shape Explorer", "#5A9BD4"),
    ("5", "Letter Lookout: Uppercase", "#9B7FC0"), ("6", "Letter Lookout: Lowercase", "#9B7FC0"),
    ("7", "Number & Counting Adventure", "#F0954F"), ("8", "Pattern & Sorting Lab", "#5DAE72"),
    ("9", "Feelings & Friendship", "#EC96B4"), ("11", "Our Community & My Body", "#F0954F"),
    ("12", "Teacher Record & Next Steps", NAVY), ("13", "Standards Connection", "#5DAE72"),
]
RECORD_PAGE = 9

# ----------------------------------------------------------------- art (data-URI SVGs)
def _svg_uri(svg: str) -> str:
    import base64
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def _imp(css: str) -> str:
    """Mark every declaration !important (the app's global button style is strong)."""
    import re
    parts = [d.strip() for d in re.split(r";(?!base64)", css) if d.strip()]
    return "".join(d + ";" if "!important" in d else d + " !important;" for d in parts)


SHAPE_SVG = {
    "CIRCLE": "<circle cx='40' cy='40' r='28' fill='none' stroke='#E85A5A' stroke-width='5'/>",
    "SQUARE": "<rect x='13' y='13' width='54' height='54' fill='none' stroke='#3BA59A' stroke-width='5'/>",
    "TRIANGLE": "<path d='M40 10 L70 68 L10 68 Z' fill='none' stroke='#9B7FC0' stroke-width='5' stroke-linejoin='round'/>",
    "RECTANGLE": "<rect x='4' y='22' width='72' height='38' fill='none' stroke='#5A9BD4' stroke-width='5'/>",
    "OVAL": "<ellipse cx='40' cy='40' rx='34' ry='21' fill='none' stroke='#F0954F' stroke-width='5'/>",
    "STAR": "<path d='M40 8 L48 31 L72 31 L53 46 L60 70 L40 55 L20 70 L27 46 L8 31 L32 31 Z' fill='none' stroke='#F9C74F' stroke-width='5' stroke-linejoin='round'/>",
}
_FACE = "<circle cx='40' cy='40' r='32' fill='#FDE4C3' stroke='#333' stroke-width='3'/>"
FACE_SVG = {
    "HAPPY": _FACE + "<circle cx='29' cy='33' r='3.5' fill='#333'/><circle cx='51' cy='33' r='3.5' fill='#333'/><path d='M27 47 Q40 60 53 47' fill='none' stroke='#333' stroke-width='3.5' stroke-linecap='round'/>",
    "SAD": _FACE + "<circle cx='29' cy='33' r='3.5' fill='#333'/><circle cx='51' cy='33' r='3.5' fill='#333'/><path d='M28 57 Q40 45 52 57' fill='none' stroke='#333' stroke-width='3.5' stroke-linecap='round'/>",
    "MAD": _FACE + "<path d='M23 27 L34 32 M57 27 L46 32' stroke='#333' stroke-width='3.5' stroke-linecap='round'/><circle cx='30' cy='35' r='3.5' fill='#333'/><circle cx='50' cy='35' r='3.5' fill='#333'/><path d='M31 53 L49 53' stroke='#333' stroke-width='3.5' stroke-linecap='round'/>",
    "SURPRISED": _FACE + "<circle cx='29' cy='33' r='3.5' fill='#333'/><circle cx='51' cy='33' r='3.5' fill='#333'/><circle cx='40' cy='53' r='6' fill='none' stroke='#333' stroke-width='3.5'/>",
}
_PLUS = "<path d='M40 26 V54 M26 40 H54' stroke='#fff' stroke-width='9' stroke-linecap='square'/>"
HELPER_SVG = {
    "FIREFIGHTER": "<circle cx='40' cy='40' r='30' fill='#E85A5A' stroke='#333' stroke-width='2'/>" + _PLUS,
    "DENTIST": "<circle cx='40' cy='40' r='30' fill='#5A9BD4' stroke='#333' stroke-width='2'/>" + _PLUS,
    "MAIL CARRIER": "<circle cx='40' cy='40' r='30' fill='#F9C74F' stroke='#333' stroke-width='2'/><rect x='26' y='30' width='28' height='20' fill='none' stroke='#fff' stroke-width='3'/><path d='M26 30 L40 42 L54 30' fill='none' stroke='#fff' stroke-width='3'/>",
    "TEACHER": "<circle cx='40' cy='40' r='30' fill='#5DAE72' stroke='#333' stroke-width='2'/><path d='M40 24 L44.5 35 L56 35 L47 42 L50.5 54 L40 47 L29.5 54 L33 42 L24 35 L35.5 35 Z' fill='#fff'/>",
}


def _svg(inner: str) -> str:
    return _svg_uri(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 80'>{inner}</svg>")


# ----------------------------------------------------------------- summary + suggestions
def summarize(data: dict) -> dict:
    """Counts, practice items and suggested ratings from what was tapped."""
    d = data or {}

    def got(field, items):
        have = [i for i in items if i in set(d.get(field) or [])]
        return {"n": len(have), "total": len(items), "missing": [i for i in items if i not in have],
                "recorded": bool(d.get(field))}

    s = {"colors": got("colors", [c for c, _ in COLOR_ITEMS]), "shapes": got("shapes", SHAPES),
         "upper": got("upper", UPPER), "lower": got("lower", LOWER), "numbers": got("numbers", NUMBERS),
         "feelings": got("feelings", FEELINGS), "helpers": got("helpers", HELPERS), "moves": got("moves", MOVES)}
    counting = d.get("counting") or {}
    s["counting"] = {"n": sum(1 for r in COUNT_ROWS if counting.get(r) == "Independent"),
                     "total": len(COUNT_ROWS), "recorded": any(counting.get(r) for r in COUNT_ROWS)}

    def pct(x):
        return x["n"] / x["total"] if x["total"] else 0

    def from_pct(x):
        if not x["recorded"]:
            return None
        p = pct(x)
        return "I" if p >= 0.8 else "S" if p >= 0.4 else "NY"

    def from_three(vals):
        vals = [v for v in vals if v]
        if not vals:
            return None
        best = min(THREE.index(v) for v in vals)
        return ["I", "S", "NY"][best]

    sugg = {
        "Color recognition": from_pct(s["colors"]),
        "Shape recognition": from_pct(s["shapes"]),
        "Number recognition & counting": from_pct({"n": s["numbers"]["n"] + s["counting"]["n"],
                                                   "total": 14, "recorded": s["numbers"]["recorded"] or s["counting"]["recorded"]}),
        "Patterns & sorting": from_three([d.get("pattern1"), d.get("pattern2")]),
        "Feelings / social problem solving": from_pct(s["feelings"]) if s["feelings"]["recorded"] else from_three((d.get("talk") or {}).values()),
        "Community / social studies": from_pct(s["helpers"]) if s["helpers"]["recorded"] else from_three([d.get("community_talk")]),
        "Gross-motor movement": from_pct(s["moves"]),
        "Health & safety routines": from_three([d.get("health")]),
    }
    s["suggested"] = {a: v for a, v in sugg.items() if v}
    s["area_detail"] = {
        "Color recognition": f"{s['colors']['n']} of 11 colors" if s["colors"]["recorded"] else "",
        "Shape recognition": f"{s['shapes']['n']} of 6 shapes" if s["shapes"]["recorded"] else "",
        "Number recognition & counting": (f"{s['numbers']['n']} of 10 numerals · {s['counting']['n']} of 4 groups counted"
                                          if s["numbers"]["recorded"] or s["counting"]["recorded"] else ""),
        "Uppercase letters": f"{s['upper']['n']} of 26 identified" if s["upper"]["recorded"] else "",
        "Lowercase letters": f"{s['lower']['n']} of 26 identified" if s["lower"]["recorded"] else "",
        "Patterns & sorting": " · ".join(x for x in [d.get("pattern1") and f"Pattern 1: {d['pattern1']}",
                                                      d.get("pattern2") and f"Pattern 2: {d['pattern2']}",
                                                      d.get("sorted_by") and "Sorted by " + ", ".join(d["sorted_by"])] if x),
        "Feelings / social problem solving": f"{s['feelings']['n']} of 4 feelings" if s["feelings"]["recorded"] else "",
        "Community / social studies": f"{s['helpers']['n']} of 4 helpers" if s["helpers"]["recorded"] else "",
        "Gross-motor movement": f"{s['moves']['n']} of 5 movements" if s["moves"]["recorded"] else "",
    }
    # simple scores for the growth chart (share of items identified)
    s["activity_pct"] = {
        "Colors": pct(s["colors"]) if s["colors"]["recorded"] else None,
        "Shapes": pct(s["shapes"]) if s["shapes"]["recorded"] else None,
        "Uppercase": pct(s["upper"]) if s["upper"]["recorded"] else None,
        "Lowercase": pct(s["lower"]) if s["lower"]["recorded"] else None,
        "Numbers 1–10": pct(s["numbers"]) if s["numbers"]["recorded"] else None,
        "Counting": pct(s["counting"]) if s["counting"]["recorded"] else None,
        "Feelings": pct(s["feelings"]) if s["feelings"]["recorded"] else None,
        "Helpers": pct(s["helpers"]) if s["helpers"]["recorded"] else None,
        "Movement": pct(s["moves"]) if s["moves"]["recorded"] else None,
    }
    return s


def practice_list(data: dict) -> list[str]:
    """Plain-language things to practice, from what wasn't identified yet."""
    s, d, out = summarize(data), data or {}, []
    if s["colors"]["recorded"] and s["colors"]["missing"]:
        out.append("Colors: " + ", ".join(c.title() for c in s["colors"]["missing"]))
    if s["shapes"]["recorded"] and s["shapes"]["missing"]:
        out.append("Shapes: " + ", ".join(x.title() for x in s["shapes"]["missing"]))
    if s["numbers"]["recorded"] and s["numbers"]["missing"]:
        out.append("Numbers: " + ", ".join(s["numbers"]["missing"]))
    if s["upper"]["recorded"] and s["upper"]["missing"]:
        out.append("Uppercase letters: " + " ".join(s["upper"]["missing"][:10]) + (" …" if len(s["upper"]["missing"]) > 10 else ""))
    if s["lower"]["recorded"] and s["lower"]["missing"]:
        out.append("Lowercase letters: " + " ".join(s["lower"]["missing"][:10]) + (" …" if len(s["lower"]["missing"]) > 10 else ""))
    if s["feelings"]["recorded"] and s["feelings"]["missing"]:
        out.append("Feelings: " + ", ".join(x.title() for x in s["feelings"]["missing"]))
    if s["moves"]["recorded"] and s["moves"]["missing"]:
        out.append("Movement: " + ", ".join(m.lower() for m in s["moves"]["missing"]))
    for a in AREAS:
        r = (d.get("ratings") or {}).get(a)
        if r in ("S", "NY") and not any(x.lower().startswith(a.split()[0].lower()) for x in out):
            out.append(f"{a} ({PARENT_WORDS[r].lower()})")
    return out


# ----------------------------------------------------------------- edit-session helpers
def _ed() -> dict:
    return st.session_state["as_edit"]


def _data() -> dict:
    return _ed()["rec"].setdefault("data", {})


def _k(*parts) -> str:
    return "as_" + _ed()["token"] + "_" + "_".join(str(p).replace(" ", "").replace("/", "").replace("&", "")
                                                  .replace("·", "").replace("-", "") for p in parts)


def _dirty():
    _ed()["dirty"] = True


def _get(path):
    cur = _data()
    for p in path[:-1]:
        cur = cur.get(p) or {}
    return cur.get(path[-1])


def _set(path, value):
    cur = _data()
    for p in path[:-1]:
        cur = cur.setdefault(p, {})
    cur[path[-1]] = value
    _dirty()


def _sync(key, path):
    _set(path, st.session_state.get(key))


def _seg(label, options, path, fmt=None, key_extra="", hide=False):
    key = _k("seg", *path, key_extra)
    if key not in st.session_state:
        st.session_state[key] = _get(path)
    st.segmented_control(label, options, key=key, format_func=fmt or str, on_change=_sync, args=(key, path),
                         label_visibility="collapsed" if hide else "visible")


def _pills_multi(label, options, path):
    key = _k("pm", *path)
    if key not in st.session_state:
        st.session_state[key] = list(_get(path) or [])
    st.pills(label, options, selection_mode="multi", key=key, on_change=_sync, args=(key, path))


def _text(label, path, area=False, placeholder="", hide=False):
    key = _k("tx", *path)
    if key not in st.session_state:
        st.session_state[key] = _get(path) or ""
    fn = st.text_area if area else st.text_input
    fn(label, key=key, on_change=_sync, args=(key, path), placeholder=placeholder or ("Notes" if hide else ""),
       label_visibility="collapsed" if hide else "visible")


def _toggle(field, item):
    lst = _data().setdefault(field, [])
    if item in lst:
        lst.remove(item)
    else:
        lst.append(item)
    _dirty()


_TILE_BASE = ("width:100%;border-radius:18px;border:2px solid #E3E8EF;background-color:#fff;color:#26405E;"
              "font-family:'Baloo 2','Nunito',sans-serif;font-weight:800;box-shadow:0 2px 6px rgba(0,0,0,.05);"
              "display:flex;justify-content:center;background-repeat:no-repeat;transition:transform .06s;")
_TILE_ON = "border:4px solid #5FAE4B;background-color:#EEF9EA;"


def _tiles(field, items, cols, kind):
    """Big tappable tiles. Child points; teacher taps to mark identified (green)."""
    chosen = set(_data().get(field) or [])
    rules = []
    for it in items:
        sel = f".st-key-{_k('t', field, it)} button"
        if kind == "color":
            hexc = dict(COLOR_ITEMS)[it]
            look = (f"min-height:118px;align-items:flex-end;padding-bottom:10px;background-image:"
                    f"radial-gradient(circle at 50% 42px, {hexc} 0 27px, #2B2B2B 27.5px 29.5px, transparent 30px);")
            txt = "font-size:.95rem;letter-spacing:.06em;"
        elif kind in ("shape", "face", "helper"):
            art = {"shape": SHAPE_SVG, "face": FACE_SVG, "helper": HELPER_SVG}[kind][it]
            look = (f"min-height:124px;align-items:flex-end;padding-bottom:10px;background-image:url(\"{_svg(art)}\");"
                    "background-size:64px 64px;background-position:center 12px;")
            txt = "font-size:.9rem;letter-spacing:.05em;"
        else:  # letter / number
            look = "min-height:92px;align-items:center;"
            txt = "font-size:2.6rem;line-height:1;"
        rules.append(sel + "{" + _imp(_TILE_BASE + look + (_TILE_ON if it in chosen else "")) + "}")
        rules.append(sel + " p{" + _imp(txt + "font-weight:800;color:#26405E") + "}")
        rules.append(sel + ":active{transform:scale(.96);}")
    st.markdown("<style>" + "".join(rules) + "</style>", unsafe_allow_html=True)
    for i in range(0, len(items), cols):
        row = items[i:i + cols]
        cs = st.columns(cols)
        for c, it in zip(cs, row):
            with c:
                label = ("✓ " if it in chosen and kind not in ("letter",) else "") + it
                st.button(label, key=_k("t", field, it), on_click=_toggle, args=(field, it), width="stretch")
    st.caption(f"Tap each one the child identifies (it turns green). Identified: "
               f"**{len(chosen & set(items))} of {len(items)}**")


def _head(i):
    num, title, color = PAGES[i]
    subs = {1: "Let’s find colors! Point to each color when your teacher asks.",
            2: "Can you find the shapes? Point when your teacher asks.",
            3: "UPPERCASE • Point to the letter your teacher names.",
            4: "LOWERCASE • Point to the letter your teacher names.",
            5: "Let’s count together!", 6: "Can you spot what comes next?", 7: "Everyone has feelings!",
            8: "Let’s talk, move, stay safe, and create!",
            9: "Use with repeated observations during play and daily routines.",
            10: "Teacher reference • skills are observed in context, not treated as pass/fail.",
            0: "Quick guide for using this playful check-in"}
    big = title.split(":")[0].upper()
    st.markdown(
        f"<div style='border:4px solid {color};border-radius:22px;padding:14px 20px;margin:.2rem 0 .6rem;"
        f"background:#F7F9FC'><div style='color:{color};font-weight:800;font-size:.85rem;letter-spacing:.04em'>THE TOT SPOT"
        f"<span style='float:right;color:#8A94A6'>Page {num}</span></div>"
        f"<div style='color:{NAVY};font-family:\"Baloo 2\",sans-serif;font-weight:800;font-size:1.9rem;line-height:1.1'>{big}</div>"
        f"<div style='color:#2B2B2B;font-size:.95rem'>{subs[i]}</div></div>", unsafe_allow_html=True)


def _prompt(text, label="TEACHER PROMPT"):
    st.markdown(f"<div style='border:1.5px solid #E3E8EF;border-radius:14px;padding:10px 14px;background:#FAFBFD;"
                f"margin:.4rem 0'><div style='color:#3BA59A;font-weight:800;font-size:.8rem'>{label}</div>"
                f"<div style='font-size:.92rem;color:#2B2B2B'>{text}</div></div>", unsafe_allow_html=True)


def _dots(n):
    cols = ["#E85A5A", "#F9C74F", "#5A9BD4", "#5DAE72"]
    return "".join(f"<span style='display:inline-block;width:22px;height:22px;border-radius:50%;margin:0 4px;"
                   f"background:{cols[i % 4]};border:1.5px solid #333'></span>" for i in range(n))


def _gift(color):
    return (f"<span style='display:inline-block;width:46px;height:38px;margin:0 6px;position:relative'>"
            f"<span style='position:absolute;left:0;right:0;top:0;height:9px;background:{color};border:2px solid #333'></span>"
            f"<span style='position:absolute;left:4px;right:4px;top:9px;bottom:0;background:{color};border:2px solid #333'></span></span>")


# ----------------------------------------------------------------- the pages
def _page_body(i):
    d = _data()
    if i == 0:
        st.markdown(
            "**Purpose:** A one-on-one, play-based check-in to notice selected skills represented in The TOT Spot "
            "observation tracker. This is not an official Arizona state test, diagnostic screening, or pass/fail test.\n\n"
            "**HOW TO USE IT**\n"
            "- Sit beside the child in a calm, comfortable space. Show one page or task at a time.\n"
            "- Read the prompt aloud and give the child time to respond without rushing.\n"
            "- Accept pointing, naming, matching, gestures, communication devices, or demonstration.\n"
            "- Do not teach the answer during an item. If the child is unsure, say: “That’s okay. Let’s try the next one.”\n"
            "- Offer movement breaks. Complete the check-in over several short sessions if helpful.\n"
            "- Record what the child did and useful context, such as language, prompts, fatigue, or distractions.\n\n"
            "**RECORDING KEY** — I = Independent response · S = With support or a cue · "
            "NY = Not yet demonstrated today · NA = Not assessed / not age-appropriate\n\n"
            "**AGE & STANDARDS NOTE** — Organized around the eight domains in the Arizona Early Learning Standards "
            "(AZELS), 4th Edition, designed for ages 3–5. For children under 3, use Arizona’s Infant and Toddler "
            "Developmental Guidelines and treat activities as informal opportunities—not age-based expectations. Adapt for "
            "each child’s language(s), culture, access needs, and experience. Confirm skills through repeated observations "
            "in play and daily routines.")
        _text("Context for this check-in (optional: language, prompts, fatigue, distractions)", ("context",), area=True)
    elif i == 1:
        _tiles("colors", [c for c, _ in COLOR_ITEMS], 3, "color")
        _prompt("Teacher says: “Point to the RED one.” Mix up the order. Then ask: “Can you find something BLUE in our room?”",
                "TEACHER SAYS")
    elif i == 2:
        _tiles("shapes", SHAPES, 3, "shape")
        _prompt("Teacher says: “Point to the CIRCLE.” Ask one shape at a time, mixing the order. "
                "Invite the child to find a shape in the room.", "TEACHER SAYS")
    elif i in (3, 4):
        field, items = ("upper", UPPER) if i == 3 else ("lower", LOWER)
        _tiles(field, items, 6, "letter")
        _prompt("“Can you find the letter M?” Show letters out of order. Begin with letters in the child’s name, "
                "then sample others. Record the letters identified; do not treat all 26 letters as a preschool mastery "
                "requirement.")
    elif i == 5:
        st.markdown(f"<div style='color:#3BA59A;font-weight:800'>A. FIND THE NUMBER</div>", unsafe_allow_html=True)
        _tiles("numbers", NUMBERS, 5, "letter")
        st.markdown(f"<div style='color:#3BA59A;font-weight:800;margin-top:.6rem'>B. COUNT THE OBJECTS</div>",
                    unsafe_allow_html=True)
        for r in COUNT_ROWS:
            c1, c2 = st.columns([3, 2])
            c1.markdown(f"<div style='padding:12px 8px;border:1.5px solid #E3E8EF;border-radius:14px'>{_dots(int(r))}</div>",
                        unsafe_allow_html=True)
            with c2:
                _seg(f"Counted {r}", THREE, ("counting", r))
        st.markdown("**Teacher notes**")
        n1, n2 = st.columns(2)
        with n1:
            _text("Number sequence said (e.g. 1–12)", ("num_sequence",))
        with n2:
            _text("Largest group counted accurately", ("num_largest",))
        _seg("Did the child touch or move one item for each number?", ["Yes", "Sometimes", "Not yet"], ("one_to_one",))
        st.caption(f"Numerals recognized: {len(d.get('numbers') or [])} of 10 (from the taps above)")
    elif i == 6:
        st.markdown("<div style='color:#3BA59A;font-weight:800'>A. WHAT COMES NEXT?</div>", unsafe_allow_html=True)
        r, g = "#E85A5A", "#5DAE72"
        for n, seq in ((1, [r, g, r, g, r]), (2, [g, r, g, r, g])):
            c1, c2 = st.columns([3, 2])
            c1.markdown("<div style='padding:12px 8px;border:1.5px solid #E3E8EF;border-radius:14px'>" +
                        "".join(_gift(c) for c in seq) +
                        "<span style='display:inline-block;width:44px;height:40px;border:2.5px solid #333;border-radius:8px;"
                        "text-align:center;font-weight:800;font-size:1.5rem;color:#8A94A6;vertical-align:top'>?</span></div>",
                        unsafe_allow_html=True)
            with c2:
                _seg(f"Pattern {n}: continued the AB pattern", THREE, (f"pattern{n}",))
        st.markdown("<div style='color:#3BA59A;font-weight:800;margin-top:.6rem'>B. SORT THESE SHAPES</div>",
                    unsafe_allow_html=True)
        shapes = [("circle", "#E85A5A"), ("square", "#5A9BD4"), ("circle", "#5DAE72"), ("square", "#F9C74F"),
                  ("circle", "#9B7FC0"), ("square", "#F0954F")]
        st.markdown("<div style='padding:10px'>" + "".join(
            f"<span style='display:inline-block;width:46px;height:46px;margin:0 10px;background:{c};border:1.5px solid #333;"
            f"border-radius:{'50%' if s == 'circle' else '2px'}'></span>" for s, c in shapes) + "</div>",
            unsafe_allow_html=True)
        _pills_multi("Sorted by", ["Color", "Shape", "Size"], ("sorted_by",))
        _text("What did the child say or do?", ("pattern_notes",), area=True)
    elif i == 7:
        _tiles("feelings", FEELINGS, 4, "face")
        st.markdown("<div style='color:#3BA59A;font-weight:800;margin-top:.4rem'>TALK IT THROUGH</div>",
                    unsafe_allow_html=True)
        for n, q in enumerate(TALK):
            _seg(q, ["Responded", "With support", "Not yet"], ("talk", str(n)))
        _prompt("Teacher notes: Can the child identify feelings? Can they communicate a possible helpful action? Accept the "
                "child’s own words, gestures, or home language. There may be more than one reasonable answer.", "TEACHER NOTES")
        _text("What did the child say or do?", ("feelings_notes",), area=True)
    elif i == 8:
        _tiles("helpers", HELPERS, 4, "helper")
        st.markdown("<div style='color:#3BA59A;font-weight:800'>COMMUNITY TALK</div>", unsafe_allow_html=True)
        st.caption("Who helps when there is a fire? Who takes care of our teeth? Who brings our mail? "
                   "The child may name, point, or describe.")
        _seg("Community talk", THREE, ("community_talk",))
        st.markdown("<div style='color:#3BA59A;font-weight:800;margin-top:.4rem'>MOVE & COORDINATE</div>",
                    unsafe_allow_html=True)
        _pills_multi("Movements the child did (tap each)", MOVES, ("moves",))
        st.markdown("<div style='color:#3BA59A;font-weight:800;margin-top:.4rem'>HEALTH & SAFETY</div>",
                    unsafe_allow_html=True)
        st.caption("Ask: “What do we do before eating?” “How do we use scissors safely?” Observe handwashing routines, "
                   "safe tool use, and asking an adult for help.")
        _seg("Health & safety", THREE, ("health",))
        _text("Health & safety notes", ("health_notes",))
        st.markdown("<div style='color:#3BA59A;font-weight:800;margin-top:.4rem'>APPROACHES TO LEARNING & FINE ARTS</div>",
                    unsafe_allow_html=True)
        st.caption("Offer crayons, play dough, blocks, or child-safe scissors. Invite the child to draw, build, snip if ready, "
                   "or make a rhythm. Observe curiosity, trying again, choosing a strategy, asking for help, and creative "
                   "expression—not artistic quality.")
        _text("Teacher note: What did the child try? What support or adaptation helped?", ("arts_notes",), area=True)
    elif i == RECORD_PAGE:
        _record_page()
    elif i == 10:
        st.markdown(
            "**ARIZONA EARLY LEARNING STANDARDS (AZELS), 4TH EDITION**\n"
            "- **Social-emotional development** — Feelings, relationships, sharing, asking for help\n"
            "- **Approaches to learning** — Curiosity, persistence, reasoning, problem-solving, creativity\n"
            "- **Language and literacy** — Picture talk, listening/speaking, story comprehension, alphabet knowledge\n"
            "- **Mathematics** — Counting/cardinality, patterns, sorting/classifying, geometry/shapes\n"
            "- **Science** — Noticing, asking questions, predicting, exploring, testing ideas\n"
            "- **Social studies** — Community roles, family, community awareness\n"
            "- **Physical development, health & safety** — Movement, coordination, safe use of tools and materials\n"
            "- **Fine arts** — Drawing, making, music/rhythm, creative expression\n\n"
            "**CROSS-STATE / NATIONAL COMMON GROUND** — The same broad areas appear in the Head Start Early Learning "
            "Outcomes Framework (approaches to learning; social-emotional development; language and literacy; cognition "
            "including math and science; and perceptual, motor, and physical development) and California’s "
            "Preschool/Transitional Kindergarten Learning Foundations. State frameworks differ in their names, organization, "
            "age bands, and specific indicators; this packet is not certified as meeting every state’s requirements.\n\n"
            "*Important: AZELS explicitly says the standards are not intended to be used as a checklist or assessment tool. "
            "Use this packet only as an informal prompt for teacher observation, alongside ongoing play-based observation and "
            "appropriate developmental screening practices. The A–Z pages are a convenient sample bank; full alphabet mastery "
            "is not required of every preschooler.*")


def _apply_suggestions():
    ratings = _data().setdefault("ratings", {})
    for a, v in summarize(_data())["suggested"].items():
        if not ratings.get(a):
            ratings[a] = v
            st.session_state[_k("seg", "ratings", a, "")] = v
    _dirty()


def _record_page():
    d = _data()
    s = summarize(d)
    st.markdown("**KEY:** I = Independent · S = With support · NY = Not yet observed · NA = Not assessed")
    if s["suggested"]:
        st.button("Fill in suggested ratings from today's taps", on_click=_apply_suggestions,
                  help="Only fills ratings you haven't chosen yet. You can change any of them.")
    for a in AREAS:
        c1, c2, c3 = st.columns([2.2, 2.4, 2.4])
        detail = s["area_detail"].get(a, "")
        if a in ("Language & storytelling", "Science inquiry"):
            detail = detail or "Rate from your observations (no activity page)."
        sug = s["suggested"].get(a)
        c1.markdown(f"**{a}**<br><span style='color:#8A94A6;font-size:.8rem'>{_html.escape(detail)}"
                    f"{' · suggested ' + sug if sug else ''}</span>", unsafe_allow_html=True)
        with c2:
            _seg(a, RATINGS, ("ratings", a), hide=True)
        with c3:
            _text(f"Notes: {a}", ("area_notes", a), hide=True)
    st.markdown("---")
    _text("CHILD’S STRENGTHS & INTERESTS", ("strengths",), area=True)
    _text("SKILLS / EXPERIENCES TO SUPPORT NEXT", ("next",), area=True)
    _text("PLAY-BASED IDEAS & FOLLOW-UP (shared with the family)", ("play",), area=True)
    st.caption("Informal teacher-created observation tool; not a diagnostic or standardized assessment.")


# ----------------------------------------------------------------- charts + report pieces
def _altair(chart):
    try:
        st.altair_chart(chart, width="stretch")
    except TypeError:
        st.altair_chart(chart, use_container_width=True)


def growth_charts(done: list[dict], key: str):
    """Grouped bars: share of items identified per activity, one bar per check-in date."""
    import altair as alt
    rows = []
    for a in done:
        for act, p in summarize(a["data"])["activity_pct"].items():
            if p is not None:
                rows.append({"Activity": act, "Check-in": _nice_date(a["date"]), "Identified": round(p * 100),
                             "order": a["date"]})
    if not rows:
        st.info("Finish a check-in to see the growth chart.")
        return
    df = alt.Data(values=rows)
    dates = list(dict.fromkeys(r["Check-in"] for r in sorted(rows, key=lambda r: r["order"])))
    older = ["#E3E8F0", "#CBD4E2", "#AFBCD1", "#93A5C0", "#7890B0"]
    colors = (older[-(len(dates) - 1):] if len(dates) > 1 else []) + ["#F4978E"]  # latest check-in in coral
    if len(colors) < len(dates):
        colors = [older[0]] * (len(dates) - len(colors)) + colors
    chart = (alt.Chart(df).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        x=alt.X("Activity:N", sort=list(summarize({})["activity_pct"].keys()), title=None,
                axis=alt.Axis(labelAngle=0, labelLimit=90)),
        xOffset=alt.XOffset("Check-in:N", sort=dates),
        y=alt.Y("Identified:Q", title="% identified", scale=alt.Scale(domain=[0, 100])),
        color=alt.Color("Check-in:N", sort=dates, scale=alt.Scale(domain=dates, range=colors),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["Check-in:N", "Activity:N", alt.Tooltip("Identified:Q", title="% identified")],
    ).properties(height=300))
    _altair(chart)
    table = ratings_table_html(done)
    if table:
        st.markdown("**Skill areas** (most recent check-ins)")
        st.markdown(table, unsafe_allow_html=True)


def _nice_date(iso: str) -> str:
    try:
        dt = _date.fromisoformat(iso)
        return f"{dt.strftime('%b')} {dt.day}, {dt.year}"
    except (TypeError, ValueError):
        return iso or ""


def ratings_table_html(done: list[dict]) -> str:
    """Skill areas × the last three check-ins, as parent-friendly colored chips."""
    last = done[-3:]
    head = "".join(f"<th style='padding:6px 8px;font-size:12px;color:#8A94A6'>{_nice_date(a['date'])}</th>" for a in last)
    body = ""
    for area in AREAS:
        cells = ""
        any_r = False
        for a in last:
            r = ((a["data"] or {}).get("ratings") or {}).get(area)
            if r:
                any_r = True
                cells += (f"<td style='padding:5px 8px;text-align:center'><span style='display:inline-block;padding:3px 10px;"
                          f"border-radius:999px;background:{RATING_COLOR[r]}22;color:#2B2B2B;font-size:12px;font-weight:700;"
                          f"border:1.5px solid {RATING_COLOR[r]}'>{PARENT_WORDS[r]}</span></td>")
            else:
                cells += "<td></td>"
        if any_r:
            body += f"<tr><td style='padding:6px 8px;font-size:13px;font-weight:700;color:#2B2B2B'>{area}</td>{cells}</tr>"
    if not body:
        return ""
    return ("<table role='presentation' cellpadding='0' cellspacing='0' style='width:100%;border-collapse:collapse'>"
            f"<tr><th></th>{head}</tr>{body}</table>")


def _bars_html(data: dict) -> str:
    rows = ""
    for act, p in summarize(data)["activity_pct"].items():
        if p is None:
            continue
        w = max(3, round(p * 100))
        rows += (f"<tr><td style='padding:4px 8px;font-size:13px;width:120px;color:#2B2B2B'>{act}</td>"
                 f"<td style='padding:4px 8px'><table role='presentation' cellpadding='0' cellspacing='0' width='100%'>"
                 f"<tr><td style='background:#FBC9C2;height:14px;border-radius:7px;width:{w}%;font-size:0'>&nbsp;</td>"
                 f"<td style='font-size:0'>&nbsp;</td></tr></table></td>"
                 f"<td style='padding:4px 8px;font-size:12px;color:#8A94A6;width:44px'>{round(p * 100)}%</td></tr>")
    return f"<table role='presentation' cellpadding='0' cellspacing='0' width='100%'>{rows}</table>" if rows else ""


def report_html(kid: dict, rec: dict, done: list[dict], charts: bool = True) -> str:
    """The part of the report shared with families (used in the email and the portal).
    charts=False leaves out the bars/skill table when the live chart is already shown above it."""
    d = rec.get("data") or {}
    if not charts:
        d_bars, table = "", ""
    else:
        d_bars, table = _bars_html(d), ratings_table_html(done)
    first = ((kid.get("name") or "").split() or ["Your child"])[0]

    def block(title, text):
        return (f"<h3 style='font-size:15px;color:#F4978E;margin:18px 0 6px'>{title}</h3>"
                f"<p style='font-size:14px;line-height:1.55;color:#2B2B2B;margin:0;white-space:pre-line'>{_html.escape(text)}</p>"
                if text and text.strip() else "")

    practice = practice_list(d)
    practice_html = ("<h3 style='font-size:15px;color:#F4978E;margin:18px 0 6px'>What we'll keep practicing</h3><ul style='margin:0;"
                     "padding-left:18px;font-size:14px;line-height:1.6;color:#2B2B2B'>" +
                     "".join(f"<li>{_html.escape(p)}</li>" for p in practice) + "</ul>") if practice else ""
    bars = d_bars
    return (
        f"<p style='font-size:14px;line-height:1.55;color:#2B2B2B;margin:0 0 12px'>Here's a peek at {first}'s learning "
        f"check-in from {_nice_date(rec.get('date', ''))}. It's a playful, one-on-one time where we notice what {first} "
        f"can do, so we know what to celebrate and what to practice next.</p>"
        + (f"<h3 style='font-size:15px;color:#F4978E;margin:16px 0 6px'>Activities</h3>{bars}" if bars else "")
        + (f"<h3 style='font-size:15px;color:#F4978E;margin:18px 0 6px'>Skill areas</h3>{table}" if table else "")
        + block(f"{first}'s strengths & interests", d.get("strengths", ""))
        + practice_html
        + block("Ideas to try at home", d.get("play", ""))
        + "<p style='font-size:11px;color:#8A94A6;line-height:1.5;margin:18px 0 0'>This is an informal, play-based "
          "observation, not a test, diagnosis or standardized assessment. Every child grows on their own timeline.</p>")


def email_html(kid: dict, rec: dict, done: list[dict], portal_url: str, website_url: str, contact: dict) -> str:
    rainbow = "linear-gradient(90deg,#F4978E,#F6B26B,#FCE38A,#A8DB8F,#9FE0DF,#C9A7E9)"
    first = ((kid.get("name") or "").split() or ["Your child"])[0]
    bits = [contact.get("name"), contact.get("phone"), contact.get("email")]
    contact_line = " &nbsp;·&nbsp; ".join(b for b in bits if b)
    return f"""\
<div style="background:#FFFAF6;padding:24px 0;font-family:Arial,Helvetica,sans-serif;">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center">
  <table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#ffffff;border-radius:16px;overflow:hidden;border:1px solid #ECEFF4;">
   <tr><td style="height:8px;background:{rainbow};line-height:8px;font-size:0;">&nbsp;</td></tr>
   <tr><td align="center" style="padding:22px 24px 4px;"><img src="cid:totspotlogo" alt="The Tot Spot" width="220" style="max-width:220px;width:65%;height:auto;display:block;"></td></tr>
   <tr><td style="padding:8px 30px 24px;">
     <h1 style="font-size:22px;color:#2B2B2B;margin:0 0 12px;text-align:center;font-weight:800;">{_html.escape(first)}'s Learning Check-In</h1>
     {report_html(kid, rec, done)}
     <div style="text-align:center;margin:22px 0 0;"><a href="{portal_url}" style="display:inline-block;background:#F4978E;color:#ffffff;text-decoration:none;font-weight:bold;padding:12px 28px;border-radius:999px;font-size:15px;">See progress in the Parent Portal &rarr;</a></div>
   </td></tr>
   <tr><td style="background:#FDEBE8;padding:16px 24px;text-align:center;">
     <p style="margin:0 0 6px;font-size:13px;color:#8A94A6;">{contact_line}</p>
     <p style="margin:0;font-size:13px;"><a href="{website_url}" style="color:#F4978E;text-decoration:none;font-weight:bold;">Visit our website</a></p>
   </td></tr>
  </table>
  <p style="font-size:11px;color:#B0B6C0;margin:14px 0 0;">The Tot Spot &middot; Preschool Prep &middot; Surprise, AZ</p>
 </td></tr></table>
</div>"""


def email_text(kid: dict, rec: dict) -> str:
    d = rec.get("data") or {}
    first = ((kid.get("name") or "").split() or ["Your child"])[0]
    lines = [f"{first}'s Learning Check-In ({_nice_date(rec.get('date', ''))})", ""]
    for act, p in summarize(d)["activity_pct"].items():
        if p is not None:
            lines.append(f"- {act}: {round(p * 100)}%")
    for title, key in (("Strengths & interests", "strengths"), ("Ideas to try at home", "play")):
        if (d.get(key) or "").strip():
            lines += ["", title + ":", d[key].strip()]
    pr = practice_list(d)
    if pr:
        lines += ["", "What we'll keep practicing:"] + [f"- {p}" for p in pr]
    lines += ["", "This is an informal, play-based observation, not a test or diagnosis."]
    return "\n".join(lines)


# ----------------------------------------------------------------- admin tab
def _missing_table(err: Exception) -> bool:
    t = str(err).upper()
    return any(x in t for x in ("NOT_FOUND", "MODEL_NOT_FOUND", "COULD NOT FIND", "TABLE_NOT_FOUND", "404"))


def admin_tab(kids: list[dict], *, list_fn, save_fn, delete_fn, setup_fn, today_fn, stamp_fn, send_fn,
              recipients_fn, portal_url, website_url, contact, photo_fn):
    if not kids:
        st.info("Enroll a child first, then their learning check-ins will appear here.")
        return
    ed = st.session_state.get("as_edit")
    if ed:
        kid = next((k for k in kids if k["id"] == ed["rec"]["kid_id"]), None)
        if kid:
            return _editor(kid, save_fn=save_fn, list_fn=list_fn)
        st.session_state.pop("as_edit", None)

    if st.session_state.pop("as_celebrate", False):
        st.balloons()
        st.success("Check-in finished and saved! 🎉 Scroll down to see growth, then email it to the family.")
    names = {k["id"]: k["name"] for k in kids}
    kid_id = st.selectbox("Child", list(names), format_func=lambda i: names[i], key="as_kid")
    kid = next(k for k in kids if k["id"] == kid_id)
    try:
        items = list_fn(kid_id)
    except Exception as e:  # noqa: BLE001
        if _missing_table(e):
            st.warning("Assessments need a one-time setup in Airtable.")
            if st.button("Set up assessments", type="primary"):
                ok, msg = setup_fn()
                if ok:
                    st.success("All set! You can start a check-in now.")
                    st.rerun()
                else:
                    st.error("Airtable didn't allow creating the table. In Airtable, add a table named "
                             "**Assessments** with text fields: Child ID, Date, Status, Shared, Emailed, and a "
                             "long-text field: Data. Details: " + msg)
        else:
            st.error("Couldn't load check-ins right now. Please try again in a minute.")
        return

    done = [a for a in items if a.get("status") == "complete"]
    drafts = [a for a in items if a.get("status") != "complete"]
    c1, c2 = st.columns([1, 3])
    with c1:
        ph = photo_fn(kid)
        if ph:
            st.markdown(f"<img src='{ph}' style='width:110px;height:136px;object-fit:cover;border-radius:50%;"
                        f"border:5px solid #EAD9F2'>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"### {kid['name']}")
        st.caption(f"{len(done)} finished check-in{'s' if len(done) != 1 else ''}"
                   + (f" · {len(drafts)} in progress" if drafts else ""))
        if st.button("➕ Start a new check-in", type="primary", key="as_new"):
            st.session_state.as_edit = {"token": uuid.uuid4().hex[:8], "page": 0, "dirty": True,
                                        "rec": {"id": "", "kid_id": kid_id, "date": today_fn(), "status": "draft",
                                                "shared": False, "emailed": "", "data": {}}}
            st.rerun()

    for a in reversed(drafts):
        if st.button(f"✏️ Continue the check-in from {_nice_date(a['date'])}", key=f"as_cont_{a['id']}"):
            st.session_state.as_edit = {"token": uuid.uuid4().hex[:8], "page": 0, "dirty": False, "rec": a}
            st.rerun()

    if not done:
        st.info("No finished check-ins yet. Start one above. On the iPad, the child points and you tap.")
        return

    st.markdown("#### Growth")
    growth_charts(done, key=kid_id)
    latest = done[-1]
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("#### 🌟 Strengths")
        strong = [a for a, r in ((latest["data"] or {}).get("ratings") or {}).items() if r == "I"]
        st.markdown("\n".join(f"- {a}" for a in strong) or "_Rate skill areas on the Teacher Record page._")
        if (latest["data"] or {}).get("strengths"):
            st.caption(latest["data"]["strengths"])
    with g2:
        st.markdown("#### 🎯 Where to practice")
        pr = practice_list(latest["data"])
        st.markdown("\n".join(f"- {p}" for p in pr) or "_Nothing flagged. Wonderful!_")
        if (latest["data"] or {}).get("next"):
            st.caption(latest["data"]["next"])

    st.markdown("#### Check-ins")
    for a in reversed(done):
        with st.expander(f"{_nice_date(a['date'])}"
                         + (" · ✉️ emailed " + a["emailed"] if a.get("emailed") else "")
                         + (" · 👀 in Family Portal" if a.get("shared") else "")):
            st.markdown(report_html(kid, a, [x for x in done if x["date"] <= a["date"]]), unsafe_allow_html=True)
            b1, b2, b3 = st.columns(3)
            if b1.button("✏️ Edit", key=f"as_edit_{a['id']}"):
                st.session_state.as_edit = {"token": uuid.uuid4().hex[:8], "page": RECORD_PAGE, "dirty": False, "rec": a}
                st.rerun()
            share_now = b2.toggle("Show in Family Portal", value=bool(a.get("shared")), key=f"as_share_{a['id']}")
            if share_now != bool(a.get("shared")):
                save_fn({**a, "shared": share_now})
                st.rerun()
            armed = st.session_state.get(f"as_del_{a['id']}")
            if b3.button("🗑️ Tap again to delete" if armed else "🗑️ Delete", key=f"as_delbtn_{a['id']}"):
                if armed:
                    delete_fn(a["id"])
                    st.rerun()
                st.session_state[f"as_del_{a['id']}"] = True
                st.rerun()
            st.markdown("**✉️ Email these results to the family**")
            known = recipients_fn(kid)
            to = st.multiselect("Send to", known, default=known, key=f"as_to_{a['id']}")
            extra = st.text_input("Add another email (optional)", key=f"as_extra_{a['id']}")
            if extra.strip():
                to = to + [e.strip() for e in extra.split(",") if "@" in e]
            if st.button("Send results email", key=f"as_send_{a['id']}", type="primary", disabled=not to):
                first = (kid["name"] or "").split()[0] if kid.get("name") else "Your child"
                html_body = email_html(kid, a, [x for x in done if x["date"] <= a["date"]], portal_url, website_url, contact)
                sent = send_fn(to, f"{first}'s Learning Check-In", html_body, email_text(kid, a))
                if sent:
                    save_fn({**a, "shared": True, "emailed": stamp_fn()})
                    st.success(f"Sent to {sent} famil{'y' if sent == 1 else 'ies'} and shared in the Family Portal.")
                    st.rerun()
                else:
                    st.error("The email didn't send. Check that email is set up in the app's secrets.")


def _editor(kid: dict, *, save_fn, list_fn):
    ed = _ed()
    rec = ed["rec"]
    first = (kid.get("name") or "").split()[0] if kid.get("name") else "Child"

    def save(status=None):
        if status:
            rec["status"] = status
        saved = save_fn(rec)
        rec["id"] = saved["id"]
        ed["dirty"] = False

    top1, top2, top3 = st.columns([2.2, 1.4, 1.4])
    top1.markdown(f"### {first}'s check-in")
    new_date = top2.date_input("Date", value=_date.fromisoformat(rec["date"]), key=_k("date"), label_visibility="collapsed")
    if new_date.isoformat() != rec["date"]:
        rec["date"] = new_date.isoformat()
        ed["dirty"] = True
    if top3.button("💾 Save & close", width="stretch"):
        save()
        st.session_state.pop("as_edit", None)
        st.toast("Saved!")
        st.rerun()

    labels = [f"{n} · {t}" for n, t, _ in PAGES]
    page = st.selectbox("Page", range(len(PAGES)), index=ed["page"], format_func=lambda i: labels[i],
                        key=_k("pagepick", ed["page"]), label_visibility="collapsed")
    if page != ed["page"]:
        ed["page"] = page
        st.rerun()

    _head(page)
    body = st.fragment(_page_body) if hasattr(st, "fragment") else _page_body
    body(page)

    st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)
    n1, n2, n3 = st.columns([1, 1, 1.4])
    if page > 0 and n1.button("← Back", width="stretch"):
        if ed["dirty"]:
            save()
        ed["page"] = page - 1
        st.rerun()
    if page < len(PAGES) - 1 and n2.button("Next →", type="primary", width="stretch"):
        if ed["dirty"]:
            save()
        ed["page"] = page + 1
        st.rerun()
    if page == RECORD_PAGE and n3.button("✅ Finish check-in", type="primary", width="stretch"):
        save("complete")
        st.session_state.pop("as_edit", None)
        st.session_state["as_celebrate"] = True
        st.rerun()
    st.caption("Your answers save automatically each time you go to the next page.")


# ----------------------------------------------------------------- family portal tab
def parent_tab(kids: list[dict], *, list_fn):
    any_shown = False
    for kid in kids:
        try:
            items = [a for a in list_fn(kid["id"]) if a.get("status") == "complete"]
        except Exception:  # noqa: BLE001 - table not set up yet, or Airtable is busy
            items = []
        shared = [a for a in items if a.get("shared")]
        if not shared:
            continue
        any_shown = True
        first = (kid.get("name") or "").split()[0]
        st.markdown(f"### {first}'s learning check-ins")
        growth_charts(shared, key="p_" + kid["id"])
        latest = shared[-1]
        st.markdown(report_html(kid, latest, shared, charts=False), unsafe_allow_html=True)
        older = shared[:-1]
        for a in reversed(older):
            with st.expander(_nice_date(a["date"])):
                st.markdown(report_html(kid, a, [x for x in shared if x["date"] <= a["date"]]), unsafe_allow_html=True)
    if not any_shown:
        st.info("Learning check-ins will show up here after Ms. Megan shares them. 🌈")
