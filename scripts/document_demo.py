
from pathlib import Path

from docling.document_converter import (
    DocumentConverter
)

converter = DocumentConverter()

source = Path(
    "data/raw/invoice.pdf"
)

result = converter.convert(
    str(source)
)


document = result.document
markdown = document.export_to_markdown()
print(markdown)

output=Path(
    "data/processed/invoice.md"
)

output.parent.mkdir(
    parents=True,
    exist_ok=True
)

output.write_text(
    markdown,
    encoding="utf-8"
)

print(f"\nSaved to: {output}")