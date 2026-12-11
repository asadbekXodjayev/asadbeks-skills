"""Mechanical gate for investment research reports.

Usage: python -I report_lint.py <report.md> [--kind full|card|scan]
Prints FAIL (breaks the report standard) and WARN lines with line numbers.
Exit 0 = no FAIL, 1 = at least one FAIL, 2 = cannot read the file or bad arguments, 3 = internal error.

Rules: R1 as-of date, R2 disclaimer, R3 legend, R4 required sections, each once, R5 every [S#]
defined once with a URL and at least one source defined, R6 table numbers carry a mark, R7 numbers
in text carry a mark, R8 every company has all six labelled lines with text, R9 no hype or guarantee
wording, R10 sources have a retrieved date not after the as-of date, R11 shortlist of at most 5
(an empty one says that no company passed), R12 one company block per shortlisted row, R14 data
gaps and not-checked are filled in.

Marks (lower case, exactly as written here):
  [S3]  [S3, S4]  [S2-S4]  [S2-4]  [S1 L120]   a sourced fact; the last form cites a line of the saved text
  (est., basis)                                 an estimate, with its basis inside the brackets
  (calc)  (calc, from [S3])                     arithmetic            (input)  from the profile
  (rule)                                        a threshold or assumption of the desk itself
A word in brackets that only resembles a mark ("(Rule of 40 score: 62)", "(input costs rose)",
"(EST)") is not a mark, and an unclosed bracket is not one either.
A mark covers the numbers BEFORE it in its own clause. Clauses end at a semicolon, a middle dot
or a sentence end; a dot inside a mark, an initial ("J.P."), a page reference ("p. 45") or a
common abbreviation does not end one. Numbers inside the brackets of a mark belong to the mark.

Checked everywhere: the lines above the first section, headings, table headers, every table
cell (also in tables written without outer pipes), list items. Exceptions:
  - the first "As of:" line, source lines under Sources, lines starting "**What would change my view";
  - a table with a line directly above it that says "this table" and names an [S#];
    shortlist, rejected, screen and comparison tables always need a mark per cell;
  - name columns (#, Company, Ticker, Exchange, Industry, CIK, Card): digits are part of a name
    there, but money, percentages and multiples still need a mark;
  - the Status, "Failed on", Test, Gate and Criterion columns, which state the desk's own tests;
  - years in headings, the title and table headers ("2025", "November 2026") are labels;
  - under Data gaps and Not checked, counts and dates are process notes; money, percentages
    and multiples still need a mark.
Not counted as data: durations ("180 days", "10-year"), capitalised reference names ("Rule 144",
"Form 4", "Item 5.02", "Table 16": not when a quantity follows, as in "Notes 78%"), form names
("10-K"), index names ("S&P 500"), prospectus line references ("L3203"), "as of <date>", file
names, links. Number shapes seen: digits, percentages, multiples ("9x", "9 times"), money by
sign, code or scale word, dates and month-day dates, fractions, and the common number words.

What it cannot see: whether a cited number is true or current; whether an estimate has a sound
basis; whether (rule) sits on a real threshold; numbers written out in words beyond the common
ones; anything in an exempt place listed above.
No network access. Standard library only.
"""
import argparse
import re
import sys
import unicodedata
from collections import namedtuple
from datetime import date
from pathlib import Path

Finding = namedtuple("Finding", "level code line message")

MAX_BYTES = 1_000_000
MAX_LINE = 20_000
MAX_CELL = 3_000
MAX_MARK = 300          # longest bracket that still counts as one mark
MAX_PER_LINE = 8        # findings shown for one line or table cell
STALE_DAYS = 7
MAX_SHORTLIST = 5
MIN_LABEL_WORDS = 3
MAX_RANGE = 50
REQUIRED = {
    "full": ("Base rates", "Shortlist comparison", "Company notes", "Allocation options",
             "Watchlist of key dates", "Data gaps", "Not checked", "Sources"),
    "card": ("Base rates", "Company notes", "Watchlist of key dates", "Data gaps", "Not checked", "Sources"),
    "scan": ("Universe", "Data gaps", "Not checked", "Sources"),
}
# A URL that still holds one of these is a pattern, not a page a reader can open.
PLACEHOLDER = re.compile(r"YYYY|MMDD|TICKER|#{3,}|<[^>]*>")
NON_EMPTY = ("Data gaps", "Not checked")
PROCESS_SECTIONS = {"data gaps", "not checked"}
COMPANY_LABELS = ("Why interesting", "Bull case", "Bear case", "Biggest risk",
                  "Red flags", "What would change my view")
