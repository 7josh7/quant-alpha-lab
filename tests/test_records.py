"""Chapter records go in; problems and combined lists come out. Each check is shown to fail on a bad record."""
import pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from alphalab import records

SAMPLE = pathlib.Path(__file__).resolve().parents[1] / "records" / "sample"


class Sample(unittest.TestCase):
    def test_passes_and_fills_the_right_lists(self):
        problems, lists = records.check(SAMPLE)
        self.assertEqual(problems, [])
        for file, title in {"strategy-ideas.md": "Lemons after a frost", "skill-candidates.md": "Compare a table with its summary",
                            "claims-to-check.md": "Lemonade sales double in hot weeks", "resources.md": "Frost warning archive",
                            "decide-later.md": "Which lemon price to use"}.items():
            self.assertEqual([f for f, text in lists.items() if f"### {title}\n" in text], [file])
        self.assertEqual([f for f, text in lists.items() if "### Fees against edge\n" in text], ["lessons.md", "lessons-project.md"])


def check(files, folder="records"):
    """Write {file name: text or bytes} to a fresh folder and check it."""
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d, folder); d.mkdir()
        for name, text in files.items():
            pathlib.Path(d, name).write_bytes(text if isinstance(text, bytes) else text.encode())
        return records.check(d)


def broken(*edits):
    """The sample with some of its text replaced. Returns the problems this causes."""
    text = (SAMPLE / "sample.md").read_text("utf-8")
    for old, new in edits:
        assert old in text, old
        text = text.replace(old, new, 1)
    return check({"sample.md": text}, "sample")[0]


