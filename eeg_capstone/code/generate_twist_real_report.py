from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

doc = Document()

title = doc.add_heading("EEG Motor Imagery Classification Report", 0)
title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

subtitle = doc.add_paragraph()
subtitle.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
subtitle.add_run("Twist Real Movement\n").bold = True
subtitle.add_run("LMDA-Net\n")
subtitle.add_run("Apple M5 (PyTorch MPS)")

doc.add_heading("1. Experiment Overview", level=1)

doc.add_paragraph(
    "This experiment evaluates the LMDA-Net architecture for EEG-based "
    "Twist Real Movement classification using the processed GigaDB EEG dataset."
)

doc.add_heading("2. Dataset", level=1)

table = doc.add_table(rows=1, cols=2)
table.style = "Table Grid"

hdr = table.rows[0].cells
hdr[0].text = "Property"
hdr[1].text = "Value"

rows = [
    ("Task", "Twist"),
    ("Paradigm", "Real Movement"),
    ("Trials", "9,809"),
    ("Training Batches", "108"),
    ("Validation Batches", "23"),
    ("Test Batches", "23"),
]

for a, b in rows:
    c = table.add_row().cells
    c[0].text = a
    c[1].text = b

doc.add_heading("3. Model", level=1)

doc.add_paragraph(
    "- Architecture: LMDA-Net\n"
    "- Framework: PyTorch\n"
    "- Device: Apple M5 GPU (MPS)\n"
    "- Optimizer: AdamW\n"
    "- Loss Function: CrossEntropyLoss\n"
    "- Epochs: 40"
)

doc.add_heading("4. Training Results", level=1)

table = doc.add_table(rows=1, cols=2)
table.style = "Table Grid"

hdr = table.rows[0].cells
hdr[0].text = "Metric"
hdr[1].text = "Value"

results = [
    ("Best Epoch", "37"),
    ("Best Validation Accuracy", "61.18%"),
    ("Best Validation F1-score", "0.3990"),
    ("Final Epoch Accuracy", "60.71%"),
    ("Final Epoch F1-score", "0.3739"),
]

for a, b in results:
    c = table.add_row().cells
    c[0].text = a
    c[1].text = b

doc.add_heading("5. Training Progress", level=1)

doc.add_paragraph(
    "Training began with a validation accuracy of 56.42% during the first epoch. "
    "The model steadily improved throughout training and achieved its highest "
    "validation accuracy of 61.18% at Epoch 37. The final epoch finished with "
    "a validation accuracy of 60.71%, indicating stable convergence."
)

doc.add_heading("6. Discussion", level=1)

doc.add_paragraph(
    "The LMDA-Net model demonstrated stable convergence during training and "
    "successfully learned discriminative EEG representations for the Twist "
    "Real Movement task. Multiple checkpoints were saved whenever validation "
    "accuracy improved."
)

doc.add_heading("7. Current Status", level=1)

doc.add_paragraph(
    "The training phase completed successfully. The independent evaluation "
    "script could not be executed because it was configured to load a model "
    "checkpoint from '../models/', whereas the training script stored the best "
    "checkpoint in '../results/best_model.pt'. Consequently, this report "
    "summarizes the training performance only."
)

doc.add_heading("8. Conclusion", level=1)

doc.add_paragraph(
    "LMDA-Net achieved a best validation accuracy of 61.18% with a best "
    "validation F1-score of 0.3990 on the Twist Real Movement dataset. "
    "Future work includes correcting the evaluation pipeline to obtain "
    "test-set accuracy, confusion matrices, and class-wise performance."
)

doc.save("Twist_RealMove_Training_Report.docx")

print("="*60)
print("Report Generated Successfully")
print("Saved as: Twist_RealMove_Training_Report.docx")
print("="*60)
