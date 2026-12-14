"""Load markdown policies and split them into section-level chunks."""
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class Chunk:
    chunk_id: str
    document: str
    section: str
    text: str


def load_chunks(folder: str | Path) -> List[Chunk]:
    chunks: List[Chunk] = []
    for path in sorted(Path(folder).glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        title = re.search(r"^# (.+)$", raw, re.M)
        doc_title = title.group(1).strip() if title else path.stem
        parts = re.split(r"^## ", raw, flags=re.M)[1:]
        for i, part in enumerate(parts, 1):
            heading, _, body = part.partition("\n")
            body = body.strip()
            if not body:
                continue
            chunks.append(Chunk(f"{path.stem}#{i}", doc_title, heading.strip(), body))
    if not chunks:
        raise ValueError(f"No policy documents found in {folder}")
    return chunks