class BadEntry(unittest.TestCase):
    def test_unknown_type(self):
        self.assertEqual(broken(("### Claim to check:", "### Claim to chek:")),
            ["sample.md, 'Claim to chek: Lemonade sales double in hot weeks': unknown type 'Claim to chek'"])

    def test_missing_source_or_required_field(self):
        for old, entry, field in (
                ("- Source: ch. 0, Further reading\n", "Resource: Frost warning archive", "Source"),
                ("- Status: accepted\n", "Lesson: Fees against edge", "Status"),
                ("- Helps with: both\n", "Lesson: Fees against edge", "Helps with"),
                ("- Market: lemon futures (invented)\n", "Strategy idea: Lemons after a frost", "Market"),
                ("- Costs: 10 bp each way, more on frost days\n", "Strategy idea: Lemons after a frost", "Costs"),
                ("- Expected uses: 6 (every chapter with a results table)\n", "Skill candidate: Compare a table with its summary", "Expected uses"),
                ("- Access: free\n", "Resource: Frost warning archive", "Access"),
                ("- Link status: not checked\n", "Resource: Frost warning archive", "Link status"),
                ("- Revisit: before any idea on lemons is tested\n", "Decide later: Which lemon price to use", "Revisit")):
            with self.subTest(field):
                expected = [f"sample.md, '{entry}': missing '{field}'"]
                self.assertEqual(broken((old, "")), expected)                                   # the line is gone
                self.assertEqual(broken((old, old.split(":")[0] + ":\n")), expected)            # the line is empty

    def test_missing_title_or_text(self):
        self.assertEqual(broken(("### Resource: Frost warning archive", "### Resource:")), ["sample.md, 'Resource:': missing title"])
        self.assertEqual(broken(("Daily warnings by region. Would supply the data for the frost idea.", "")),
            ["sample.md, 'Resource: Frost warning archive': missing text"])

    def test_long_field_may_wrap(self):
        text = (SAMPLE / "sample.md").read_text("utf-8").replace("each way, more on", "each way,\n  more on")
        problems, lists = check({"sample.md": text}, "sample")
        self.assertEqual(problems, [])
        self.assertIn("- Costs: 10 bp each way, more on frost days\n", lists["strategy-ideas.md"])

    def test_ordinary_ways_of_writing_markdown_pass(self):
        for old, new in (("### Resource: Frost warning archive\n", "### Resource: Frost warning archive\n\n"),      # a formatter adds this line
                         ("leads to higher", "leads\nto higher"),
                         ("lost to fees change?", "lost to **fees change?**"),
                         ("Source: ch. 0, Fees", "Source: Ch. 0, Fees"),
                         ("## Not read", "## Not Read"),
                         ("Daily warnings by region.", "~~~\n# a comment\n~~~"),
                         ("Daily warnings by region.", "```one line```"),
                         ("### Resource", " ### Resource")):
            with self.subTest(new): self.assertEqual(broken((old, new)), [])

    def test_unindented_wrap_belongs_to_the_field(self):
        self.assertEqual(broken(("- Link status: not checked\n\n", "- Link status: not\nchecked\n\n")), [])
        self.assertEqual(broken(("- Link status: not checked\n\nDaily", "- Link: x\n- Link status: not checked\nDaily"),
                                ("- Link: https://example.com/frost\n", ""))[0], "sample.md, 'Resource: Frost warning archive': missing text")

    def test_misspelt_or_repeated_field(self):
        self.assertEqual(broken(("- Kind: dataset", "- Kind: dataset\n- Knd: tool")),
            ["sample.md, 'Resource: Frost warning archive': unknown field 'Knd'"])
        self.assertEqual(broken(("- Kind: dataset", "- Kind: dataset\n- Kind: tool")),
            ["sample.md, 'Resource: Frost warning archive': 'Kind' is given twice"])

    def test_source_names_this_chapter_and_a_section(self):
        for bad in ("ch. 0", "Fees", "ch. 4, Fees", "page 12"):
            self.assertEqual(broken(("- Source: ch. 0, Fees", f"- Source: {bad}")),
                [f"sample.md, 'Lesson: Fees against edge': 'Source' must read 'ch. 0, section', not '{bad}'"])

    def test_values_outside_the_fixed_choices(self):
        for old, new, entry, rule in (
                ("Status: accepted", "Status: maybe", "Lesson: Fees against edge", "'Status' must be proposed, accepted or rejected"),
                ("Helps with: both", "Helps with: nobody", "Lesson: Fees against edge", "'Helps with' must be platform, strategy or both"),
                ("Access: free", "Access: cheap", "Resource: Frost warning archive", "'Access' must be free or paid"),
                ("Link status: not checked", "Link status: fine", "Resource: Frost warning archive",
                 "'Link status' must be works, broken, not checked or no link")):
            self.assertEqual(broken((old, new)), [f"sample.md, '{entry}': {rule}, not '{new.split(': ')[1]}'"])

    def test_capital_letters_do_not_matter(self):
        self.assertEqual(broken(("- Status: accepted", "- status: Accepted"), ("### Claim to check:", "### claim To check:")), [])

    def test_unproven_skill_candidate(self):
        for uses, ok in (("2", False), ("0", False), ("3", True), ("several", False), ("9" * 5000, True)):
            problem = ("sample.md, 'Skill candidate: Compare a table with its summary': unproven, "
                       "'Expected uses' must start with a number of at least 3")
            self.assertEqual(broken(("Expected uses: 6 (every", f"Expected uses: {uses} (every")), [] if ok else [problem])

    def test_rejecting_an_unproven_skill_settles_it(self):
        self.assertEqual(broken(("- Status: proposed\n- Expected uses: 6", "- Status: rejected\n- Expected uses: 1")), [])

    def test_strategy_idea_needs_change_effect_and_cause(self):
        for old, new in ((" because growers", "; growers"), ("leads to", "and")):
            self.assertEqual(broken((old, new)),
                ["sample.md, 'Strategy idea: Lemons after a frost': the text must say 'a change in X leads to Y because Z'"])


