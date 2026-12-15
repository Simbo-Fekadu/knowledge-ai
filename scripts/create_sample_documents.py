from pathlib import Path

from reportlab.pdfgen import canvas

from docx import Document

directory = Path("data/raw")

directory.mkdir(
    parents=True,
    exist_ok=True
)

lines = [
    "ABC Pharma Supplies",
    "Invoice: INV-007",
    "Date: 2026-12-15",
    "Currency: ETB",
    "Vitamin C, quantity 20, unit price 100",
    "Zinc 20mg, quantity 10, unit price 50",
    "Total: 2500 ETB"
]


# 1. Generate a plain text file

text_path = directory / "invoice.txt"

text_path.write_text(
    "\n".join(lines),
    encoding="utf-8"
)


# 2. Generate a digital PDF
pdf_path = directory / "invoice.pdf"
pdf=canvas.Canvas(str(pdf_path))
pdf.setFont("Helvetica-Bold",16)

pdf.drawString(50,790,lines[0])
pdf.setFont("Helvetica", 11)

y = 755

for line in lines[1:]:

    pdf.drawString(50, y, line)

    y -= 25

pdf.save()


# 3. Generate a Word document

document = Document()

document.add_heading(
    lines[0],
    level=1
)

for line in lines[1:4]:

    document.add_paragraph(line)


table = document.add_table(
    rows=1,
    cols=4
)

headers = [
    "Product",
    "Quantity",
    "Unit price",
    "Amount"
]

for cell, value in zip(
    table.rows[0].cells,
    headers
):

    cell.text = value


for values in [
    ["Vitamin C", "20", "100", "2000"],
    ["Zinc 20mg", "10", "50", "500"]
]:

    cells = table.add_row().cells

    for cell, value in zip(cells, values):

        cell.text = value


document.add_paragraph(
    "Total: 2500 ETB"
)

document.save(
    str(directory / "invoice.docx")
)


print("Generated synthetic documents:")
print(" - invoice.txt")
print(" - invoice.pdf")
print(" - invoice.docx")

