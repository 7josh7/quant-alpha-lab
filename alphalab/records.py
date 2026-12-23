"""Chapter records in, problems and combined lists out.

A record is one Markdown file for one unit of the two books; records/sample/sample.md shows the format.
Entries live only in their record. The lists are generated from the records, so never edit a list.
Run:  python -m alphalab.records"""
import pathlib, re, sys

# file name without .md: (what to call the unit, its chapter number), in reading order
UNITS = {f"qt-{n:02}": (f"QT ch. {n}", n) for n in range(1, 9)}
UNITS |= {f"hoait-{n:02}": (f"HOAIT ch. {n}", n) for n in range(1, 6)}
UNITS |= {f"hoait-06-ex{a:02}-{b:02}": (f"HOAIT ch. 6, examples {a}-{b}", 6) for a, b in ((1, 5), (6, 10), (11, 15), (16, 19))}
UNITS |= {f"hoait-{n:02}": (f"HOAIT ch. {n}", n) for n in range(7, 10)}
UNITS |= {"sample": ("SAMPLE", 0)}

COMMON = ("Source", "Helps with", "Status")             # the fields every entry needs
# type: (its combined list, the other fields it needs)
TYPES = {
 "Lesson": ("lessons.md", ()),                           # the project's side of each lesson goes to PROJECT_LIST
 "Strategy idea": ("strategy-ideas.md", ("Market", "Data needs", "Costs", "Likely biases")),
 "Skill candidate": ("skill-candidates.md", ("Expected uses",)),
 "Claim to check": ("claims-to-check.md", ("Proposed check",)),
 "Resource": ("resources.md", ("Kind", "Access", "Link", "Link status")),
 "Decide later": ("decide-later.md", ("Settled by", "Revisit")),
}

PROJECT_LIST = "lessons-project.md"

SECTIONS = ("Not read", "Entries", "Exercise", "Answers")
CHOICES = {"Status": ("proposed", "accepted", "rejected"), "Helps with": ("platform", "strategy", "both"),
           "Access": ("free", "paid"), "Link status": ("works", "broken", "not checked", "no link")}


FENCE = r" *(```|~~~)[^`]*$"                             # the line that opens or closes a block of code


def split(lines, level):
    """Cut lines at headings of this level, except inside code. Returns the text before the first one, then (heading, lines) pairs."""
    # Level 3 looks for '### title'. The space may be missing, but not at level 1: '#5' in a sentence is no heading.
    pattern = " {0,3}" + "#" * level + "(?!#)" + (" +" if level == 1 else " *") + "(.*)"
    before, parts, code = [], [], False
    for line in lines:
        if re.match(FENCE, line): code = not code
        m = None if code else re.match(pattern, line)
        if m: parts.append((m[1].strip(), []))
        else: (parts[-1][1] if parts else before).append(line)
    return before, parts


def body(lines): return "\n".join(lines).strip()


def key(text): return " ".join(text.lower().split()).strip(" .!")       # titles or texts with the same key are the same


def nothing_needed(text): return key(text).startswith("nothing needed")        # a reason may follow


def live(entries): return [e for e in entries if e["fields"].get("Status") != "rejected"]


