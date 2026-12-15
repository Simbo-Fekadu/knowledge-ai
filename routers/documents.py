
import tempfile

from pathlib import Path

from fastapi import (
    APIRouter,
    File,
    UploadFile,
    HTTPException
)

from starlette.concurrency import (
    run_in_threadpool
)

from schemas import ParsedDocument

from services.document_service import (
    document_service,
    SUPPORTED_TYPES,
    MAX_FILE_SIZE,
    UnsupportedDocumentError,
    DocumentTooLargeError,
    DocumentParsingError
)



import httpx

from ollama import ResponseError

from pydantic import ValidationError

from schemas import (
    InvoiceRequest,
    InvoiceFileResponse
)

from services.invoice_service import (
    invoice_service
)






router = APIRouter(
    tags=["Documents"]
)


async def parse_uploaded_file(
    file: UploadFile
) -> ParsedDocument:

    temporary_path = None

    filename = file.filename or ""

    extension = (
        Path(filename).suffix.lower()
    )

    try:

        if extension not in SUPPORTED_TYPES:

            raise UnsupportedDocumentError(
                "Unsupported document format"
            )

        content = await file.read(
            MAX_FILE_SIZE + 1
        )

        if len(content) > MAX_FILE_SIZE:

            raise DocumentTooLargeError(
                "File exceeds 10 MB limit"
            )

        with tempfile.NamedTemporaryFile(

            suffix=extension,

            delete=False

        ) as temporary:

            temporary_path = Path(
                temporary.name
            )

            temporary.write(content)

        return await run_in_threadpool(

            document_service.parse,

            temporary_path,

            filename
        )


    except UnsupportedDocumentError as error:

        raise HTTPException(

            status_code=415,

            detail=str(error)

        ) from error


    except DocumentTooLargeError as error:

        raise HTTPException(

            status_code=413,

            detail=str(error)

        ) from error


    except DocumentParsingError as error:

        raise HTTPException(

            status_code=422,

            detail=str(error)

        ) from error


    finally:

        try:

            if temporary_path is not None:

                temporary_path.unlink(
                    missing_ok=True
                )

        finally:

            await file.close()


@router.post(
    "/documents/parse",
    response_model=ParsedDocument
)
async def parse_document(

    file: UploadFile = File(...)

):

    return await parse_uploaded_file(file)


@router.post(

    "/invoices/extract-file",

    response_model=InvoiceFileResponse

)
async def extract_invoice_file(

    file: UploadFile = File(...)

):

    document = await parse_uploaded_file(
        file
    )

    if document.warnings:

        raise HTTPException(

            status_code=422,

            detail=(
                "Document requires review "
                "before invoice extraction"
            )
        )

    try:

        request = InvoiceRequest(
            text=document.content
        )

    except ValidationError as error:

        raise HTTPException(

            status_code=422,

            detail=(
                "Extracted document text is "
                "outside the invoice input limits"
            )

        ) from error


    try:

        extraction = (
            await invoice_service.extract(
                request.text
            )
        )

    except ValidationError as error:

        raise HTTPException(

            status_code=502,

            detail="Model returned invalid invoice data"

        ) from error


    except httpx.TimeoutException as error:

        raise HTTPException(

            status_code=504,

            detail="Invoice extraction timed out"

        ) from error


    except (
        ConnectionError,
        httpx.ConnectError
    ) as error:

        raise HTTPException(

            status_code=503,

            detail="Model server is unavailable"

        ) from error


    except ResponseError as error:

        raise HTTPException(

            status_code=502,

            detail="Model extraction failed"

        ) from error


    return InvoiceFileResponse(

        document_id=document.document_id,

        filename=document.filename,

        parsing_seconds=(
            document.processing_seconds
        ),

        extraction=extraction
    )
