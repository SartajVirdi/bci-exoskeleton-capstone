import torch
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from tqdm import tqdm


class Trainer:

    def __init__(
        self,
        model,
        train_loader,
        val_loader,
        device,
        lr=1e-3,
        save_path="../results/best_model.pt",
    ):

        self.device = device

        self.model = model.to(device)

        self.train_loader = train_loader
        self.val_loader = val_loader

        self.criterion = torch.nn.CrossEntropyLoss()

        self.optimizer = torch.optim.AdamW(
            self.model.parameters(),
            lr=lr,
            weight_decay=1e-4
        )

        self.best_bal_acc = -1

        self.save_path = save_path

    ######################################################

    def train_epoch(self):

        self.model.train()

        total_loss = 0

        for batch_idx, (x, y) in enumerate(tqdm(self.train_loader)):

            x = x.to(self.device)
            y = y.to(self.device)

            if torch.isnan(x).any():
                print(f"\nNaN detected in INPUT at batch {batch_idx}")
                raise RuntimeError("NaN in input")

            if torch.isinf(x).any():
                print(f"\nInf detected in INPUT at batch {batch_idx}")
                raise RuntimeError("Inf in input")

            self.optimizer.zero_grad()

            pred = self.model(x)

            if torch.isnan(pred).any():
                print(f"\nNaN detected in MODEL OUTPUT at batch {batch_idx}")
                raise RuntimeError("NaN in model output")

            if torch.isinf(pred).any():
                print(f"\nInf detected in MODEL OUTPUT at batch {batch_idx}")
                raise RuntimeError("Inf in model output")

            loss = self.criterion(pred, y)

            if torch.isnan(loss):
                print(f"\nNaN LOSS at batch {batch_idx}")
                raise RuntimeError("NaN loss")

            if torch.isinf(loss):
                print(f"\nInf LOSS at batch {batch_idx}")
                raise RuntimeError("Inf loss")

            loss.backward()

            for name, param in self.model.named_parameters():

                if param.grad is None:
                    continue

                if torch.isnan(param.grad).any():
                    print(f"\nNaN gradient in layer: {name}")
                    raise RuntimeError("NaN gradient")

                if torch.isinf(param.grad).any():
                    print(f"\nInf gradient in layer: {name}")
                    raise RuntimeError("Inf gradient")

            self.optimizer.step()

            total_loss += loss.item()

        return total_loss / len(self.train_loader)

    ######################################################

    @torch.no_grad()
    def evaluate(self):

        self.model.eval()

        preds = []
        labels = []

        first_batch = True

        for x, y in self.val_loader:

            x = x.to(self.device)

            out = self.model(x)

            if torch.isnan(out).any():
                print("\nNaN detected during validation")
                raise RuntimeError("NaN in validation output")

            pred = torch.argmax(out, dim=1)

            # ---------- DEBUG ----------
            if first_batch:
                from collections import Counter

                print("\n" + "=" * 60)
                print("DEBUG - FIRST VALIDATION BATCH")
                print("=" * 60)

                print("Prediction distribution:")
                print(Counter(pred.cpu().numpy()))

                print("\nGround truth distribution:")
                print(Counter(y.numpy()))

                print("\nFirst 30 predictions:")
                print(pred.cpu().numpy()[:30])

                print("\nFirst 30 labels:")
                print(y.numpy()[:30])

                print("=" * 60 + "\n")

                first_batch = False
            # ---------------------------

            preds.extend(pred.cpu().numpy())
            labels.extend(y.numpy())

        acc = accuracy_score(labels, preds)

        f1 = f1_score(
            labels,
            preds,
            average="macro"
        )

        bal_acc = balanced_accuracy_score(labels, preds)

        return acc, f1, bal_acc

    ######################################################

    def fit(self, epochs=50):

        self.scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
            self.optimizer,
            T_max=epochs
        )

        for epoch in range(epochs):

            loss = self.train_epoch()

            acc, f1, bal_acc = self.evaluate()

            self.scheduler.step()

            print()
            print("=" * 60)
            print(f"Epoch {epoch+1}")
            print(f"Loss : {loss:.4f}")
            print(f"Acc  : {acc:.4f}")
            print(f"F1   : {f1:.4f}")
            print(f"BalAcc : {bal_acc:.4f}")

            # Checkpoint selection on val balanced accuracy
            if bal_acc > self.best_bal_acc:

                self.best_bal_acc = bal_acc

                torch.save(
                    self.model.state_dict(),
                    self.save_path
                )

                print("Saved Best Model")

            print("=" * 60)