THRESHOLD_LABEL = "**What would change my view"
RED_FLAGS_LABEL = "**Red flags"
NAME_COLUMNS = {"#", "company", "ticker", "ticker / exchange", "exchange", "industry", "industry (sic)", "cik", "card"}
# Columns that state the desk's own tests and thresholds ("Growth above 30%"), not measured values.
RULE_COLUMNS = {"status", "failed on", "test", "gate", "criterion", "rule", "threshold", "flag when"}
# A section whose title holds one of these needs a mark in every cell, even under a whole-table source line.
PER_CELL_WORDS = ("shortlist", "rejected", "screen", "comparison")
TABLE_SOURCE = re.compile(r"\bthis table\b", re.I)
# A full stop after one of these does not end a sentence.
ABBREVIATIONS = ("vs", "approx", "est", "e.g", "i.e", "etc", "cf", "al", "p", "pp", "a.m", "p.m", "excl", "incl",
                 "avg", "ca", "Inc", "Corp", "Ltd", "Co", "No", "U.S", "U.K", "L.P", "N.A", "S.A", "N.V",
                 "Mr", "Ms", "Mrs", "Dr", "St", "Jr", "Sr", "Fig",
                 "Jan", "Feb", "Mar", "Apr", "Jun", "Jul", "Aug", "Sep", "Sept", "Oct", "Nov", "Dec")

H2 = re.compile(r"^##\s+(?!#)(.+?)\s*$")
H3 = re.compile(r"^###\s+(?!#)(.+?)\s*$")
LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+\.)\s+\S")
AS_OF = re.compile(r"^As of:\s*(\S.*?)\s*$")
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SOURCE_DEF = re.compile(r"^\s*(?:[-*]\s*)?\[S(\d+)\]\s+(.*)$")
URL = re.compile(r"https?://\S+")
RETRIEVED = re.compile(r"retrieved\s+(\d{4}-\d{2}-\d{2})", re.I)
TITLE_NUMBER = re.compile(r"^\s*\d{1,2}[.)]\s+")

# ---- marks
BRACKET_MARK = re.compile(r"\[S\d+(?!\w)[^\[\]\n]{0,60}\]")           # [S3]  [S3, S4]  [S2-4]  [S1 L120]
SOURCE_RANGE = re.compile(r"\bS(\d+)\s*[-–]\s*S?(\d+)\b")
SOURCE_NUMBER = re.compile(r"\bS(\d+)\b")
WORD_MARK = re.compile(r"\((?:calc|input|rule)(?=[).,:;])[^()\n]*\)")   # (calc)  (calc, from [S3])  (input)  (rule)
ESTIMATE_OPEN = re.compile(r"\(est\.")                                  # (est.)  (est., 180 days from [S4])

# ---- what the number check reads
FILE_NAME = re.compile(r"[\w./\\-]{0,100}\w\.(?:md|txt|html?|pdf|json|csv|xml|idx|xlsx?|py)\b", re.I)
LINE_START = re.compile(r"^\s*(?:#{1,6}\s+)?(?:[-*+]\s+)?(?:\(?\d{1,3}[.)]\s+)?")
EMPHASIS = re.compile(r"[*_~`]")
YEAR = re.compile(r"(?<![\d-])(?:19|20)\d{2}(?![\d-])")
RED_FLAGS_PREFIX = re.compile(r"^\s*Red flags\s*:\s*", re.I)
# Row labels of the red-flag list: "3 Float:", "10-15:".
ROW_LABEL = re.compile(r"^\s*\d{1,2}[a-z]?(?:\s*[–-]\s*\d{1,2}[a-z]?)?(?::|\s+[A-Z][^:·;]{0,40}:)")
# No cut after an abbreviation, nor after a single capital letter (an initial, as in "J.P. Morgan").
CLAUSE_BREAK = re.compile(
    r";\s*|\s+·\s+|(?<=[.!?])(?<!\b(?-i:[A-Z])\.)" + "".join(rf"(?<!\b{re.escape(word)}\.)" for word in ABBREVIATIONS)
    + r"[\"'”’)\]]*\s+",
    re.I,
)
# "the U.S. Its gross margin": after these two abbreviations a sentence starter does end the sentence.
SENTENCE_STARTER = re.compile(
    r"(?<=\bU\.S\.|\bU\.K\.)\s+(?=(?-i:It|Its|The|This|These|That|Those|We|Our|They|Their|There|Here|Revenue|Sales"
    r"|Gross|Net|Operating|Margin|Growth|Cash|Management|However|But|And|Also|In|On|At|For|As|If|Most|Some|Any|All"
    r"|Not|Both|Each|Another)\b)")

_REF_WORDS = ("Form", "Rule", "Item", "Chapter", "Section", "Note", "Table", "Page", "Step", "Schedule", "Exhibit",
              "Figure", "Row", "Line", "Regulation", "Release", "Phase", "Signal", "Gate", "Test", "Criterion", "Criteria")
