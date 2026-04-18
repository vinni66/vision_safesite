from ultralytics import YOLO
import os

def main():
    # Paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(current_dir, "models", "best.pt")
    
    # Check if model exists
    if not os.path.exists(model_path):
        print(f"Error: Model file not found at {model_path}")
        return

    print(f"Loading model from: {model_path}")
    model = YOLO(model_path)

    print("Starting real-time inference on webcam (source=0)...")
    print("Press 'q' in the window to exit (if not handled by YOLO default).")
    
    # Run inference on the source
    # source=0 denotes the default webcam
    # show=True displays the results in a window
    # conf=0.5 sets the confidence threshold
    model.predict(source="0", show=True, conf=0.5)

if __name__ == "__main__":
    main()