class Lessons(unittest.TestCase):
    QUESTION = "\n### Lesson: Extra {0}\n- Source: ch. 0, Fees\n- Helps with: both\n- Status: {1}\n\nWhat is extra {0}?\n"
    ANSWER = "\n### Extra {0}\n\nAnswer {0}.\n\nFor the project: rule {0}.\n"

    def with_extra(self, *statuses):
        """The sample, which has one lesson, plus one more for each status."""
        return broken(("\n## Exercise\n", "".join(self.QUESTION.format(i, s) for i, s in enumerate(statuses)) + "\n## Exercise\n"),
                      ("\n## Answers\n", "\n## Answers\n" + "".join(self.ANSWER.format(i) for i in range(len(statuses)))))

    def test_at_most_five(self):
        self.assertEqual(self.with_extra(*["proposed"] * 4), [])
        self.assertEqual(self.with_extra(*["proposed"] * 5), ["sample.md: 6 lessons, at most 5 allowed"])

    def test_rejected_ones_do_not_count(self):
        self.assertEqual(self.with_extra(*["proposed"] * 4, "rejected"), [])

    def test_rejected_question_needs_no_answer(self):
        extra = self.QUESTION.format(1, "rejected")
        self.assertEqual(broken(("\n## Exercise\n", extra + "\n## Exercise\n")), [])

    def test_must_be_a_question(self):
        self.assertEqual(broken(("lost to fees change?", "lost to fees change.")),
            ["sample.md, 'Lesson: Fees against edge': the text must end with a question, or be 'Nothing needed.'"])

    def test_answer_is_kept_apart_and_required(self):
        self.assertEqual(broken(("### Fees against edge\n\nNo.", "### Fees\n\nNo.")),
            ["sample.md, answer 'Fees': no lesson has this title",
             "sample.md, 'Lesson: Fees against edge': no answer with this title under 'Answers'"])
        self.assertEqual(broken(("### Fees against edge\n\nNo.", "### Fees against edge\n\n### Fees against edge\n\nNo.")),
            ["sample.md, answer 'Fees against edge': missing text", "sample.md, answer 'Fees against edge': given twice"])

    def test_each_side_has_its_own_list_and_the_questions_are_not_spoiled(self):
        lists, rule = records.check(SAMPLE)[1], "Give every result before and after fees, on the same line."
        self.assertEqual([f for f, text in lists.items() if rule in text], ["lessons-project.md"])
        self.assertNotIn("fees still take three quarters", "".join(lists.values()))

    def test_project_side_is_required(self):
        for new in ("", "For the project:"):
            self.assertEqual(broken(("For the project: give every result before and after fees, on the same line.", new)),
                ["sample.md, answer 'Fees against edge': must end with 'For the project: ...'; write 'nothing needed' if that is so"])

    def test_answer_itself_is_required(self):
        self.assertEqual(broken(("No. Earnings and fees both double, so fees still take three quarters. "
                                 "Selling more helps only if the fee per cup falls.\n", "")),
            ["sample.md, answer 'Fees against edge': no answer before 'For the project:'"])

    def test_one_side_may_need_nothing_but_not_both(self):
        question = ("A lemonade stand earns 4 cents a cup before fees and pays 3 cents a cup in fees. If it sells twice as many cups at\n"
                    "the same prices, does the share of its earnings lost to fees change?", "Nothing needed.")
        answer = ("No. Earnings and fees both double, so fees still take three quarters. Selling more helps only if the fee per cup falls.\n", "")
        exercise = ("Work out the fee per cup at which the stand stops earning anything. Then do the same for H3 with `diagnose.py`.", "")
        rule = ("give every result before and after fees, on the same line.", "nothing needed.")
        self.assertEqual(broken(question, answer, exercise), [])
        self.assertEqual(broken(rule), [])
        self.assertEqual(broken(question, answer, exercise, rule), ["sample.md, 'Lesson: Fees against edge': neither side needs anything, so leave it out"])

    def test_project_side_with_nothing_needed_stays_out_of_its_list(self):
        for nothing in ("Nothing needed.", "nothing needed. The lab already does it."):
            text = (SAMPLE / "sample.md").read_text("utf-8").replace("give every result before and after fees, on the same line.", nothing)
            lists = check({"sample.md": text}, "sample")[1]
            self.assertIn("### Fees against edge", lists["lessons.md"])
            self.assertNotIn("### Fees against edge", lists["lessons-project.md"])

    def test_needs_one_exercise(self):
        self.assertEqual(broken(("## Exercise\n\nWork out the fee per cup at which the stand stops earning anything. "
                                 "Then do the same for H3 with `diagnose.py`.\n", "")),
            ["sample.md: a question needs one exercise under 'Exercise'"])


