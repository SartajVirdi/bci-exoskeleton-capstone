import pickle
import torch

from lmda_model import LMDANet

# Create model
model = LMDANet(channels=60, classes=4)

# Load trained weights
model.load_state_dict(
    torch.load(
        "../results/best_model.pt",
        map_location="cpu"
    )
)

model.eval()

# Save as pickle
with open("../results/lmda_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Saved:", "../results/lmda_model.pkl")
