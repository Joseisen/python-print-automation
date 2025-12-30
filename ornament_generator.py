import os
import math
from PIL import Image, ImageDraw, ImageOps

# Configuration Constants
INPUT_DIR = 'input_images'
OUTPUT_DIR = 'output'
OUTPUT_FILENAME = 'print_layout.pdf'
DPI = 300
DIAMETER_PIXELS = 1000  # Approx 3.3 inches at 300 DPI

def ensure_directories():
    """Checks if input/output directories exist; creates them if not."""
    if not os.path.exists(INPUT_DIR):
        os.makedirs(INPUT_DIR)
        print(f"Created directory: {INPUT_DIR}. Please place images here.")
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

def crop_center_circle(img):
    """
    Crops an image to a center-weighted square, then masks it to a circle.
    Returns: A transparent RGBA image.
    """
    img = img.convert("RGB")

    # 1. Center crop algorithm
    width, height = img.size
    new_size = min(width, height)
    
    left = (width - new_size) / 2
    top = (height - new_size) / 2
    right = (width + new_size) / 2
    bottom = (height + new_size) / 2

    img = img.crop((left, top, right, bottom))

    # 2. Create circular bitmask
    mask = Image.new('L', (new_size, new_size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, new_size, new_size), fill=255)

    # 3. Apply mask to image
    output = ImageOps.fit(img, mask.size, centering=(0.5, 0.5))
    output.putalpha(mask)
    return output

def create_asset(img, diameter_px, border_color='red'):
    """
    Wraps the raw image in the finalized frame logic.
    Constructs a new canvas, draws the border/tab, and pastes the user image.
    """
    # Design Constraints
    border_thickness = 50
    photo_diameter = diameter_px - (border_thickness * 2)
    tab_diameter = 160
    tab_overlap = 60 

    # Dynamic Canvas Calculation
    canvas_width = diameter_px
    canvas_height = diameter_px + tab_diameter - tab_overlap

    base = Image.new('RGBA', (canvas_width, canvas_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(base)

    # Coordinates for vector drawing
    main_circle_bbox = [0, canvas_height - diameter_px, diameter_px, canvas_height]
    tab_x = (canvas_width - tab_diameter) // 2
    tab_bbox = [tab_x, 0, tab_x + tab_diameter, tab_diameter]

    # Draw Backing (Tab + Main Body)
    draw.ellipse(tab_bbox, fill=border_color)
    draw.ellipse(main_circle_bbox, fill=border_color)

    # Draw Guide (Hole punch indicator)
    punch_size = 30
    punch_x = tab_x + (tab_diameter - punch_size) // 2
    punch_y = (tab_diameter - punch_size) // 2 - 10
    draw.ellipse([punch_x, punch_y, punch_x + punch_size, punch_y + punch_size], fill='white')

    # Process and paste the user photo
    photo = crop_center_circle(img)
    photo = photo.resize((photo_diameter, photo_diameter), Image.LANCZOS)
    
    photo_x = (canvas_width - photo_diameter) // 2
    photo_y = (canvas_height - diameter_px) + (diameter_px - photo_diameter) // 2

    base.paste(photo, (int(photo_x), int(photo_y)), photo)
    return base

def generate_layout_sheet(assets):
    """
    Iterates through processed assets and arranges them on US Letter pages.
    """
    PAGE_WIDTH = int(8.5 * DPI)  # 2550 px
    PAGE_HEIGHT = int(11 * DPI)  # 3300 px
    MARGIN = 50

    pages = []
    current_page = Image.new('RGB', (PAGE_WIDTH, PAGE_HEIGHT), 'white')
    
    if not assets:
        return []

    # Grid Logic
    asset_w, asset_h = assets[0].size
    cols = (PAGE_WIDTH - (2 * MARGIN)) // asset_w
    rows = (PAGE_HEIGHT - (2 * MARGIN)) // asset_h
    
    # Calculate even spacing
    col_spacing = (PAGE_WIDTH - (2 * MARGIN) - (cols * asset_w)) // (cols + 1) if cols > 0 else 0
    row_spacing = (PAGE_HEIGHT - (2 * MARGIN) - (rows * asset_h)) // (rows + 1) if rows > 0 else 0

    x, y = 0, 0

    for asset in assets:
        # Check if page is full
        if y >= rows:
            pages.append(current_page)
            current_page = Image.new('RGB', (PAGE_WIDTH, PAGE_HEIGHT), 'white')
            x, y = 0, 0

        pos_x = MARGIN + col_spacing + (x * (asset_w + col_spacing))
        pos_y = MARGIN + row_spacing + (y * (asset_h + row_spacing))

        current_page.paste(asset, (int(pos_x), int(pos_y)), asset)

        x += 1
        if x >= cols:
            x = 0
            y += 1

    pages.append(current_page)
    return pages

def main():
    print("Initializing Asset Generator...")
    ensure_directories()
    
    files = [f for f in os.listdir(INPUT_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    if not files:
        print(f"No images found in /{INPUT_DIR}. Exiting.")
        return

    print(f"Found {len(files)} images. Processing...")
    processed_assets = []
    colors = ['#C41E3A', '#228B22'] # Red/Green toggle

    # Processing Loop
    for i, filename in enumerate(files):
        try:
            img_path = os.path.join(INPUT_DIR, filename)
            img = Image.open(img_path)
            
            # Alternate colors
            color = colors[i % 2]
            
            asset = create_asset(img, DIAMETER_PIXELS, border_color=color)
            processed_assets.append(asset)
            print(f" [OK] Processed: {filename}")
            
        except Exception as e:
            print(f" [ERROR] Failed: {filename} - {e}")

    # Layout Generation
    if processed_assets:
        print("Generating PDF Layout...")
        sheets = generate_layout_sheet(processed_assets)
        
        output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILENAME)
        
        if len(sheets) == 1:
            sheets[0].save(output_path, resolution=float(DPI))
        else:
            sheets[0].save(output_path, save_all=True, append_images=sheets[1:], resolution=float(DPI))
            
        print(f"Success! Output saved to: {output_path}")

if __name__ == "__main__":
    main()
