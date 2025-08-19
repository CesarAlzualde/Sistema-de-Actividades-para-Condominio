import os
from PIL import Image, ImageDraw, ImageFont

# Crear directorio para iconos si no existe
icons_dir = "icons"
if not os.path.exists(icons_dir):
    os.makedirs(icons_dir)

# Tamaño del icono
size = (64, 64)
bg_color = (240, 240, 240, 0)  # Transparent background
icon_styles = {
    "activities": {
        "color": (0, 120, 215),  # Azure blue
        "symbol": "A",
    },
    "attendance": {
        "color": (231, 72, 86),  # Reddish
        "symbol": "R",
    },
    "reports": {
        "color": (16, 124, 16),  # Green
        "symbol": "I",
    },
    "config": {
        "color": (105, 105, 105),  # Gray
        "symbol": "C",
    },
    "logo": {
        "color": (0, 99, 177),  # Darker blue
        "symbol": "SA",
    }
}

def create_icon(name, style):
    # Create a new image
    img = Image.new('RGBA', size, bg_color)
    draw = ImageDraw.Draw(img)
    
    # Draw rounded rectangle background
    radius = 8
    circle_diameter = size[0] - 8
    x_offset = 4
    y_offset = 4
    
    draw.rounded_rectangle(
        [x_offset, y_offset, x_offset + circle_diameter, y_offset + circle_diameter],
        radius=radius,
        fill=style["color"]
    )
    
    # Draw text
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except IOError:
        # Fall back to default font if Arial not available
        font = ImageFont.load_default()
    
    text_color = (255, 255, 255)  # White text
    text = style["symbol"]
    
    # Calculate text position for centering
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    text_width = right - left
    text_height = bottom - top
    position = (size[0]/2 - text_width/2, size[1]/2 - text_height/2 - 2)
    
    # Draw text
    draw.text(position, text, fill=text_color, font=font)
    
    # Save the image
    file_path = os.path.join(icons_dir, f"{name}.png")
    img.save(file_path)
    print(f"Icon saved: {file_path}")
    
    return file_path

# Create all icons
for name, style in icon_styles.items():
    create_icon(name, style)

print("All icons generated!")
