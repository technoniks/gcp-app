from pypdf import PdfReader

def pdf_to_txt(input_path, output_path):
    reader = PdfReader(input_path)
    with open(output_path, "w", encoding="utf-8") as f:
        for i, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            f.write(f"\n--- Page {i} ---\n{text}\n")

pdf_to_txt("Income-tax-Act-2025.pdf", "Income-tax-Act-2025.txt")
pdf_to_txt("Income-tax-Rules-2026.pdf", "Income-tax-Rules-2026.txt")