RECORD = """# {0}: a test

## Not read

Nothing: all of it was read.

## Entries

{1}"""
ENTRY = "### Claim to check: {title}\n- Source: ch. {ch}, Fees\n- Helps with: platform\n- Proposed check: run it\n- Status: {status}\n\n{text}\n\n"


class AcrossEntries(unittest.TestCase):
    def two(self, **second):
        """Two records with one entry each; the second is the first with some parts changed."""
        first = dict(title="Show the fee", ch=1, status="accepted", text="Give results before and after fees.")
        return check({"qt-01.md": RECORD.format("QT ch. 1", ENTRY.format(**first)),
                      "hoait-02.md": RECORD.format("HOAIT ch. 2", ENTRY.format(**first | {"ch": 2} | second))})

    def test_duplicate_in_another_record(self):
        for second in (dict(title="show the FEE!", text="Other words."), dict(title="Other", text="Give results before\nand after fees")):
            self.assertEqual(self.two(**second)[0],
                [f"hoait-02.md, 'Claim to check: {second['title']}': duplicate of 'Claim to check: Show the fee' in qt-01.md"])
        self.assertEqual(self.two(title="Other", text="Other words.")[0], [])
        self.assertEqual(self.two(title="Show the fee > 1", text="Other words.")[0], [])

    def test_symbols_tell_entries_apart(self):
        entry = lambda title: ENTRY.format(title=title, ch=1, status="proposed", text=title + " in dev.")
        self.assertEqual(check({"qt-01.md": RECORD.format("QT ch. 1", entry("Sharpe > 1") + entry("Sharpe < 1"))})[0], [])

    def test_duplicate_in_the_same_record(self):
        entry = ENTRY.format(title="Show the fee", ch=1, status="proposed", text="Some text.")
        self.assertEqual(check({"qt-01.md": RECORD.format("QT ch. 1", entry + entry)})[0],
            ["qt-01.md, 'Claim to check: Show the fee': duplicate of 'Claim to check: Show the fee' in qt-01.md"])

    def test_rejecting_a_duplicate_settles_it(self):
        problems, lists = self.two(status="rejected")
        self.assertEqual(problems, [])
        self.assertEqual(lists["claims-to-check.md"].count("### Show the fee"), 1)


class Lists(unittest.TestCase):
    def test_rejected_entries_stay_out(self):
        text = "".join(records.check(SAMPLE)[1].values())
        self.assertIn("Lemons after a frost", text)
        self.assertNotIn("Tuesday", text)

    def test_accepted_and_proposed_are_told_apart(self):
        entry = lambda title, status: ENTRY.format(title=title, ch=1, status=status, text=title + " text.")
        text = check({"qt-01.md": RECORD.format("QT ch. 1", entry("Waiting", "proposed") + entry("Agreed", "accepted"))})[1]["claims-to-check.md"]
        order = [text.index(x) for x in ("## Accepted", "### Agreed", "## Proposed, not reviewed yet", "### Waiting")]
        self.assertEqual(order, sorted(order))

    def test_entries_follow_the_reading_order_and_name_their_unit(self):
        entry = lambda ch: ENTRY.format(title=f"Lesson {ch}", ch=ch, status="accepted", text=f"Text {ch}.")
        text = check({"hoait-01.md": RECORD.format("HOAIT ch. 1", entry(1)), "qt-02.md": RECORD.format("QT ch. 2", entry(2))})[1]["claims-to-check.md"]
        self.assertLess(text.index("Lesson 2"), text.index("Lesson 1"))
        self.assertIn("- Source: QT ch. 2, Fees ([record](../qt-02.md))", text)

    def test_empty_lists_say_so_and_all_lists_warn_against_editing(self):
        for text in check({"qt-01.md": RECORD.format("QT ch. 1", "Nothing found.\n")})[1].values():
            self.assertIn("Nothing yet.", text)
            self.assertIn("do not edit", text)

    def test_no_lists_while_there_are_problems(self):
        self.assertEqual(check({"qt-01.md": RECORD.format("QT ch. 1", ENTRY.format(title="", ch=1, status="accepted", text="x"))})[1], {})