# Capitalised (or all capitals) only: "notes 78%" and "will release 82%" use the same words as verbs and nouns.
_REFERENCE = ("(?-i:" + "|".join(f"{word}s?" for word in _REF_WORDS) + "|"
              + "|".join(f"{word.upper()}S?" for word in _REF_WORDS) + ")")
_CURRENCY = r"(?:USD|EUR|GBP|CHF|JPY|CNY|RMB|HKD|CAD|AUD|SGD|INR|KRW|UZS)"
# A reference name followed by a quantity ("Notes 78%", "Item 5 million shares") hides nothing.
_NOT_QUANTITY = (r"(?!\s?(?:%|percent\b|per cent\b|pct\b|x\b|bps?\b|basis\b|times\b|thousand|million|billion|trillion"
                 rf"|bn\b|mn\b|mm\b|tn\b|[kmb]\b|shares?\b|{_CURRENCY}\b))")
# Tokens that contain digits but are names or durations, not data to be sourced.
NOISE = re.compile(
    rf"\b{_REFERENCE}\s+\d[\w.\-]*(?:\s*,\s*\d\w{{0,3}})*\s+(?:and|or)\s+\d{{1,3}}[a-z]?\b{_NOT_QUANTITY}"
    rf"|\b{_REFERENCE}\s+\d[\w.\-]*\b{_NOT_QUANTITY}"
    r"|\b(?:10-[KQ]|20-F|40-F|6-K|8-K|8-A\w*|S-1|F-1|S-4|S-8|424B\d|13[DFG]|144A)\b(?:/A\b)?"
    r"|\b144\s+(?:filings?|notices?|sales?)\b"
    r"|\b\d+(?:-\d+)?[\s-]?(?:(?:trading|business|calendar|consecutive)[\s-])?"
    r"(?:day|week|month|quarter|year|hour|minute|session)s?\b"
    r"|\bS&P\s?\d{3,4}\b|\bNasdaq[- ]?100\b|\bRussell\s?\d{4}\b|\bFortune\s?\d+\b"
    rf"|\btop[- ]\d+\b{_NOT_QUANTITY}|\bCOVID-19\b|\b24/7\b"
    r"|\bas of \d{4}-\d{2}-\d{2}\b"
    r"|\bL\d{1,6}\b",
    re.I,
)
# After "12m" these words mean months, not millions: only for 1 to 60 ("82m lock-up" is millions of shares).
_MONTHS = (r"(?:change|chg|return|high|low|average|avg|median|mean|trailing|forward|window|yield|rate|t-?bills?"
           r"|treasury|treasuries|lock-?up|moving|rolling|volatility|performance|momentum|ago|old|libor|sofr)")
_NUMBER_WORD = (r"(?:(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:[\s-](?:one|two|three|four|five|six|seven"
                r"|eight|nine))?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen"
                r"|sixteen|seventeen|eighteen|nineteen|hundred|several|few|a)")
_MONTH_NAMES = (r"(?-i:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?"
                r"|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)")
_CLAIM = (
    r"[$€£¥₩₹]\s?[(\-−]?\s?\d",                                       # money by sign, also "$(5)"
    rf"\b{_CURRENCY}\s?\d|\d\s?{_CURRENCY}\b",                        # money by code
    r"\d[\d,.]*\s?(?:%|percent\b|per cent\b|pct\b|percentage points?\b|pp\b|bps?\b|basis points?\b)",
    r"\b\d+(?:\.\d+)?\s?x\b|\b\d+(?:\.\d+)?\s+times\b",               # multiples
)
_SCALED = (
    r"\d[\d,.]*\s?(?:thousand|million|billion|trillion|bn|mn|tn)\b",   # no boundary before: "RM45 million"
    r"\b\d[\d,.]*\s?(?:k|mm|b)\b",
    rf"\b(?!(?:[1-9]|[1-5]\d|60)\s?m\s+{_MONTHS}\b)\d[\d,.]*\s?m\b",
    rf"\b{_NUMBER_WORD}\s+(?:hundred\s+|thousand\s+)?(?:percent|per cent|thousand|million|billion|trillion)\b",
)
_PLAIN = (
    r"\b\d{4}-\d{2}-\d{2}\b",                                         # dates
    r"\b\d[\d,]*\.\d+",                                               # decimals
    r"\b\d{2,}[\d,]*\b",                                              # whole numbers of two or more digits
    r"\b\d+\s?/\s?\d+\b",                                             # fractions and slash dates
    rf"\b{_MONTH_NAMES}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?\b(?!\d)",      # "December 8"
    rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?{_MONTH_NAMES}\b",     # "8 December"
)
CLAIM = re.compile("|".join(_CLAIM), re.I)                           # name columns
STRONG = re.compile("|".join(_CLAIM + _SCALED), re.I)                # process sections
MATERIAL = re.compile("|".join(_CLAIM + _SCALED + _PLAIN), re.I)     # everywhere else
# Characters that split a token without being seen: soft hyphen, zero-width, direction marks.
_UNSEEN = dict.fromkeys([0x00AD, 0xFEFF, *range(0x200B, 0x2010), *range(0x202A, 0x202F), *range(0x2060, 0x2070)])