def read_entry(heading, lines, chapter):
    """'### Type: title', then '- Field: value' lines, then a blank line and the text. Returns the entry and its problems."""
    kind, _, title = heading.partition(":")
    kind, title = kind.strip().capitalize(), title.strip()
    if kind not in TYPES: return None, [f"unknown type '{kind}'"]
    needed = (*COMMON, *TYPES[kind][1])
    problems, fields, name = [], {}, None

    lines = body(lines).split("\n")
    while lines and lines[0].strip():                   # take lines off the top until the first blank one
        m = re.match(r"- ([^:]+):(.*)", lines[0])
        if not m and not name: break                    # no fields at all: this is already the text
        line = lines.pop(0)
        if not m: fields[name] += " " + line.strip(); continue          # a long value may run over several lines
        name = m[1].strip().capitalize()
        if name not in needed: problems.append(f"unknown field '{name}'")
        elif name in fields: problems.append(f"'{name}' is given twice")
        fields[name] = m[2].strip()
    fields = {n: value.strip().lower() if n in CHOICES else value.strip() for n, value in fields.items()}
    text = body(lines)
    entry = dict(kind=kind, title=title, fields=fields, text=text)

    if not title: problems.append("missing title")
    if not text: problems.append("missing text")
    problems += [f"missing '{n}'" for n in needed if not fields.get(n)]
    source = fields.get("Source")
    if source and not re.match(rf"ch\. {chapter}, *\S", source, re.I):
        problems.append(f"'Source' must read 'ch. {chapter}, section', not '{source}'")
    for n, allowed in CHOICES.items():
        if fields.get(n) and fields[n] not in allowed:
            problems.append(f"'{n}' must be {', '.join(allowed[:-1])} or {allowed[-1]}, not '{fields[n]}'")
    if kind == "Strategy idea" and text and not re.search(r"\bleads?\s+to\b.+\bbecause\b", text, re.S | re.I):
        problems.append("the text must say 'a change in X leads to Y because Z'")
    if kind == "Lesson" and text and not (nothing_needed(text) or re.search(r"\?\W*$", text)):
        problems.append("the text must end with a question, or be 'Nothing needed.'")
    if kind == "Skill candidate" and fields.get("Expected uses") and live([entry]):
        uses = re.match(r"\d{1,9}", fields["Expected uses"])
        if not uses or int(uses[0]) < 3: problems.append("unproven, 'Expected uses' must start with a number of at least 3")
    hidden = re.search(rf"^ *(###|\*\*) *({'|'.join(TYPES)}) *:.*", text, re.M | re.I)
    if hidden: problems.append(f"'{hidden[0].strip()}' inside the text looks like another entry")
    return entry, problems


def read_record(path):
    """Returns the entries of one record and its problems."""
    if path.stem not in UNITS or path.suffix.lower() != ".md":
        return [], [f"{path.name}: not the name of a unit, such as qt-03.md or hoait-06-ex01-05.md"]
    try: lines = path.read_text("utf-8-sig").strip().splitlines()
    except (OSError, UnicodeDecodeError): return [], [f"{path.name}: cannot be read as UTF-8 text"]
    unit, chapter = UNITS[path.stem]
    problems, entries = [], []
    note = lambda problem, where="": problems.append(f"{path.name}{where}: {problem}")

    # the outline: a title, then the four sections
    if not lines or not lines[0].startswith(f"# {unit}"): note(f"the first line must start with '# {unit}'")
    if sum(bool(re.match(FENCE, line)) for line in lines) % 2: note("a ``` code block is never closed")
    for level in (1, 4, 5, 6):
        for heading, _ in split(lines[1:], level)[1]:
            note(f"heading '{'#' * level} {heading}' has the wrong level; use ## for a section, ### for an entry")
    above, found = split(lines[1:], 2)
    for heading, _ in split(above, 3)[1]: note(f"'{heading}' may not stand above the first section")
    sections = {}
    for name, content in found:
        if name.capitalize() not in SECTIONS: note(f"unknown section '{name}'")
        elif name.capitalize() in sections: note(f"section '{name}' is given twice")
        else: sections[name.capitalize()] = content

    # what stands in each section: text before the first ###, then the ### parts
    text, parts = {}, {}
    for name in SECTIONS:
        before, parts[name] = split(sections.get(name, []), 3)
        text[name] = body(before)
    for name in ("Not read", "Entries"):
        if name not in sections: note(f"missing section '{name}'")
    for name in ("Not read", "Exercise"):
        for heading, _ in parts[name]: note(f"'{heading}' may not stand under '{name}'")
    if "Not read" in sections and not text["Not read"]: note("nothing written under 'Not read'")
    if "Entries" in sections and not parts["Entries"] and not text["Entries"]:
        note("'Entries' is empty; write 'Nothing found.' if that is the result")
    nothing_found = not parts["Entries"] and re.fullmatch("nothing found.*", text["Entries"], re.I)
    if text["Entries"] and not nothing_found: note("text under 'Entries' that belongs to no entry")
    if text["Answers"]: note("text under 'Answers' that belongs to no entry")

    for heading, content in parts["Entries"]:
        entry, wrong = read_entry(heading, content, chapter)
        for problem in wrong: note(problem, f", '{heading}'")
        if entry: entries.append(entry | dict(heading=heading, file=path.name, unit=unit))
    check_lessons(entries, parts["Answers"], text["Exercise"], note)
    return entries, problems


