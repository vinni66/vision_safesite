from PIL import Image, ImageDraw, ImageFont

def create_logo():
    # Create a white background image
    width, height = 400, 400
    img = Image.new('RGB', (width, height), color='white')
    d = ImageDraw.Draw(img)
    
    # Draw a circle
    d.ellipse([20, 20, 380, 380], outline="navy", width=10)
    
    # Add Text
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()
        
    d.text((200, 150), "GM", fill="navy", anchor="mm", font=font)
    d.text((200, 220), "UNIVERSITY", fill="navy", anchor="mm", font=font)
    d.text((200, 260), "DAVANGERE", fill="navy", anchor="mm", font=font)
    
    img.save("logo.png")
    print("Logo created: logo.png")

if __name__ == "__main__":
    create_logo()
