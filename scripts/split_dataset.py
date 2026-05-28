import json
import random
from pathlib import Path

INPUT = Path("data/training/qwen_synthetic.jsonl")

TRAIN_OUT = Path("data/training/train.jsonl")
VAL_OUT = Path("data/training/val.jsonl")
TEST_OUT = Path("data/training/test.jsonl")

# Split ratios
TRAIN_RATIO = 0.8
VAL_RATIO = 0.1
TEST_RATIO = 0.1

# Reproducibility
SEED = 42

# Load dataset
with open(INPUT, "r", encoding="utf-8") as f:
    lines = f.readlines()

print(f"Total samples loaded: {len(lines)}")

# Shuffle dataset
random.seed(SEED)
random.shuffle(lines)

# Calculate split sizes
total = len(lines)

train_end = int(total * TRAIN_RATIO)
val_end = train_end + int(total * VAL_RATIO)

train_data = lines[:train_end]
val_data = lines[train_end:val_end]
test_data = lines[val_end:]

# Save train set
with open(TRAIN_OUT, "w", encoding="utf-8") as f:
    f.writelines(train_data)

# Save validation set
with open(VAL_OUT, "w", encoding="utf-8") as f:
    f.writelines(val_data)

# Save test set
with open(TEST_OUT, "w", encoding="utf-8") as f:
    f.writelines(test_data)

# Print summary
print("\nDataset Split Complete")
print("-" * 40)

print(f"Train samples: {len(train_data)}")
print(f"Validation samples: {len(val_data)}")
print(f"Test samples: {len(test_data)}")

print("\nSaved files:")
print(TRAIN_OUT)
print(VAL_OUT)
print(TEST_OUT)