def check_lessons(entries, answers, exercise, note):
    """At most five lessons, each with a part under 'Answers': the answer, then 'For the project: ...'.
    Adds that last part to the lesson as 'project'."""
    lessons = [e for e in entries if e["kind"] == "Lesson"]
    titles, found = {key(e["title"]) for e in lessons}, {}
    for title, lines in answers:
        where = f", answer '{title}'"
        if key(title) in found: note("given twice", where)
        if key(title) not in titles: note("no lesson has this title", where)
        if not body(lines): note("missing text", where)
        found[key(title)] = (where, body(lines))
    for e in live(lessons):
        where, text = found.get(key(e["title"]), (None, ""))
        if where is None: note("no answer with this title under 'Answers'", f", '{e['heading']}'")
        if not text: continue                           # reported above
        answer, _, project = re.sub(r"(^|\n)for the project:", "\0", text, count=1, flags=re.I).partition("\0")
        project = project.strip(); e["project"] = project[:1].upper() + project[1:]
        if not e["project"]: note("must end with 'For the project: ...'; write 'nothing needed' if that is so", where)
        elif nothing_needed(e["text"]) and nothing_needed(e["project"]): note("neither side needs anything, so leave it out", f", '{e['heading']}'")
        elif not nothing_needed(e["text"]) and not answer.strip(): note("no answer before 'For the project:'", where)
    n = len(live(lessons))
    if n > 5: note(f"{n} lessons, at most 5 allowed")
    if not exercise and not all(nothing_needed(e["text"]) for e in live(lessons)): note("a question needs one exercise under 'Exercise'")


def duplicates(entries):
    """Entries of the same type that share a title or a text with an earlier one. Rejecting one settles it."""
    problems, seen = [], {}
    for e in live(entries):
        keys = [(e["kind"], part, key(e[part])) for part in ("title", "text") if e[part]]
        first = next((seen[k] for k in keys if k in seen), None)
        if first: problems.append(f"{e['file']}, '{e['heading']}': duplicate of '{first['heading']}' in {first['file']}")
        for k in keys: seen.setdefault(k, e)
    return problems


def list_text(kind, entries, title=None):
    """One combined list: accepted entries first, then proposed ones."""
    out = [f"# {title or kind}", "Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead."]
    for status, heading in (("accepted", "Accepted"), ("proposed", "Proposed, not reviewed yet")):
        chosen = [e for e in entries if e["kind"] == kind and e["fields"]["Status"] == status]
        out += [f"## {heading}"] + ([] if chosen else ["Nothing yet."])
        for e in chosen:
            section = e["fields"]["Source"].split(",", 1)[1].strip()
            fields = {"Source": f"{e['unit']}, {section} ([record](../{e['file']}))"} | {n: e["fields"][n] for n in ("Helps with", *TYPES[kind][1])}
            out += [f"### {e['title']}", e["text"], "\n".join(f"- {name}: {value}" for name, value in fields.items())]
    return "\n\n".join(out) + "\n"


def check(folder):
    """Read every record in the folder. Returns (problems, lists): messages, and {file name: text}.
    There are no lists while there are problems, so a half-read record cannot pass for a finished one."""
    folder = pathlib.Path(folder)
    if not folder.is_dir(): return [f"{folder.as_posix()}: no such folder"], {}
    order, problems, entries = list(UNITS), [], []
    files = [p for p in folder.iterdir() if p.is_file() and not p.name.startswith(".")]
    for path in sorted(files, key=lambda p: (order.index(p.stem) if p.stem in UNITS else len(order), p.name)):
        found, wrong = read_record(path)
        entries += found; problems += wrong
    if "sample.md" in [p.name for p in files] and (len(files) > 1 or folder.resolve().name != "sample"):
        problems.append("sample.md: the sample must stand alone in a folder named 'sample'")
    problems += duplicates(entries)
    if problems: return problems, {}
    lists = {file: list_text(kind, entries) for kind, (file, _) in TYPES.items()}
    rules = [e | dict(text=e["project"]) for e in live(entries) if e["kind"] == "Lesson" and not nothing_needed(e["project"])]
    return [], lists | {PROJECT_LIST: list_text("Lesson", rules, "Lessons, the project's side: answer the questions in lessons.md first")}


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "records")
    problems, lists = check(folder)
    if problems: sys.exit("\n".join(problems + [f"Problems found: {len(problems)}. The lists were not updated."]))
    (folder / "lists").mkdir(exist_ok=True)
    for file, text in lists.items(): (folder / "lists" / file).write_text(text, "utf-8")
    print(f"Records checked: {len(list(folder.glob('*.md')))}. No problems. Lists written to {folder / 'lists'}.")
