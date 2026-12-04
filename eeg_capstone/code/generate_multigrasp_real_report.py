from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

doc = Document()

title = doc.add_heading("EEG Motor Imagery Classification Report", 0)
title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

subtitle = doc.add_paragraph()
subtitle.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
subtitle.add_run("Multigrasp Real Movement\n").bold = True
subtitle.add_run("LMDA-Net\n")
subtitle.add_run("Apple M5 (PyTorch MPS)")

# ------------------------------------------------------------------
# Experiment Overview
# ------------------------------------------------------------------

doc.add_heading("1. Experiment Overview", level=1)

doc.add_paragraph(
    "This experiment evaluates the LMDA-Net architecture for EEG-based "
    "Multigrasp Real Movement classification using the processed GigaDB "
    "EEG dataset. The objective is to classify different real hand grasp "
    "movements from multichannel EEG recordings using a deep learning model."
)

# ------------------------------------------------------------------
# Dataset
# ------------------------------------------------------------------

doc.add_heading("2. Dataset", level=1)

table = doc.add_table(rows=1, cols=2)
table.style = "Table Grid"

hdr = table.rows[0].cells
hdr[0].text = "Property"
hdr[1].text = "Value"

rows = [
    ("Task", "Multigrasp"),
    ("Paradigm", "Real Movement"),
    ("Total Trials", "14,950"),
    ("Training Batches", "164"),
    ("Epochs", "40"),
    ("Device", "Apple M5 GPU (PyTorch MPS)")
]

for a, b in rows:
    r = table.add_row().cells
    r[0].text = a
    r[1].text = b

# ------------------------------------------------------------------
# Model
# ------------------------------------------------------------------

doc.add_heading("3. Model Configuration", level=1)

doc.add_paragraph(
    "- Architecture : LMDA-Net\n"
    "- Framework    : PyTorch\n"
    "- Optimizer    : AdamW\n"
    "- Loss         : CrossEntropyLoss\n"
    "- Hardware     : Apple M5 GPU (MPS)\n"
    "- Epochs       : 40"
)

# ------------------------------------------------------------------
# Results
# ------------------------------------------------------------------

doc.add_heading("4. Training Results", level=1)

table = doc.add_table(rows=1, cols=2)
table.style = "Table Grid"

hdr = table.rows[0].cells
hdr[0].text = "Metric"
hdr[1].text = "Value"

results = [
    ("Best Epoch", "36"),
    ("Best Validation Accuracy", "61.78%"),
    ("Best Validation F1-score", "0.4471"),
    ("Final Epoch Accuracy", "61.02%"),
    ("Final Epoch F1-score", "0.4344"),
]

for a, b in results:
    r = table.add_row().cells
    r[0].text = a
    r[1].text = b

# ------------------------------------------------------------------
# Training Progress
# ------------------------------------------------------------------

doc.add_heading("5. Training Progress", level=1)

doc.add_paragraph(
    "Training demonstrated stable convergence throughout the 40 epochs. "
    "Validation accuracy improved consistently from 50.49% during the first "
    "epoch to a peak validation accuracy of 61.78% at Epoch 36. Similarly, "
    "the validation F1-score increased from 0.1739 to 0.4471, indicating "
    "better discrimination among the grasp classes as training progressed. "
    "After the best-performing epoch, the model maintained comparable "
    "performance with only minor fluctuations, suggesting successful "
    "optimization and stable convergence."
)

# ------------------------------------------------------------------
# Discussion
# ------------------------------------------------------------------

doc.add_heading("6. Discussion", level=1)

doc.add_paragraph(
    "The LMDA-Net architecture successfully learned discriminative spatial "
    "and temporal EEG representations for the Multigrasp Real Movement task. "
    "The steady reduction in training loss together with improvements in "
    "validation accuracy and F1-score indicate effective feature learning. "
    "The best-performing model checkpoint was automatically saved at Epoch "
    "36 when the highest validation accuracy (61.78%) was achieved. "
    "Performance remained stable during the final epochs without any severe "
    "performance degradation, indicating good generalization on the "
    "validation set."
)

# ------------------------------------------------------------------
# Conclusion
# ------------------------------------------------------------------

doc.add_heading("7. Conclusion", level=1)

doc.add_paragraph(
    "The LMDA-Net model achieved a best validation accuracy of 61.78% and "
    "a best validation F1-score of 0.4471 for the Multigrasp Real Movement "
    "classification task. These results demonstrate that the proposed "
    "training pipeline effectively learns meaningful EEG representations for "
    "multiclass motor movement classification. Future work includes "
    "evaluating the best saved model on the independent test dataset and "
    "performing detailed class-wise performance analysis using confusion "
    "matrices, precision, recall, and F1-score metrics."
)

doc.save("Multigrasp_RealMove_Training_Report.docx")

print("=" * 60)
print("Report Generated Successfully")
print("Saved as: Multigrasp_RealMove_Training_Report.docx")
print("=" * 60)
