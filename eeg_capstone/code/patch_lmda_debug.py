from pathlib import Path
import re

path = Path("lmda.py")
text = path.read_text()

pattern = r"def forward\(self,\s*x\):[\s\S]*?return torch\.einsum\([\s\S]*?\)"

replacement = '''def forward(self, x):
        print("ChannelAttention input shape:", x.shape)
        raise RuntimeError("DEBUG STOP")'''

new_text = re.sub(pattern, replacement, text)

if text == new_text:
    print("Could not find forward() to patch.")
else:
    path.write_text(new_text)
    print("Successfully patched lmda.py")
