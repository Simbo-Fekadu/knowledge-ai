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

options =PdfPipelineOptions()
options.do_ocr=True
options.do_table_structure=True
options.document_timeout=120.0

converter = DocumentConverter(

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


result = converter.convert(
    "data/raw/invoice.pdf",
    max_num_pages=30,
    max_file_size=1 * 1024 * 1024
)

print(result.document.export_to_markdown())