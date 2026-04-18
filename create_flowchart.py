from PIL import Image, ImageDraw, ImageFont
import os

def create_flowchart(output_path="data_flow.png"):
    # Settings
    width = 1200
    height = 300
    bg_color = (255, 255, 255)
    box_color = (200, 220, 255)
    border_color = (0, 0, 100)
    text_color = (0, 0, 0)
    arrow_color = (50, 50, 50)
    
    # Create image
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Nodes
    steps = [
        "Camera Sensor", 
        "Frame Buffer", 
        "Preprocessor", 
        "GPU Inference", 
        "Alert Logic\nEngine", 
        "Display\nInterface"
    ]
    
    # Typography (Try to load a nice font, fallback to default)
    try:
        # standard windows font
        font = ImageFont.truetype("arial.ttf", 20)
    except:
        font = ImageFont.load_default()

    # Layout calculation
    margin_x = 50
    margin_y = 100
    box_width = 150
    box_height = 80
    gap = 40
    
    current_x = margin_x
    
    node_centers = []

    for i, step in enumerate(steps):
        # Draw Box
        box_coords = [current_x, margin_y, current_x + box_width, margin_y + box_height]
        draw.rounded_rectangle(box_coords, radius=15, fill=box_color, outline=border_color, width=2)
        
        # Center Text
        # getbbox returns (left, top, right, bottom)
        left, top, right, bottom = draw.textbbox((0, 0), step, font=font)
        text_w = right - left
        text_h = bottom - top
        
        text_x = current_x + (box_width - text_w) / 2
        text_y = margin_y + (box_height - text_h) / 2
        draw.text((text_x, text_y), step, fill=text_color, font=font, align="center")
        
        # Store center for arrows
        center_x = current_x + box_width
        center_y = margin_y + box_height / 2
        node_centers.append((center_x, center_y))
        
        current_x += box_width + gap

    # Draw Arrows
    for i in range(len(steps) - 1):
        start_x, start_y = node_centers[i]
        # End is the left side of the next box
        end_x = start_x + gap
        end_y = start_y
        
        # Line
        draw.line([(start_x, start_y), (end_x, end_y)], fill=arrow_color, width=3)
        
        # Arrowhead
        arrow_size = 10
        draw.polygon([
            (end_x, end_y),
            (end_x - arrow_size, end_y - 5),
            (end_x - arrow_size, end_y + 5)
        ], fill=arrow_color)

    img.save(output_path)
    print(f"Flowchart saved to: {output_path}")

if __name__ == "__main__":
    create_flowchart()
