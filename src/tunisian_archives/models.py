"""Explicit unknown values preserve the distinction between records and evidence."""

from dataclasses import dataclass, field


@dataclass
class Document:
    ark: str
    source_url: str
    title: str | None = None
    authors: list[str] = field(default_factory=list)
    publication_date: str | None = None
    publication_year: int | None = None
    publishers: list[str] = field(default_factory=list)
    institutions: list[str] = field(default_factory=list)
    languages: list[str] = field(default_factory=list)
    rights: list[str] = field(default_factory=list)
    subjects: list[str] = field(default_factory=list)
    types: list[str] = field(default_factory=list)
    page_count: int | None = None
    indexed_text: bool | None = None
