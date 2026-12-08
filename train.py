
from ultralytics import YOLO

def main():
    # Load the last saved training checkpoint
    model = YOLO(
        "runs/detect/runs/vehicle_detection/yolo11n_indian_vehicles-3/weights/last.pt"
    )

    # Resume the interrupted training
    model.train(resume=True)

    print("Training finished!")

if __name__ == "__main__":
    main()