# ---- wording
QUOTED = re.compile(r"\"[^\"]*\"|“[^”]*”")
SCOPE_BREAK = re.compile(r"[,;:.!?()—–]|\b(?:and|but|while|though|although|because|so|yet)\b", re.I)
NEGATOR = re.compile(r"\b(?:no|not|never|nothing|none|neither|nor|without|cannot|hardly|rarely|nobody|far from)\b"
                     r"|n[’']t\b", re.I)
# "No doubt it is a sure thing" does not deny the promise.
NOT_A_DENIAL = re.compile(r"\b(?:no|without)\s+(?:a\s+)?(?:doubt|wonder|question)\b", re.I)
GUARANTEE = re.compile(r"guarant(?:ee|y|ie)\w*", re.I)
# "Guaranteed by the parent", "loan guarantee": credit terms, not promises to the reader.
CREDIT_BEFORE = re.compile(r"\b(?:loan|debt|credit|parent|payment|performance|government|state|bank|financial)\s+$", re.I)
CREDIT_AFTER = re.compile(r"^\s+(?:by\b|of the (?:notes|debt|loans?|bonds?|obligations)\b"
                          r"|(?:notes|debt|loans?|bonds?|obligations|minimum\s+payments?|payments?)\b)", re.I)
# "The float will double" is about shares, not a promise about the price.
NOT_A_PRICE = re.compile(r"\b(?:float|volume|revenues?|sales|backlog|headcount|count|losses|spending|capacity|supply"
                         r"|dilution|share count)\s+$", re.I)
CERTAIN_GAIN = "certain-gain wording"
HYPE = (
    (GUARANTEE, "guarantee wording"),
    (re.compile(r"\b(?:can[’']?t|cannot|can\s+not)[\s-]+(?:lose|miss|fail)\b(?!\s+more\b)", re.I), "cannot-lose wording"),
    (re.compile(r"\brisk[- ]free\b(?!\s+(?:rate|return|asset|yield|bond|benchmark|interest|proxy)s?\b)"
                r"|\bzero[- ]risk\b|\brisk-?less\b|\bno-risk\b"
                r"|\bno risk\b(?!\s+(?:of|that|from|factors?|related|disclosed|identified|found)\b)", re.I), "no-risk claim"),
    (re.compile(r"\bsure[- ]?(?:thing|bet|winner|fire)\b", re.I), "sure-thing wording"),
    (re.compile(r"\bto the moon\b|\bno[- ]brainer\b|\beasy money\b|\bget rich\b|\bmust-buy\b"
                r"|\b(?:a|the)\s+must buy\b|\bmust buy (?:this|it|now|today|stock|shares)\b"
                r"|\bonce[- ]in[- ]a[- ]lifetime\b", re.I), "hype wording"),
    (re.compile(r"\b(?:will|shall|going to|set to|bound to|sure to|certain to)\s+(?:\w+ly\s+)?"
                r"(?:double|triple|quadruple|skyrocket|soar|explode|rise|moon|\d+\s?x)\b", re.I), CERTAIN_GAIN),
    (re.compile(r"\b(?:should|could easily|can easily)\s+(?:\w+ly\s+)?(?:skyrocket|explode|moon|\d+\s?x)\b", re.I),
     CERTAIN_GAIN),
    (re.compile(r"\b100\s?%\s+(?:safe|certain|sure|guaranteed)\b", re.I), "certainty claim"),
)
NONE_PASSED = re.compile(r"\bno\s+(?:compan(?:y|ies)|candidates?|deals?|ipos?|names?)\s+passed\b"
                         r"|\bnone\s+(?:of\s+\w+\s+)?passed\b|\bnothing\s+passed\b", re.I)
LABEL = re.compile(r"\*\*([^*\n]+?):\*\*")
WORD = re.compile(r"[^\W\d_]{2,}")
TOKEN = re.compile(r"[a-z0-9]+")


