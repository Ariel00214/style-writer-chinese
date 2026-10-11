import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).with_name("authors.json")

@dataclass(frozen=True)
class AuthorRecord:
    id: str
    name: str
    aliases: tuple[str, ...]
    keywords: tuple[str, ...]
    wikidata_id: str | None = None

    @property
    def search_terms(self) -> tuple[str, ...]:
        return (self.name, *self.aliases, *self.keywords, self.id)

@lru_cache(maxsize=1)
def load_authors() -> tuple[AuthorRecord, ...]:
    rows = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return tuple(AuthorRecord(
        id=row["id"], name=row["name"], aliases=tuple(row.get("aliases", [])),
        keywords=tuple(row.get("keywords", [])), wikidata_id=row.get("wikidata_id")
    ) for row in rows)

@lru_cache(maxsize=1)
def authors_by_id() -> dict[str, AuthorRecord]:
    return {author.id: author for author in load_authors()}
