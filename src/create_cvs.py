from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm


CV_FOLDER = Path("data/cvs")


def create_pdf(txt_file):
    pdf_file = txt_file.with_suffix(".pdf")

    pdf = canvas.Canvas(str(pdf_file), pagesize=A4)

    width, height = A4
    x = 20 * mm
    y = height - 20 * mm

    pdf.setFont("Helvetica", 10)

    with txt_file.open("r", encoding="utf-8") as file:
        lines = file.readlines()

    for line in lines:
        line = line.rstrip()

        if y < 20 * mm:
            pdf.showPage()
            pdf.setFont("Helvetica", 10)
            y = height - 20 * mm

        pdf.drawString(x, y, line[:110])
        y -= 5 * mm

    pdf.save()

    print(f"Created: {pdf_file}")


def main():
    txt_files = sorted(CV_FOLDER.glob("candidate_*.txt"))

    if not txt_files:
        print("No candidate TXT files found.")
        return

    for txt_file in txt_files:
        create_pdf(txt_file)


if __name__ == "__main__":
    main()
