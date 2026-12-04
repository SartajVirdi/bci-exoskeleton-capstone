from docx import Document
from docx.shared import Pt
from pathlib import Path

files = [
    "train.py",
    "trainer.py",
    "lmda_model.py",
    "dataset.py"
]

doc = Document()
doc.add_heading("EEG Project Source Code", level=1)

for filename in files:
    path = Path(filename)

    if not path.exists():
        continue

    doc.add_heading(filename, level=2)

    p = doc.add_paragraph()
    run = p.add_run(path.read_text())
    run.font.name = "Courier New"
    run.font.size = Pt(9)

doc.save("EEG_Project_Code.docx")

print("Saved EEG_Project_Code.docx")