def _iso(text):
    if not ISO.match(text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def _key(title):
    """Section title as it is matched: no numbering, no trailing colon, lower case."""
    return TITLE_NUMBER.sub("", title).strip().rstrip(":").strip().lower()


def _split(lines):
    """Index of the first H2 line, and [(title, first_body_index, end_index)] per H2 section."""
    sections, current, header_end = [], None, len(lines)
    for i, line in enumerate(lines):
        match = H2.match(line)
        if not match:
            continue
        if current is None:
            header_end = i
        else:
            sections.append((current[0], current[1], i))
        current = (match.group(1), i + 1)
    if current is not None:
        sections.append((current[0], current[1], len(lines)))
    return header_end, sections


# ---- tables

def _cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _is_rule(text):
    """The line under a table header: dashes, colons and pipes only, with at least one pipe."""
    s = text.strip()
    return "|" in s and "-" in s and not s.strip("|:- \t")


def _table_lines(lines, start, end):
    """Indexes of the lines in lines[start:end] that belong to a table.

    A line is a table line when it starts with a pipe, holds two or more, or is a rule line. A line
    with one pipe joins a table that is next to it (two-column tables written without outer pipes).
    """
    flags = {}
    for i in range(start, end):
        s = lines[i].strip()
        flags[i] = s.startswith("|") or s.count("|") >= 2 or _is_rule(s)
    for order in (range(start, end), range(end - 1, start - 1, -1)):
        previous = None
        for i in order:
            if not flags[i] and "|" in lines[i] and previous is not None and flags[previous]:
                flags[i] = True
            previous = i
    return {i for i, flag in flags.items() if flag}


def _tables(lines, start, end):
    """Yield (header index or None, header cells, [(line index, cells)], line above) per table in lines[start:end].

    A block of table lines without a rule line under its first line has no header: every line is a row.
    A rule line in the middle of a block starts a second table at the line above it.
    "Line above" is the nearest non-empty line before the table inside the section, or "".
    """
    members = _table_lines(lines, start, end)
    i = start
    while i < end:
        if i not in members:
            i += 1
            continue
        j = i
        while j < end and j in members:
            j += 1
        starts = [i]
        for k in range(i + 2, j):
            if _is_rule(lines[k]) and not _is_rule(lines[k - 1]) and k - 1 > starts[-1]:
                starts.append(k - 1)
        for n, first_line in enumerate(starts):
            stop = starts[n + 1] if n + 1 < len(starts) else j
            has_header = first_line + 1 < stop and _is_rule(lines[first_line + 1])
            first = first_line + 2 if has_header else first_line
            rows = [(k, _cells(lines[k])) for k in range(first, stop) if not _is_rule(lines[k])]
            above = next((lines[k].strip() for k in range(first_line - 1, start - 1, -1) if lines[k].strip()), "")
            yield (first_line if has_header else None), (_cells(lines[first_line]) if has_header else []), rows, above
        i = j


# ---- numbers and marks

def _mark_spans(text):
    """(start, end) of every mark. An estimate runs to its closing bracket; without one it is no mark."""
    spans = [m.span() for m in BRACKET_MARK.finditer(text)] + [m.span() for m in WORD_MARK.finditer(text)]
    for match in ESTIMATE_OPEN.finditer(text):
        depth = 0
        for i in range(match.start(), min(len(text), match.start() + MAX_MARK)):
            if text[i] == "(":
                depth += 1
            elif text[i] == ")":
                depth -= 1
                if depth == 0:
                    spans.append((match.start(), i + 1))
                    break
    return spans


def _plain(text, line_start):
    """The text as the number check reads it: no links, file names, list numbering or emphasis marks."""
    text = FILE_NAME.sub(" ", URL.sub(" ", text))
    if line_start:
        text = LINE_START.sub("", text, count=1)
    return EMPHASIS.sub(" ", text)


def _clauses(text):
    """Clauses of one line or cell. A boundary is never found inside a mark: its dots belong to it."""
    masked = list(text)
    for begin, stop in _mark_spans(text):
        for k in range(begin + 1, stop - 1):
            masked[k] = "x"
    flat = "".join(masked)
    cuts = sorted([m.span() for m in CLAUSE_BREAK.finditer(flat)] + [m.span() for m in SENTENCE_STARTER.finditer(flat)])
    clauses, last = [], 0
    for begin, stop in cuts:
        if begin >= last:
            clauses.append(text[last:begin])
            last = stop
    clauses.append(text[last:])
    return clauses


def _unmarked(text, pattern=MATERIAL, line_start=False, row_labels=False, label=False):
    """[(clause, reason)] for every clause with a data number that no mark covers.

    A mark covers the numbers before it in its own clause; numbers inside a mark belong to it.
    label=True is for headings and table headers, where a bare year names a period.
    """
    plain = _plain(text, line_start)
    if label:
        plain = YEAR.sub(" ", plain)
    if row_labels:
        plain = RED_FLAGS_PREFIX.sub("", plain, count=1)
    found = []
    for clause in _clauses(plain):
        body = NOISE.sub(" ", ROW_LABEL.sub(" ", clause, count=1) if row_labels else clause)
        spans = _mark_spans(body)
        numbers = [m.start() for m in pattern.finditer(body) if not any(a <= m.start() < b for a, b in spans)]
        if numbers and not any(a > numbers[-1] for a, _ in spans):
            reason = ("has a number after its last mark; a mark covers only what stands before it"
                      if spans else "without [S#], (est.), (calc), (input) or (rule) in its own clause")
            found.append((clause.strip(), reason))
    return found[:MAX_PER_LINE]


def _refs(line):
    """Source numbers named by the marks in a line, ranges expanded."""
    found = []
    for mark in BRACKET_MARK.finditer(line):
        inner = mark.group(0)
        for low, high in SOURCE_RANGE.findall(inner):
            low, high = int(low), int(high)
            if low < high <= low + MAX_RANGE:
                found.extend(range(low, high + 1))
        found.extend(int(number) for number in SOURCE_NUMBER.findall(inner))
    return found


# ---- the checks

def _check_header(lines, header_end, out):
    head = lines[:header_end]
    as_of = None
    found = False
    for i, line in enumerate(head):
        match = AS_OF.match(line.strip())
        if match:
            found = True
            as_of = _iso(match.group(1))
            if as_of is None:
                out.append(Finding("FAIL", "R1", i + 1, f"'As of:' must be YYYY-MM-DD, got '{match.group(1)}'"))
            break
    if not found:
        out.append(Finding("FAIL", "R1", 1, "no 'As of: YYYY-MM-DD' line above the first section"))
    joined = "\n".join(head).lower()
    if "not financial advice" not in joined:
        out.append(Finding("FAIL", "R2", 1, "no 'not financial advice' line above the first section"))
    if not any(line.strip().startswith("Legend:") for line in head):
        out.append(Finding("FAIL", "R3", 1, "no 'Legend:' line explaining [S#], (est.), (calc), (input), (rule)"))
    return as_of


def _check_sections(lines, sections, kind, out):
    titles = {}
    for title, start, end in sections:
        key = _key(title)
        if key in titles:
            # A second "Data gaps" or "Sources" would be a place where the other checks do not look.
            out.append(Finding("FAIL", "R4", start, f"section '## {title}' appears twice; merge the two"))
            continue
        titles[key] = (start, end)
    for name in REQUIRED[kind]:
        if name.lower() not in titles:
            out.append(Finding("FAIL", "R4", 1, f"missing section '## {name}'"))
    for name in NON_EMPTY:
        span = titles.get(name.lower())
        if span and not any(LIST_ITEM.match(lines[i]) for i in range(*span)):
            out.append(Finding("FAIL", "R14", span[0], f"'## {name}' has no list item; write what is missing or was skipped"))
    return titles


def _check_numbers(lines, header_end, sections, out):
    def report(code, index, what, found):
        for clause, reason in found:
            out.append(Finding("FAIL", code, index + 1, f"{what} {reason}: '{clause[:90]}'"))

    first_as_of = next((i for i in range(header_end) if AS_OF.match(lines[i].strip())), None)
    for title, start, end in [("", 0, header_end)] + list(sections):
        key = _key(title)
        if title:       # the section heading itself
            report("R7", start - 1, "number in a heading", _unmarked(lines[start - 1], line_start=True, label=True))
        text_pattern = STRONG if key in PROCESS_SECTIONS else MATERIAL
        in_tables = _table_lines(lines, start, end)
        for header_index, header, rows, above in _tables(lines, start, end):
            names = [name.lower() for name in header]
            # One line directly above a table may source all of it ("All figures in this table are from [S2].").
            per_cell = any(word in key for word in PER_CELL_WORDS)
            if not per_cell and TABLE_SOURCE.search(above) and BRACKET_MARK.search(above):
                continue
            for cell in header:
                report("R6", header_index, "table header number", _unmarked(cell, label=True))
            for index, cells in rows:
                for col, cell in enumerate(cells):
                    column = names[col] if col < len(names) else ""
                    if len(cell) > MAX_CELL:
                        out.append(Finding("FAIL", "R6", index + 1,
                                           f"table cell longer than {MAX_CELL} characters cannot be checked; shorten it"))
                    elif column not in RULE_COLUMNS:
                        report("R6", index, "table number", _unmarked(cell, CLAIM if column in NAME_COLUMNS else MATERIAL))
        for i in range(start, end):
            stripped = lines[i].strip()
            if (not stripped or i in in_tables or stripped.startswith(THRESHOLD_LABEL) or i == first_as_of
                    or (key == "sources" and SOURCE_DEF.match(lines[i]))):
                continue
            if len(stripped) > MAX_LINE:
                out.append(Finding("FAIL", "R7", i + 1, f"line longer than {MAX_LINE} characters cannot be checked; break it up"))
                continue
            heading = stripped.startswith("#")
            report("R7", i, "number in a heading" if heading else "number in text",
                   _unmarked(stripped, text_pattern, line_start=True, row_labels=stripped.startswith(RED_FLAGS_LABEL),
                             label=heading))


def _company_blocks(lines, span):
    blocks, current = [], None
    for i in range(*span):
        if H3.match(lines[i]):
            if current:
                blocks.append(current)
            current = [i, []]
        elif current:
            current[1].append(lines[i])
    if current:
        blocks.append(current)
    return blocks


def _label_texts(text):
    """{label: the text between it and the next bold label}."""
    labels = list(LABEL.finditer(text))
    texts = {}
    for n, match in enumerate(labels):
        end = labels[n + 1].start() if n + 1 < len(labels) else len(text)
        texts.setdefault(match.group(1).strip(), text[match.end():end])
    return texts


def _shortlist_rows(lines, span):
    """[(company tokens, ticker or "")] for each row of the shortlist table."""
    rows = []
    for _, header, data, _ in _tables(lines, *span):
        names = [name.lower() for name in header]
        company = next((n for n, name in enumerate(names) if "company" in name), 1)
        ticker = next((n for n, name in enumerate(names) if "ticker" in name), None)
        for _, cells in data:
            name = TOKEN.findall(cells[company].lower()) if company < len(cells) else []
            symbol = TOKEN.findall(cells[ticker].lower())[:1] if ticker is not None and ticker < len(cells) else []
            rows.append((name, symbol[0] if symbol else ""))
    return rows


def _check_companies(lines, titles, kind, out):
    notes = titles.get("company notes")
    blocks = _company_blocks(lines, notes) if notes else []
    for index, body in blocks:
        texts = _label_texts("\n".join(body))
        missing = [label for label in COMPANY_LABELS if label not in texts]
        empty = [label for label in COMPANY_LABELS
                 if label in texts and len(WORD.findall(texts[label])) < MIN_LABEL_WORDS]
        if missing:
            out.append(Finding("FAIL", "R8", index + 1, f"{lines[index].strip()} is missing: {', '.join(missing)}"))
        if empty:
            out.append(Finding("FAIL", "R8", index + 1,
                               f"{lines[index].strip()} has a label with no text after it: {', '.join(empty)}"))
    if notes and not blocks and kind == "card":
        out.append(Finding("FAIL", "R8", notes[0], "'## Company notes' has no '### <company>' block"))

    shortlist = titles.get("shortlist comparison")
    if not shortlist:
        return
    rows = sum(len(data) for _, _, data, _ in _tables(lines, *shortlist))
    prose = " ".join(lines[i] for i in range(*shortlist) if not lines[i].lstrip().startswith("|"))
    if rows > MAX_SHORTLIST:
        out.append(Finding("FAIL", "R11", shortlist[0], f"shortlist has {rows} rows; the cap is {MAX_SHORTLIST}"))
    elif rows == 0 and not NONE_PASSED.search(prose):
        out.append(Finding("FAIL", "R11", shortlist[0],
                           "shortlist is empty; write 'No company passed the screen.' so it is not taken for unfinished work"))
    elif rows > 0 and NONE_PASSED.search(prose):
        out.append(Finding("FAIL", "R11", shortlist[0],
                           f"the text says no company passed the screen, but the shortlist table has {rows} row(s)"))
    elif 0 < rows < MAX_SHORTLIST and not re.search(r"\bpassed\b", prose, re.I):
        out.append(Finding("WARN", "R11", shortlist[0],
                           f"shortlist has {rows} rows; say how many passed the screen rather than padding it"))
    if kind == "full" and notes and len(blocks) != rows:
        out.append(Finding("FAIL", "R12", notes[0],
                           f"{rows} shortlisted rows but {len(blocks)} company blocks"))
    elif kind == "full" and notes and rows:
        headings = [set(TOKEN.findall(lines[index].lower())) for index, _ in blocks]
        listed = _shortlist_rows(lines, shortlist)

        def belongs(heading, name, symbol):
            return (bool(symbol) and symbol in heading) or any(len(word) >= 3 and word in heading for word in name[:1])

        for name, symbol in listed:
            if not any(belongs(heading, name, symbol) for heading in headings):
                out.append(Finding("FAIL", "R12", notes[0],
                                   f"shortlisted row '{' '.join(name)[:40]}' has no company block under 'Company notes'"))
        for (index, _), heading in zip(blocks, headings):
            if not any(belongs(heading, name, symbol) for name, symbol in listed):
                out.append(Finding("FAIL", "R12", index + 1,
                                   f"{lines[index].strip()[:60]} matches no row of the shortlist table"))


def _check_sources(lines, titles, as_of, out):
    span = titles.get("sources")
    definition_lines = set()
    defined = {}
    for i in (range(*span) if span else ()):
        match = SOURCE_DEF.match(lines[i])
        if not match:
            continue
        definition_lines.add(i)
        number, rest = int(match.group(1)), match.group(2)
        if number in defined:
            out.append(Finding("FAIL", "R5", i + 1, f"[S{number}] is defined twice"))
        defined[number] = i
        link = URL.search(rest)
        if not link:
            out.append(Finding("FAIL", "R5", i + 1, f"[S{number}] has no URL"))
        elif PLACEHOLDER.search(link.group(0)):
            out.append(Finding("WARN", "R5", i + 1,
                               f"[S{number}] URL is a pattern, not a page: put in the exact month, ticker or company number"))
        retrieved = RETRIEVED.search(rest)
        when = _iso(retrieved.group(1)) if retrieved else None
        if when is None:
            out.append(Finding("FAIL", "R10", i + 1, f"[S{number}] has no 'retrieved YYYY-MM-DD'"))
        elif as_of and when > as_of:
            out.append(Finding("FAIL", "R10", i + 1, f"[S{number}] retrieved {when} is after the as-of date {as_of}"))
        elif as_of and (as_of - when).days > STALE_DAYS:
            out.append(Finding("WARN", "R10", i + 1,
                               f"[S{number}] was retrieved {(as_of - when).days} days before the as-of date; refresh it"))
    if span and not defined:
        out.append(Finding("FAIL", "R5", span[0], "no source is defined under '## Sources': say where the numbers come from"))
    used = {}
    for i, line in enumerate(lines):
        if i in definition_lines:
            continue
        for number in _refs(line):
            used.setdefault(number, i)
    for number, i in sorted(used.items()):
        if number not in defined:
            out.append(Finding("FAIL", "R5", i + 1, f"[S{number}] is used but not defined under '## Sources'"))
    for number, i in sorted(defined.items()):
        if number not in used:
            out.append(Finding("WARN", "R5", i + 1, f"[S{number}] is defined but never used"))


def _denied(text, start):
    """True when the wording is denied in its own clause: "nothing here is guaranteed"."""
    scope = text[max(0, start - 60):start]
    breaks = list(SCOPE_BREAK.finditer(scope))
    if breaks:
        scope = scope[breaks[-1].end():]
    return bool(NEGATOR.search(NOT_A_DENIAL.sub(" ", scope)))


def _check_hype(lines, titles, out):
    # Only the source definitions are skipped: anything else under "Sources" is read like the rest.
    skip = {i for i in range(*titles["sources"]) if SOURCE_DEF.match(lines[i])} if "sources" in titles else set()
    for i, line in enumerate(lines):
        if i in skip:
            continue
        text = QUOTED.sub(" ", line)
        for pattern, label in HYPE:
            for match in pattern.finditer(text):
                if _denied(text, match.start()):
                    continue
                if pattern is GUARANTEE and (CREDIT_BEFORE.search(text[:match.start()])
                                             or CREDIT_AFTER.search(text[match.end():])):
                    continue
                if label == CERTAIN_GAIN and NOT_A_PRICE.search(text[:match.start()]):
                    continue
                out.append(Finding("FAIL", "R9", i + 1, f"{label}: '{match.group(0)}'"))


def lint(text, kind="full"):
    """Return the list of findings for a report, ordered by line."""
    if kind not in REQUIRED:
        raise ValueError(f"kind must be one of {', '.join(REQUIRED)}")
    # Full-width digits, ligatures and unseen characters must not hide a number from the patterns.
    lines = unicodedata.normalize("NFKC", text).translate(_UNSEEN).splitlines()
    out = []
    header_end, sections = _split(lines)
    as_of = _check_header(lines, header_end, out)
    titles = _check_sections(lines, sections, kind, out)
    _check_numbers(lines, header_end, sections, out)
    _check_companies(lines, titles, kind, out)
    _check_sources(lines, titles, as_of, out)
    _check_hype(lines, titles, out)
    return sorted(out, key=lambda f: (f.line, f.code, f.message))


def _run(argv):
    parser = argparse.ArgumentParser(description="Form check for investment research reports.")
    parser.add_argument("report", help="path to the markdown report")
    parser.add_argument("--kind", choices=sorted(REQUIRED), default="full")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    path = Path(args.report)
    try:
        if path.stat().st_size > MAX_BYTES:
            print(f"error: {path} is larger than {MAX_BYTES} bytes", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        # The OS message is localised and can garble the console; name the error class instead.
        print(f"error: cannot read {path} ({type(exc).__name__})", file=sys.stderr)
        return 2
    findings = lint(text, kind=args.kind)
    for f in findings:
        print(f"[{f.level}] {f.code} line {f.line}: {f.message}")
    fails = sum(f.level == "FAIL" for f in findings)
    warns = len(findings) - fails
    print(f"{'FAIL' if fails else 'PASS'} ({fails} FAIL, {warns} WARN). "
          "Form check only: it cannot tell whether a cited number is true.")
    return 1 if fails else 0


def main(argv=None):
    try:
        return _run(argv)
    except Exception as exc:    # a report the checks were not built for must not pass by crashing them
        print(f"error: the check itself failed ({type(exc).__name__}); treat the report as NOT passed", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
