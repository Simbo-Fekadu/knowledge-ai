import hashlib
import threading
import time
import zipfile

from pathlib import Path

from schemas import (
    ParsedDocument,
    DocumentPage
)

SUPPORTED_TYPES={
    ".pdf",
    ".docx",
    ".txt",
    ".md"
}

MAX_FILE_SIZE= 10 * 1024 * 1024

MAX_PAGES = 30

MAX_ZIP_EXPANDED_SIZE = 50 * 1024 * 1024


class DocumentError(Exception):
    pass

class UnsupportedDocumentError(DocumentError):
    pass


class DocumentTooLargeError(DocumentError):
    pass


class DocumentParsingError( DocumentError):
    pass



def validate_file(
    path: Path,
    filename: str
):

    extension = (
        Path(filename).suffix.lower()
    )

    if extension not in SUPPORTED_TYPES:

        raise UnsupportedDocumentError(
            "Unsupported document format"
        )

    size = path.stat().st_size

    if size == 0:

        raise DocumentParsingError(
            "Document is empty"
        )

    if size > MAX_FILE_SIZE:

        raise DocumentTooLargeError(
            "Document exceeds size limit"
        )

    with path.open("rb") as file:

        header = file.read(1024)


    if extension == ".pdf":

        if not header.startswith(b"%PDF-"):

            raise DocumentParsingError(
                "Invalid PDF signature"
            )


    elif extension == ".docx":

        try:

            with zipfile.ZipFile(path) as archive:

                entries = archive.infolist()

                expanded_size = sum(
                    entry.file_size
                    for entry in entries
                )

                if expanded_size > MAX_ZIP_EXPANDED_SIZE:

                    raise DocumentTooLargeError(
                        "Expanded DOCX exceeds limit"
                    )

                names = set(
                    archive.namelist()
                )

                if "word/document.xml" not in names:

                    raise DocumentParsingError(
                        "Invalid DOCX structure"
                    )

        except zipfile.BadZipFile as error:

            raise DocumentParsingError(
                "Invalid DOCX archive"
            ) from error


    elif extension in {".txt", ".md"}:

        if b"\x00" in header:

            raise DocumentParsingError(
                "Invalid plain text document"
            )

    return extension



class DocumentService:

    def __init__(self):

        self._converter = None

        self._conversion_lock = (
            threading.Lock()
        )


    def _get_converter(self):

        if self._converter is None:

            from docling.datamodel.base_models import (
                InputFormat
            )

            from docling.datamodel.pipeline_options import (
                PdfPipelineOptions
            )

            from docling.document_converter import (
                DocumentConverter,
                PdfFormatOption
            )

            options = PdfPipelineOptions()

            options.do_ocr = True

            options.do_table_structure = True

            options.document_timeout = 120.0

            self._converter = DocumentConverter(

                allowed_formats=[
                    InputFormat.PDF,
                    InputFormat.DOCX
                ],

                format_options={
                    InputFormat.PDF: PdfFormatOption(
                        pipeline_options=options
                    )
                }
            )

        return self._converter


    def parse(
        self,
        path: Path,
        filename: str
    ) -> ParsedDocument:

        start = time.perf_counter()

        extension = validate_file(
            path,
            filename
        )

        raw_bytes = path.read_bytes()

        document_id = hashlib.sha256(
            raw_bytes
        ).hexdigest()

        pages = []

        page_count = None

        warnings = []


        if extension in {".txt", ".md"}:

            try:

                content = raw_bytes.decode(
                    "utf-8-sig"
                )

            except UnicodeError as error:

                raise DocumentParsingError(
                    "Unsupported text encoding"
                ) from error

            parser = "python-text"


        else:

            parser = "docling"

            try:

                with self._conversion_lock:

                    converter = self._get_converter()

                    result = converter.convert(

                        str(path),

                        max_num_pages=MAX_PAGES,

                        max_file_size=MAX_FILE_SIZE
                    )

                    status = result.status.value

                    if status not in {
                        "success",
                        "partial_success"
                    }:

                        raise DocumentParsingError(
                            "Document conversion failed"
                        )

                    if status == "partial_success":

                        warnings.append(
                            "Document conversion was partial"
                        )

                    document = result.document

                    content = (
                        document.export_to_markdown()
                    )

                    if extension == ".pdf":

                        page_numbers = sorted(
                            document.pages.keys()
                        )

                        page_count = len(page_numbers)

                        for number in page_numbers:

                            page_content = (
                                document.export_to_markdown(
                                    page_no=number
                                ).strip()
                            )

                            pages.append(
                                DocumentPage(
                                    page_number=number,
                                    content=page_content,
                                    character_count=len(
                                        page_content
                                    )
                                )
                            )

                        if not pages:

                            warnings.append(
                                "Page metadata unavailable"
                            )

            except DocumentError:

                raise

            except Exception as error:

                raise DocumentParsingError(
                    "Document could not be converted"
                ) from error


        content = content.strip()

        if not content:

            raise DocumentParsingError(
                "No readable content extracted"
            )

        elapsed = (
            time.perf_counter() - start
        )

        return ParsedDocument(

            document_id=document_id,

            filename=Path(filename).name,

            file_type=extension,

            content=content,

            character_count=len(content),

            word_count=len(content.split()),

            file_size_bytes=len(raw_bytes),

            page_count=page_count,

            pages=pages,

            parser=parser,

            processing_seconds=round(
                elapsed,
                3
            ),

            warnings=warnings
        )


document_service = DocumentService()
