import argparse
import sys
import cv2
import numpy as np
import qrcode
from PIL import Image

def matrix_to_ascii(matrix, invert=False, mode='half'):
    """
    Converts a boolean matrix (True for black, False for white) to ASCII.
    """
    num_modules_y = len(matrix)
    num_modules_x = len(matrix[0]) if num_modules_y > 0 else 0
    
    ascii_qr = []
    quiet_zone = 2
    
    if mode == 'full':
        black_char = "██"
        white_char = "  "
        if invert:
            black_char, white_char = white_char, black_char
            
        for _ in range(quiet_zone):
            ascii_qr.append(white_char * (num_modules_x + 2 * quiet_zone))
            
        for y in range(num_modules_y):
            line = white_char * quiet_zone
            for x in range(num_modules_x):
                line += black_char if matrix[y][x] else white_char
            line += white_char * quiet_zone
            ascii_qr.append(line)
            
        for _ in range(quiet_zone):
            ascii_qr.append(white_char * (num_modules_x + 2 * quiet_zone))
            
    else:
        # Half-block mode
        blocks = {
            (0, 0): " ",
            (0, 1): "▄",
            (1, 0): "▀",
            (1, 1): "█"
        }
        if invert:
            blocks = { (1, 1): " ", (1, 0): "▄", (0, 1): "▀", (0, 0): "█" }

        for _ in range((quiet_zone + 1) // 2):
            ascii_qr.append(blocks[(0, 0)] * (num_modules_x + 2 * quiet_zone))

        for y in range(0, num_modules_y, 2):
            line = blocks[(0, 0)] * quiet_zone
            for x in range(num_modules_x):
                top_val = 1 if matrix[y][x] else 0
                bottom_val = 0
                if y + 1 < num_modules_y:
                    bottom_val = 1 if matrix[y+1][x] else 0
                line += blocks[(top_val, bottom_val)]
            line += blocks[(0, 0)] * quiet_zone
            ascii_qr.append(line)
        
        for _ in range((quiet_zone + 1) // 2):
            ascii_qr.append(blocks[(0, 0)] * (num_modules_x + 2 * quiet_zone))
    
    return "\n".join(ascii_qr)

def decode_qr_image(image_path):
    """
    Attempts to decode a QR code from an image using OpenCV.
    Returns the decoded text or None.
    """
    img = cv2.imread(image_path)
    if img is None:
        return None
    
    detector = cv2.QRCodeDetector()
    data, points, _ = detector.detectAndDecode(img)
    if data:
        return data
    
    # Try with grayscale and thresholding if direct detection fails
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY)
    data, points, _ = detector.detectAndDecode(thresh)
    return data if data else None

def image_to_matrix(image_path):
    """
    Fallback method: converts image pixels directly to a boolean matrix.
    """
    img = Image.open(image_path).convert('L')
    threshold = 128
    img = img.point(lambda p: 255 if p > threshold else 0)
    
    width, height = img.size
    pixels = img.load()
    
    left, top, right, bottom = width, height, 0, 0
    found = False
    for y in range(height):
        for x in range(width):
            if pixels[x, y] == 0:
                left = min(left, x)
                top = min(top, y)
                right = max(right, x)
                bottom = max(bottom, y)
                found = True
    
    if not found:
        return None

    img = img.crop((left, top, right + 1, bottom + 1))
    width, height = img.size
    pixels = img.load()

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
    
    matrix = []
    for y in range(num_modules_y):
        row = []
        for x in range(num_modules_x):
            px = int((x + 0.5) * ms_x)
            py = int((y + 0.5) * ms_y)
            row.append(pixels[px, py] == 0)
        matrix.append(row)
    return matrix

def get_qr_ascii(image_path, invert=False, mode='half', use_fallback=True):
    # Step 1: Try to decode the QR code
    decoded_text = decode_qr_image(image_path)
    
    if decoded_text:
        # Step 2: Regenerate QR matrix from text
        qr = qrcode.QRCode()
        qr.add_data(decoded_text)
        qr.make(fit=True)
        # get_matrix() returns a list of lists of booleans (True for black)
        # Note: qrcode library includes its own quiet zone by default, 
        # but we can strip it or use it. get_matrix() includes it.
        # Let's strip the default 4-module border to use our own quiet_zone control.
        matrix = qr.get_matrix()
        border = 4
        stripped_matrix = [row[border:-border] for row in matrix[border:-border]]
        return matrix_to_ascii(stripped_matrix, invert, mode)
    
    # Step 3: Fallback to pixel analysis
    if use_fallback:
        matrix = image_to_matrix(image_path)
        if matrix:
            return matrix_to_ascii(matrix, invert, mode)
    
    return "Failed to decode QR code and fallback analysis failed."

def main():
    parser = argparse.ArgumentParser(description="Convert QR code image to ASCII (by decoding or analysis)")
    parser.add_argument("image", help="Path to the QR code image")
    parser.add_argument("-i", "--invert", action="store_true", help="Invert colors")
    parser.add_argument("-m", "--mode", choices=['half', 'full'], default='half', 
                        help="Display mode: 'half' (compact) or 'full' (wider)")
    parser.add_argument("-o", "--output", help="Output file (optional)")
    parser.add_argument("--no-fallback", action="store_false", dest="use_fallback", 
                        help="Disable pixel-analysis fallback if decoding fails")
    
    args = parser.parse_args()
    
    try:
        result = get_qr_ascii(args.image, args.invert, args.mode, args.use_fallback)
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
