"""Parse common Hungarian Bible references without a text database."""

from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata

__all__ = ["BibleReference", "ReferenceError", "parse", "parse_many"]


class ReferenceError(ValueError):
    """Raised when input is not a supported Hungarian Bible reference."""


@dataclass(frozen=True, slots=True)
class BibleReference:
    book_number: int
    book: str
    chapter: int
    verse_start: int | None = None
    verse_end: int | None = None

    @property
    def canonical(self) -> str:
        if self.verse_start is None:
            return f"{self.book} {self.chapter}"
        verses = str(self.verse_start)
        if self.verse_end is not None:
            verses += f"-{self.verse_end}"
        return f"{self.book} {self.chapter}:{verses}"


# Canonical Hungarian display names and accepted aliases. This is a practical
# abbreviation list, not a claim that one naming convention is universal.
_BOOKS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Genezis", ("1Móz", "1 Móz", "1Mózes", "1 Mózes", "Ter", "Teremtés", "Genezis")),
    ("Exodus", ("2Móz", "2 Móz", "2Mózes", "2 Mózes", "Kiv", "Kivonulás", "Exodus")),
    ("Leviticus", ("3Móz", "3 Móz", "3Mózes", "3 Mózes", "Lev", "Leviticus")),
    ("Numeri", ("4Móz", "4 Móz", "4Mózes", "4 Mózes", "Num", "Numeri")),
    ("Deuteronomium", ("5Móz", "5 Móz", "5Mózes", "5 Mózes", "Deut", "Deuteronomium")),
    ("Józsué", ("Józs", "Józsué")),
    ("Bírák", ("Bír", "Bírák")),
    ("Ruth", ("Rut", "Ruth")),
    ("1Sámuel", ("1Sám", "1 Sám", "1Sámuel", "1 Sámuel")),
    ("2Sámuel", ("2Sám", "2 Sám", "2Sámuel", "2 Sámuel")),
    ("1Királyok", ("1Kir", "1 Kir", "1Királyok", "1 Királyok")),
    ("2Királyok", ("2Kir", "2 Kir", "2Királyok", "2 Királyok")),
    ("1Krónikák", ("1Krón", "1 Krón", "1Krónikák", "1 Krónikák")),
    ("2Krónikák", ("2Krón", "2 Krón", "2Krónikák", "2 Krónikák")),
    ("Ezra", ("Ezsd", "Ezra", "Ezsdrás")),
    ("Nehemiás", ("Neh", "Nehemiás")),
    ("Eszter", ("Eszt", "Eszter")),
    ("Jób", ("Jób",)),
    ("Zsoltárok", ("Zsolt", "Zsoltárok", "Zsoltár")),
    ("Példabeszédek", ("Péld", "Példabeszédek")),
    ("Prédikátor", ("Préd", "Prédikátor", "Prédikátor könyve")),
    ("Énekek éneke", ("Én", "Énekek", "Énekek éneke")),
    ("Ézsaiás", ("Ézs", "És", "Ézsaiás")),
    ("Jeremiás", ("Jer", "Jeremiás")),
    ("Jeremiás siralmai", ("JSir", "JerSir", "Jeremiás siralmai")),
    ("Ezékiel", ("Ez", "Ezék", "Ezékiel")),
    ("Dániel", ("Dán", "Dániel")),
    ("Hóseás", ("Hós", "Hóseás")),
    ("Jóel", ("Jóel",)),
    ("Ámósz", ("Ám", "Ámósz")),
    ("Abdiás", ("Abd", "Abdiás")),
    ("Jónás", ("Jón", "Jónás")),
    ("Mikeás", ("Mik", "Mikeás")),
    ("Náhum", ("Náh", "Náhum")),
    ("Habakuk", ("Hab", "Habakuk")),
    ("Zofóniás", ("Zof", "Zofóniás")),
    ("Aggeus", ("Agg", "Aggeus")),
    ("Zakariás", ("Zak", "Zakariás")),
    ("Malakiás", ("Mal", "Malakiás")),
    ("Máté", ("Mt", "Mát", "Máté")),
    ("Márk", ("Mk", "Márk")),
    ("Lukács", ("Lk", "Luk", "Lukács")),
    ("János", ("Jn", "Ján", "János")),
    ("Apostolok cselekedetei", ("ApCsel", "Csel", "Apostolok cselekedetei")),
    ("Rómaiak", ("Róm", "Róma", "Rómaiak")),
    ("1Korinthusiak", ("1Kor", "1 Kor", "1Korinthusiak", "1 Korinthusiak")),
    ("2Korinthusiak", ("2Kor", "2 Kor", "2Korinthusiak", "2 Korinthusiak")),
    ("Galaták", ("Gal", "Galaták")),
    ("Efézusiak", ("Ef", "Efézusiak")),
    ("Filippiek", ("Fil", "Filippiek")),
    ("Kolosséiak", ("Kol", "Kolosséiak")),
    ("1Thesszalonikaiak", ("1Thessz", "1 Thessz", "1Thesszalonikaiak")),
    ("2Thesszalonikaiak", ("2Thessz", "2 Thessz", "2Thesszalonikaiak")),
    ("1Timóteus", ("1Tim", "1 Tim", "1Timóteus")),
    ("2Timóteus", ("2Tim", "2 Tim", "2Timóteus")),
    ("Titusz", ("Tit", "Titusz")),
    ("Filemon", ("Filem", "Filemon")),
    ("Zsidók", ("Zsid", "Zsidók", "Zsidókhoz írt levél")),
    ("Jakab", ("Jak", "Jakab")),
    ("1Péter", ("1Pt", "1 Pt", "1Pét", "1 Pét", "1Péter")),
    ("2Péter", ("2Pt", "2 Pt", "2Pét", "2 Pét", "2Péter")),
    ("1János", ("1Jn", "1 Jn", "1Ján", "1 Ján", "1János")),
    ("2János", ("2Jn", "2 Jn", "2Ján", "2 Ján", "2János")),
    ("3János", ("3Jn", "3 Jn", "3Ján", "3 Ján", "3János")),
    ("Júdás", ("Júd", "Júdás")),
    ("Jelenések", ("Jel", "Jelenések", "Jelenések könyve")),
)


