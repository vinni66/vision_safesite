from ultralytics import YOLO
import os

def main():
    # Paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(current_dir, "models", "best.pt")
    source_path = os.path.join(current_dir, "source_files", "hardhat.mp4")
    output_project = os.path.join(current_dir, "output")
    output_name = "execution_result"

    # Check if files exist
    if not os.path.exists(model_path):
        print(f"Error: Model file not found at {model_path}")
        return
    if not os.path.exists(source_path):
        print(f"Error: Source file not found at {source_path}")
        return

    print(f"Loading model from: {model_path}")
    model = YOLO(model_path)

    print(f"Running inference on: {source_path}")
    # predict() arguments:
    # save=True: save annotated images/videos
    # project: save results to project/name
    # name: save results to project/name
    # exist_ok=True: overwrite existing experiment
    results = model.predict(source=source_path, save=True, project=output_project, name=output_name, exist_ok=True)

    print(f"Done! Results saved to: {results[0].save_dir}")

if __name__ == "__main__":
    main()
