# Project Synopsis Content

## 1. Name/Title/Topic of the Project
**Topic:** PPE Detection for Construction Site Safety using YOLOv8

## 2. Statement about the Problem
Construction sites are hazardous environments where the lack of Personal Protective Equipment (PPE) often leads to severe injuries and fatalities. In 2020 alone, 4,764 workers died on the job, with a significant portion in construction. Manual monitoring of PPE compliance is labor-intensive and error-prone. There is a critical need for an automated system to detect safety gear compliance in real-time to prevent accidents and ensure worker safety.

## 3. Objective and Scope of the Project
**Objective:**  
The primary objective is to develop an automated computer vision system capable of detecting PPE compliance on construction sites. The system aims to identify whether workers are wearing essential safety gear such as Hardhats, Safety Vests, and Masks.

**Scope:**  
- **Classes Detected:** 'Hardhat', 'Mask', 'NO-Hardhat', 'NO-Mask', 'NO-Safety Vest', 'Person', 'Safety Cone', 'Safety Vest', 'machinery', 'vehicle'.
- **Technology:** Utilization of the YOLOv8 (You Only Look Once) deep learning model for real-time object detection.
- **Application:** The system can be deployed on site cameras to monitor feeds and identify non-compliance.
- **Data Source:** Trained on the "Construction Site Safety Image Dataset" containing 2801 annotated images.

## 4. Literature Survey/Related Work
Object detection has evolved significantly with Convolutional Neural Networks (CNNs). Early models like R-CNN were accurate but slow. The YOLO (You Only Look Once) family of models revolutionized the field by framing detection as a regression problem, allowing for real-time processing.
- **YOLOv8:** The latest iteration by Ultralytics offers state-of-the-art accuracy and speed, making it suitable for safety monitoring where immediate feedback is crucial.
- **Existing Solutions:** Previous attempts often used older models (YOLOv3/v4) or standard image processing, which lacked the robustness required for complex construction site backgrounds.

## 5. Proposed System
The proposed system uses a custom-trained YOLOv8 model to analyze video feeds.
1.  **Input:** Video stream from CCTV or webcam.
2.  **Preprocessing:** Frames are resized and normalized.
3.  **Inference:** The YOLOv8 model processes frames to predict bounding boxes and classes.
4.  **Post-processing:** Non-Maximum Suppression (NMS) removes duplicate detections.
5.  **Output:** Visual feedback with bounding boxes indicating compliant (green) and non-compliant (red) workers.

## 6. System Architecture
[Input Source (Camera/Video)] --> [Frame Extraction] --> [YOLOv8 Detection Model] --> [Compliance Logic Check] --> [visual Output / Alert System]

## 7. Hardware & Software to be used
**Hardware:**
- High-performance GPU (e.g., NVIDIA Tesla P100/T4) for training.
- Standard PC/Laptop with Webcam for inference and demonstration.

**Software:**
- **Language:** Python 3.x
- **Framework:** PyTorch (Deep Learning backend)
- **Library:** Ultralytics YOLOv8 (Model implementation)
- **Dependencies:** OpenCV (Image processing), Matplotlib (Visualization), Pandas/Numpy (Data handling).
- **Environment:** Windows/Linux, VS Code, Jupyter Notebooks.

## 8. Conclusion
This project successfully demonstrates the application of deep learning for construction safety. By automating PPE detection, the system provides a scalable solution to reduce workplace accidents. The trained model shows promising results in identifying various safety classes in diverse conditions.

## 9. References/Bibliography
1.  Construction Site Safety Image Dataset, Roboflow Universe. Available: https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety
2.  Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8. https://github.com/ultralytics/ultralytics
3.  Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, Real-Time Object Detection. CVPR.
