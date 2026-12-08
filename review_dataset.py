
from pathlib import Path
from collections import defaultdict
import random
import cv2
import yaml

root = Path("datasets/emergency_vehicles")
data = yaml.safe_load((root / "data.yaml").read_text())

names = data["names"]
labels_dir = root / "train" / "labels"
images_dir = root / "train" / "images"

# Classes we want to inspect
targets = {1, 3, 4, 5, 6, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23}

samples = defaultdict(list)
files = list(labels_dir.glob("*.txt"))
random.seed(42)
random.shuffle(files)

for file in files:
    for line in file.read_text().splitlines():
        if not line.strip():
            continue

        class_id = int(line.split()[0])

        if class_id in targets and len(samples[class_id]) < 2:
            samples[class_id].append(file)
            
out = Path("runs/dataset_review")
out.mkdir(parents=True, exist_ok=True)

made = 0

for class_id, sample_files in samples.items():
    for label_file in sample_files:
        matches = list(images_dir.glob(label_file.stem + ".*"))

        if not matches:
            continue

        image = cv2.imread(str(matches[0]))

        if image is None:
            continue

        height, width = image.shape[:2]

        for line in label_file.read_text().splitlines():
            parts = line.split()

            if len(parts) != 5 or int(parts[0]) != class_id:
                continue

            x, y, bw, bh = map(float, parts[1:])

            x1 = int((x - bw / 2) * width)
            y1 = int((y - bh / 2) * height)
            x2 = int((x + bw / 2) * width)
            y2 = int((y + bh / 2) * height)

            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                image, names[class_id], (x1, max(20, y1 - 5)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2
            )

        filename = f"{class_id}_{names[class_id]}_{label_file.stem}.jpg"
        cv2.imwrite(str(out / filename), image)
        made += 1

print(f"Created {made} preview images.")
print(f"Preview folder: {out.resolve()}")