def _norm(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


_ALIASES = sorted(
    ((alias, number, name) for number, (name, aliases) in enumerate(_BOOKS, start=1) for alias in (name, *aliases)),
    key=lambda item: len(_norm(item[0])),
    reverse=True,
)


def parse(text: str) -> BibleReference:
    """Parse one Hungarian reference such as ``Jn 3:16`` or ``Zsolt 23``."""
    if not isinstance(text, str) or not text.strip():
        raise ReferenceError("A reference must be a non-empty string.")
    value = text.strip()
    normalized = _norm(value)
    for alias, number, name in _ALIASES:
        key = _norm(alias)
        if not normalized.startswith(key):
            continue
        rest = value[len(alias):].strip()
        if not rest or not (rest[0].isdigit()):
            continue
        match = re.fullmatch(r"(\d+)(?:\s*[:,.]\s*(\d+)(?:\s*[-–—]\s*(\d+))?)?", rest)
        if not match:
            continue
        chapter = int(match.group(1))
        start = int(match.group(2)) if match.group(2) else None
        end = int(match.group(3)) if match.group(3) else None
        if chapter < 1 or (start is not None and start < 1) or (end is not None and end < start):
            raise ReferenceError("Chapter and verse numbers must be positive; ranges must ascend.")
        return BibleReference(number, name, chapter, start, end)
    raise ReferenceError(f"Unsupported Hungarian Bible reference: {text!r}")


def parse_many(text: str) -> list[BibleReference]:
    """Parse semicolon-separated references."""
    if not isinstance(text, str) or not text.strip():
        raise ReferenceError("Provide one or more references separated by semicolons.")
    return [parse(part) for part in text.split(";") if part.strip()]


def main() -> None:
    """Command-line interface for parsing one or more references."""
    import argparse

    parser = argparse.ArgumentParser(description="Parse Hungarian Bible references offline.")
    parser.add_argument("reference", help="Reference or semicolon-separated references")
    args = parser.parse_args()
    try:
        refs = parse_many(args.reference) if ";" in args.reference else [parse(args.reference)]
    except ReferenceError as exc:
        parser.error(str(exc))
    for ref in refs:
        print(f"{args.reference} -> {ref.canonical}")


if __name__ == "__main__":
    main()
