import argparse
from pathlib import Path

import chess
import matplotlib.pyplot as plt
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset, random_split

from encoding import encode_board
from model import ChessValueNet

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET = BASE_DIR / "data" / "positions.csv"
DEFAULT_MODEL_OUTPUT = BASE_DIR / "chess_value_model.pt"
DEFAULT_PLOT_OUTPUT = BASE_DIR / "training_curve.png"


class ChessDataset(Dataset):
    def __init__(self, csv_file):
        dataframe = pd.read_csv(csv_file)

        if "fen" not in dataframe.columns or "result" not in dataframe.columns:
            raise ValueError("CSV must contain 'fen' and 'result' columns.")

        self.fens = dataframe["fen"].tolist()
        self.results = dataframe["result"].astype("float32").tolist()

    def __len__(self):
        return len(self.fens)

    def __getitem__(self, index):
        board = chess.Board(self.fens[index])
        position = encode_board(board)
        label = torch.tensor([self.results[index]], dtype=torch.float32)
        return position, label


def run_epoch(model, dataloader, criterion, optimizer=None, device="cpu"):
    is_training = optimizer is not None
    model.train(is_training)

    total_loss = 0.0
    batch_count = 0

    context_manager = torch.enable_grad() if is_training else torch.no_grad()
    with context_manager:
        for positions, labels in dataloader:
            positions = positions.to(device)
            labels = labels.to(device)

            predictions = model(positions)
            loss = criterion(predictions, labels)

            if is_training:
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

            total_loss += loss.item()
            batch_count += 1

    return total_loss / max(batch_count, 1)


def train_model(
    dataset_path=DEFAULT_DATASET,
    model_output_path=DEFAULT_MODEL_OUTPUT,
    plot_output_path=DEFAULT_PLOT_OUTPUT,
    epochs=10,
    batch_size=128,
    learning_rate=1e-3,
    train_ratio=0.9,
    random_seed=42,
):
    dataset = ChessDataset(dataset_path)
    if len(dataset) < 2:
        raise ValueError("Need at least 2 positions to create train/validation splits.")

    train_size = int(len(dataset) * train_ratio)
    train_size = max(1, min(train_size, len(dataset) - 1))
    val_size = len(dataset) - train_size

    generator = torch.Generator().manual_seed(random_seed)
    train_dataset, val_dataset = random_split(dataset, [train_size, val_size], generator=generator)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = ChessValueNet().to(device)
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)

    train_losses = []
    val_losses = []

    for epoch in range(1, epochs + 1):
        train_loss = run_epoch(model, train_loader, criterion, optimizer=optimizer, device=device)
        val_loss = run_epoch(model, val_loader, criterion, optimizer=None, device=device)

        train_losses.append(train_loss)
        val_losses.append(val_loss)

        print(
            f"Epoch {epoch}/{epochs} | "
            f"train_loss={train_loss:.6f} | val_loss={val_loss:.6f}"
        )

    torch.save(model.state_dict(), model_output_path)
    print(f"Saved model: {model_output_path}")

    plt.figure(figsize=(8, 4))
    plt.plot(range(1, epochs + 1), train_losses, label="train")
    plt.plot(range(1, epochs + 1), val_losses, label="validation")
    plt.xlabel("Epoch")
    plt.ylabel("MSE Loss")
    plt.title("ChessValueNet training")
    plt.legend()
    plt.tight_layout()
    plt.savefig(plot_output_path)
    print(f"Saved loss plot: {plot_output_path}")


def parse_args():
    parser = argparse.ArgumentParser(description="Train a phase2 chess value model.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--model-out", type=Path, default=DEFAULT_MODEL_OUTPUT)
    parser.add_argument("--plot-out", type=Path, default=DEFAULT_PLOT_OUTPUT)
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--train-ratio", type=float, default=0.9)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train_model(
        dataset_path=args.dataset,
        model_output_path=args.model_out,
        plot_output_path=args.plot_out,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        train_ratio=args.train_ratio,
        random_seed=args.seed,
    )