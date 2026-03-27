import argparse
from PIL import Image
import sys

def get_qr_ascii(image_path, invert=False, mode='half'):
    # Open image and convert to black and white
    img = Image.open(image_path).convert('L')
    
    # Simple binarization
    threshold = 128
    img = img.point(lambda p: 255 if p > threshold else 0)
    
    # Find the bounding box of the QR code (remove quiet zone)
    width, height = img.size
    pixels = img.load()
    
    left, top, right, bottom = width, height, 0, 0
    found = False
    for y in range(height):
        for x in range(width):
            if pixels[x, y] == 0:  # Black pixel
                left = min(left, x)
                top = min(top, y)
                right = max(right, x)
                bottom = max(bottom, y)
                found = True
    
    if not found:
        return "No QR code found (no black pixels)."

    # Crop to the QR code itself
    img = img.crop((left, top, right + 1, bottom + 1))
    width, height = img.size
    pixels = img.load()

    # Determine module size by looking at pixel runs
    runs = []
    mid_y = height // 2
    x = 0
    while x < width:
        color = pixels[x, mid_y]
        run_len = 0
        while x < width and pixels[x, mid_y] == color:
            run_len += 1
            x += 1
        runs.append(run_len)
    
    mid_x = width // 2
    y = 0
    while y < height:
        color = pixels[mid_x, y]
        run_len = 0
        while y < height and pixels[mid_x, y] == color:
            run_len += 1
            y += 1
        runs.append(run_len)
    
    valid_runs = [r for r in runs if r > 0]
    module_size = min(valid_runs) if valid_runs else 1
    
    num_modules_x = round(width / module_size)
    num_modules_y = round(height / module_size)
    ms_x = width / num_modules_x
    ms_y = height / num_modules_y
    
    ascii_qr = []
    quiet_zone = 2

    if mode == 'full':
        # Full block mode (██ vs   )
        black_char = "██"
        white_char = "  "
        if invert:
            black_char, white_char = white_char, black_char
            
        # Top quiet zone
        for _ in range(quiet_zone):
            ascii_qr.append(white_char * (num_modules_x + 2 * quiet_zone))
            
        for y in range(num_modules_y):
            line = white_char * quiet_zone
            for x in range(num_modules_x):
                px = int((x + 0.5) * ms_x)
                py = int((y + 0.5) * ms_y)
                if pixels[px, py] == 0:
                    line += black_char
                else:
                    line += white_char
            line += white_char * quiet_zone
            ascii_qr.append(line)
            
        # Bottom quiet zone
        for _ in range(quiet_zone):
            ascii_qr.append(white_char * (num_modules_x + 2 * quiet_zone))
            
    else:
        # Half-block mode (▀, ▄, █,  )
        blocks = {
            (0, 0): " ",
            (0, 1): "▄",
            (1, 0): "▀",
            (1, 1): "█"
        }
        if invert:
            blocks = { (1, 1): " ", (1, 0): "▄", (0, 1): "▀", (0, 0): "█" }

        # Top quiet zone
        for _ in range((quiet_zone + 1) // 2):
            ascii_qr.append(blocks[(0, 0)] * (num_modules_x + 2 * quiet_zone))

        for y in range(0, num_modules_y, 2):
            line = blocks[(0, 0)] * quiet_zone
            for x in range(num_modules_x):
                px = int((x + 0.5) * ms_x)
                py_top = int((y + 0.5) * ms_y)
                top_val = 1 if pixels[px, py_top] == 0 else 0
                
                bottom_val = 0
                if y + 1 < num_modules_y:
                    py_bottom = int((y + 1 + 0.5) * ms_y)
                    bottom_val = 1 if pixels[px, py_bottom] == 0 else 0
                
                line += blocks[(top_val, bottom_val)]
            line += blocks[(0, 0)] * quiet_zone
            ascii_qr.append(line)
        
        # Bottom quiet zone
        for _ in range((quiet_zone + 1) // 2):
            ascii_qr.append(blocks[(0, 0)] * (num_modules_x + 2 * quiet_zone))
    
    return "\n".join(ascii_qr)

def main():
    parser = argparse.ArgumentParser(description="Convert QR code image to ASCII")
    parser.add_argument("image", help="Path to the QR code image")
    parser.add_argument("-i", "--invert", action="store_true", help="Invert colors")
    parser.add_argument("-m", "--mode", choices=['half', 'full'], default='half', 
                        help="Display mode: 'half' (using half-blocks, compact) or 'full' (using full blocks, wider)")
    parser.add_argument("-o", "--output", help="Output file (optional)")
    
    args = parser.parse_args()
    
    try:
        result = get_qr_ascii(args.image, args.invert, args.mode)
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(result)
            print(f"ASCII QR code saved to {args.output}")
        else:
            print(result)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
