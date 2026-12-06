
# hu-bible-refs

Hungarian Bible-reference parser and formatter for Python. It turns common forms such as `Jn 3:16`, `1Móz 1,1–3` and `Zsolt 23` into structured references without requiring a Bible text database or an internet connection.

**This is a new project.** It has no established users, download numbers, or contributor history yet. It is intended as a small reusable building block for Hungarian Bible apps, study tools, search boxes and imported notes. Contributions and reports of real-world reference formats are welcome.

## Install

From a checkout:

```bash
git clone https://github.com/pmatyi2008-code/hu-bible-refs.git
cd hu-bible-refs
pip install .
```

You can also run the CLI directly from the checkout:

```bash
python -m hubibleref "Jn 3:16"
```

## Use from Python

```python
from hubibleref import parse

ref = parse("1Móz 1,1–3")
print(ref.book)          # Genezis
print(ref.book_number)   # 1 (canonical order, 1–66)
print(ref.chapter)       # 1
print(ref.verse_start)   # 1
print(ref.verse_end)     # 3
print(ref.canonical)     # Genezis 1:1-3
```

The parser accepts Hungarian full book names and common abbreviations, optional accents, chapter-only references, `:` or `,` before a verse, and hyphen/en dash/em dash verse ranges. `parse_many()` accepts references separated by semicolons.

```python
from hubibleref import parse_many

refs = parse_many("Jn 3:16; Zsolt 23; Róm 8:28–30")
```

## CLI

```text
$ python -m hubibleref "János 3:16"
János 3:16 -> János 3:16
```

Invalid or unsupported input returns a clear error instead of guessing. This package parses references only; it does not contain Bible text, validate chapter or verse counts, or decide which translation a reference belongs to.

## Contributing

Issues and pull requests are welcome, especially for commonly used Hungarian book abbreviations and reference-writing conventions. Please include example inputs and the expected structured result. The project aims to remain dependency-free and usable offline.

## License

MIT. See [LICENSE](LICENSE).
