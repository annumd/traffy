
from pathlib import Path
import shutil
import yaml

SOURCE = Path("datasets/emergency_vehicles")
DEST = Path("datasets/emergency_vehicles_clean")

# Original class ID : New class ID
CLASS_MAP = {
    2: 0,   # ambulance
    10: 1,  # car
    8: 2,   # bike
    9: 3,   # bus
    7: 4,   # auto
    11: 5,  # fire_truck
    17: 6,  # police
    21: 7,  # tempo traveller
    22: 8,  # truck
}

NEW_NAMES = [
    "ambulance",
    "car",
    "bike",
    "bus",
    "auto",
    "fire_truck",
    "police",
    "tempo traveller",
    "truck",
]

for split in ["train", "valid", "test"]:
    print(f"\nProcessing {split}...")

    image_dir = SOURCE / split / "images"
    label_dir = SOURCE / split / "labels"

    new_image_dir = DEST / split / "images"
    new_label_dir = DEST / split / "labels"

    new_image_dir.mkdir(parents=True, exist_ok=True)
    new_label_dir.mkdir(parents=True, exist_ok=True)

    for image in image_dir.iterdir():
        if not image.is_file():
            continue

        label = label_dir / f"{image.stem}.txt"

        if not label.exists():
            continue

        kept_annotations = []

        for line in label.read_text().splitlines():
            parts = line.split()

            if len(parts) != 5:
                continue

            old_id = int(parts[0])

            if old_id in CLASS_MAP:
                parts[0] = str(CLASS_MAP[old_id])
                kept_annotations.append(" ".join(parts))

        # Copy only images containing at least one selected vehicle
        if kept_annotations:
            shutil.copy2(image, new_image_dir / image.name)
            (new_label_dir / label.name).write_text(
                "\n".join(kept_annotations) + "\n"
            )

    print(
        "Images kept:",
        len(list(new_image_dir.iterdir()))
    )

# Create cleaned YOLO configuration
config = {
    "path": str(DEST.resolve()),
    "train": "train/images",
    "val": "valid/images",
    "test": "test/images",
    "nc": len(NEW_NAMES),
    "names": NEW_NAMES,
}

with (DEST / "data.yaml").open("w") as f:
    yaml.safe_dump(config, f, sort_keys=False)

print("\nCLEANING COMPLETE!")
print("Cleaned dataset:", DEST.resolve())
print("Original dataset was not modified.")
