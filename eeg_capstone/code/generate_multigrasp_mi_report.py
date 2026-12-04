from docx import Document
from docx.shared import Pt

doc = Document()

doc.add_heading('Multigrasp Motor Imagery Training Report', level=1)

doc.add_heading('Dataset', level=2)
doc.add_paragraph("""
Task            : Multigrasp
Paradigm        : Motor Imagery (MI)

Total trials    : 16,656
Training samples: 11,659
Validation      : 2,498
Test            : 2,499

Classes: 4
""")

doc.add_heading('Model', level=2)
doc.add_paragraph("""
Architecture:
• Channel Attention
• Benchmark Network
• Adaptive Average Pooling
• Dropout (0.65)
• Linear Classifier

Optimizer : AdamW
Learning Rate : 1e-3
Scheduler : Cosine Annealing
Epochs : 40
Batch Size : 64
""")

doc.add_heading('Training Summary', level=2)

table = doc.add_table(rows=1, cols=4)
table.style = "Table Grid"

hdr = table.rows[0].cells
hdr[0].text = "Epoch"
hdr[1].text = "Loss"
hdr[2].text = "Accuracy"
hdr[3].text = "Macro F1"

results = [
(1,1.2918,0.5204,0.2306),
(2,1.1705,0.5252,0.2033),
(3,1.1493,0.5296,0.2161),
(4,1.1410,0.5304,0.2216),
(5,1.1280,0.5328,0.2097),
(6,1.1225,0.5420,0.2379),
(7,1.1083,0.5384,0.2257),
(8,1.0996,0.5480,0.2499),
(9,1.1039,0.5520,0.2601),
(10,1.0911,0.5540,0.2683),
(11,1.0931,0.5516,0.2577),
(12,1.0858,0.5576,0.2728),
(13,1.0791,0.5584,0.2732),
(14,1.0801,0.5600,0.2831),
(15,1.0791,0.5737,0.3220),
(16,1.0774,0.5717,0.3150),
(17,1.0705,0.5697,0.3103),
(18,1.0653,0.5777,0.3286),
(19,1.0696,0.5737,0.3176),
(20,1.0677,0.5749,0.3202),
(21,1.0581,0.5785,0.3362),
(22,1.0622,0.5813,0.3458),
(23,1.0551,0.5865,0.3535),
(24,1.0558,0.5817,0.3449),
(25,1.0570,0.5785,0.3337),
(26,1.0543,0.5821,0.3485),
(27,1.0474,0.5845,0.3511),
(28,1.0463,0.5893,0.3627),
(29,1.0439,0.5945,0.3808),
(30,1.0478,0.5857,0.3555),
(31,1.0394,0.5885,0.3621),
(32,1.0396,0.5925,0.3789),
(33,1.0436,0.5969,0.3894),
(34,1.0369,0.5901,0.3673),
(35,1.0387,0.5957,0.3877),
(36,1.0370,0.5993,0.3977),
(37,1.0366,0.5937,0.3795),
(38,1.0367,0.5989,0.3942),
(39,1.0377,0.6005,0.3994),
(40,1.0322,0.6025,0.4017),
]

for e,l,a,f in results:
    cells = table.add_row().cells
    cells[0].text = str(e)
    cells[1].text = f"{l:.4f}"
    cells[2].text = f"{a:.4f}"
    cells[3].text = f"{f:.4f}"

doc.add_heading("Best Performance", level=2)
doc.add_paragraph("""
Best Epoch : 40

Validation Accuracy : 60.25%
Macro F1-score       : 0.4017
Training Loss        : 1.0322
""")

doc.add_heading("Observations", level=2)
doc.add_paragraph("""
• Training was stable across all 40 epochs.
• Loss decreased steadily from 1.2918 to 1.0322.
• Validation accuracy improved from 52.04% to 60.25%.
• Macro F1-score increased from 0.2306 to 0.4017.
• No numerical instability or NaN values were observed.
• The model successfully learned the Multigrasp Motor Imagery task.
""")

doc.save("Multigrasp_MI_Training_Report.docx")

print("Report saved as Multigrasp_MI_Training_Report.docx")