class WholeRecord(unittest.TestCase):
    EMPTY = RECORD.format("QT ch. 1", "Nothing found.\n")

    def test_empty_record_passes(self):
        self.assertEqual(check({"qt-01.md": self.EMPTY})[0], [])
        self.assertEqual(check({"qt-01.md": self.EMPTY.replace("Nothing found.", "Nothing found in this chapter.")})[0], [])

    def test_all_twenty_units_are_known(self):
        names = [f"qt-0{n}" for n in range(1, 9)] + [f"hoait-0{n}" for n in (1, 2, 3, 4, 5, 7, 8, 9)] + [
            "hoait-06-ex01-05", "hoait-06-ex06-10", "hoait-06-ex11-15", "hoait-06-ex16-19"]
        self.assertEqual(len(names), 20)
        titles = [n.upper().replace("-0", " ch. ") for n in names[:16]] + [f"HOAIT ch. 6, examples {x}" for x in ("1-5", "6-10", "11-15", "16-19")]
        self.assertEqual(check({f"{n}.md": RECORD.format(t, "Nothing found.\n") for n, t in zip(names, titles)})[0], [])

    def test_must_say_what_was_not_read(self):
        self.assertEqual(check({"qt-01.md": self.EMPTY.replace("Nothing: all of it was read.", "")})[0],
            ["qt-01.md: nothing written under 'Not read'"])

    def test_sections(self):
        for old, new, problem in (
                ("## Entries", "## Entrys", ["unknown section 'Entrys'", "missing section 'Entries'"]),
                ("## Not read", "## Entries\n\nNothing found.\n\n## Not read", ["section 'Entries' is given twice"]),
                ("Nothing found.\n", "", ["'Entries' is empty; write 'Nothing found.' if that is the result"]),
                ("# QT ch. 1: a test", "# QT ch. 2: a test", ["the first line must start with '# QT ch. 1'"])):
            self.assertEqual(check({"qt-01.md": self.EMPTY.replace(old, new)})[0], [f"qt-01.md: {p}" for p in problem])

    def test_nothing_is_dropped_in_silence(self):
        entry = ENTRY.format(title="A", ch=1, status="accepted", text="B")
        for added, problem in (
                ("**Claim to check: lost**\n\nLost text.\n\n" + entry, "text under 'Entries' that belongs to no entry"),
                (entry + "#### Claim to check: lost\n", "heading '#### Claim to check: lost' has the wrong level; use ## for a section, ### for an entry"),
                (entry + "# Claim to check: lost\n", "heading '# Claim to check: lost' has the wrong level; use ## for a section, ### for an entry"),
                (entry + "####Claim to check: lost\n", "heading '#### Claim to check: lost' has the wrong level; use ## for a section, ### for an entry"),
                (entry + "## Exercise\n\n### Claim to check: lost\n", "'Claim to check: lost' may not stand under 'Exercise'"),
                (entry + "## Answers\n\nLost text.\n", "text under 'Answers' that belongs to no entry")):
            with self.subTest(added):
                self.assertEqual(check({"qt-01.md": self.EMPTY.replace("Nothing found.\n", added)})[0], ["qt-01.md: " + problem])

    def test_entry_hidden_above_the_sections_or_inside_another_entry(self):
        entry, lost = ENTRY.format(title="A", ch=1, status="accepted", text="B"), ENTRY.format(title="lost", ch=1, status="accepted", text="C")
        self.assertEqual(check({"qt-01.md": self.EMPTY.replace("## Not read", lost + "## Not read")})[0],
            ["qt-01.md: 'Claim to check: lost' may not stand above the first section"])
        for hidden, shown in (("```\n" + lost + "```\n", "### Claim to check: lost"), ("**Claim to check: lost**\n", "**Claim to check: lost**")):
            self.assertEqual(check({"qt-01.md": self.EMPTY.replace("Nothing found.\n", entry + hidden)})[0],
                [f"qt-01.md, 'Claim to check: A': '{shown}' inside the text looks like another entry"])

    def test_heading_with_a_slip_in_the_spaces_still_counts(self):
        entry = lambda title: ENTRY.format(title=title, ch=1, status="accepted", text=title + " text.")
        for slip in ("###", " ### "):
            text = self.EMPTY.replace("Nothing found.\n", entry("A") + entry("B").replace("### ", slip))
            self.assertIn("### B\n", check({"qt-01.md": text})[1]["claims-to-check.md"])

    def test_text_may_start_a_line_with_a_number_sign(self):
        self.assertEqual(broken(("Daily warnings by region.", "Daily warnings by region, see ticket\n#5 for more.")), [])

    def test_malformed_files_are_reported(self):
        self.assertEqual(check({"qt-01.md": b"\xff\xfe\x00\x81"})[0], ["qt-01.md: cannot be read as UTF-8 text"])
        self.assertEqual(check({"qt-1.md": self.EMPTY})[0], ["qt-1.md: not the name of a unit, such as qt-03.md or hoait-06-ex01-05.md"])
        for name in ("qt-01.md.txt", "qt-01.markdown"):
            self.assertEqual(check({name: self.EMPTY})[0], [f"{name}: not the name of a unit, such as qt-03.md or hoait-06-ex01-05.md"])
        self.assertEqual(check({"qt-01.md": ""})[0], ["qt-01.md: the first line must start with '# QT ch. 1'",
            "qt-01.md: missing section 'Not read'", "qt-01.md: missing section 'Entries'"])
        self.assertEqual(records.check("no/such/folder"), (["no/such/folder: no such folder"], {}))

    def test_code_may_hold_hash_lines(self):
        code = "```python\n## not a heading\n### nor this\n```"
        text = self.EMPTY.replace("Nothing found.\n", ENTRY.format(title="A", ch=1, status="accepted", text=code))
        problems, lists = check({"qt-01.md": text})
        self.assertEqual(problems, [])
        self.assertIn(code, lists["claims-to-check.md"])
        self.assertEqual(check({"qt-01.md": text.replace("this\n```", "this")})[0], ["qt-01.md: a ``` code block is never closed"])

    def test_windows_files_are_fine(self):
        self.assertEqual(check({"qt-01.md": b"\xef\xbb\xbf" + self.EMPTY.replace("\n", "\r\n").encode()})[0], [])

    def test_sample_cannot_reach_the_real_lists(self):
        sample, problem = (SAMPLE / "sample.md").read_text("utf-8"), "sample.md: the sample must stand alone in a folder named 'sample'"
        self.assertEqual(check({"sample.md": sample}), ([problem], {}))
        self.assertEqual(check({"qt-01.md": self.EMPTY, "sample.md": sample}, "sample"), ([problem], {}))

    def test_every_problem_is_reported_at_once(self):
        bad = self.EMPTY.replace("Nothing found.\n", ENTRY.format(title="A", ch=1, status="maybe", text="B") + ENTRY.format(title="", ch=1, status="accepted", text=""))
        self.assertEqual(check({"qt-01.md": bad, "qt-02.md": b"\xff"})[0], [
            "qt-01.md, 'Claim to check: A': 'Status' must be proposed, accepted or rejected, not 'maybe'",
            "qt-01.md, 'Claim to check:': missing title", "qt-01.md, 'Claim to check:': missing text",
            "qt-02.md: cannot be read as UTF-8 text"])


if __name__ == "__main__": unittest.main()
