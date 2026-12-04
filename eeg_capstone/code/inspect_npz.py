import numpy as np
import sys

if len(sys.argv) != 2:
    print("Usage: python inspect_npz.py <file.npz>")
    exit()

data = np.load(sys.argv[1], allow_pickle=True)

print("File:", sys.argv[1])
print()

print("Keys:")
print(data.files)
print()

if "class_names" in data:
    print("Classes:")
    print(data["class_names"])

elif "classes" in data:
    print("Classes:")
    print(data["classes"])

else:
    print("No class_names key found.")
    print()
    print("Available keys:")
    for k in data.files:
        print(k)
