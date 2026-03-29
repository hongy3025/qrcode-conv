import argparse
import sys
import cv2
import qrcode


def matrix_to_ascii(matrix, invert=False, mode="half"):
    """
    Converts a boolean matrix (True for black, False for white) to ASCII.
    """
    num_modules_y = len(matrix)
    num_modules_x = len(matrix[0]) if num_modules_y > 0 else 0

    ascii_qr = []
    # Standard QR quiet zone is 4 modules.
    qz = 4

    if mode == "full":
        black_char = "██"
        white_char = "  "
        if invert:
            black_char, white_char = white_char, black_char

        for _ in range(qz):
            ascii_qr.append(white_char * (num_modules_x + 2 * qz))

        for y in range(num_modules_y):
            line = white_char * qz
            for x in range(num_modules_x):
                line += black_char if matrix[y][x] else white_char
            line += white_char * qz
            ascii_qr.append(line)

        for _ in range(qz):
            ascii_qr.append(white_char * (num_modules_x + 2 * qz))

    elif mode == "braille":
        # Braille mode (2x4 pixels per character)
        # Braille is ultra-compact but can be hard to scan due to small dots.
        total_x = ((num_modules_x + 2 * qz + 1) // 2) * 2
        total_y = ((num_modules_y + 2 * qz + 3) // 4) * 4

        for char_y in range(0, total_y, 4):
            line = ""
            for char_x in range(0, total_x, 2):
                byte = 0

                def get_val(dx, dy):
                    mx = char_x + dx - qz
                    my = char_y + dy - qz
                    if 0 <= mx < num_modules_x and 0 <= my < num_modules_y:
                        val = matrix[my][mx]
                        return not val if invert else val
                    return False

                if get_val(0, 0): byte |= 1 << 0
                if get_val(0, 1): byte |= 1 << 1
                if get_val(0, 2): byte |= 1 << 2
                if get_val(1, 0): byte |= 1 << 3
                if get_val(1, 1): byte |= 1 << 4
                if get_val(1, 2): byte |= 1 << 5
                if get_val(0, 3): byte |= 1 << 6
                if get_val(1, 3): byte |= 1 << 7

                line += chr(0x2800 + byte)
            ascii_qr.append(line)

    elif mode == "quad":
        # Quadrant mode (2x2 pixels per character)
        # Solid blocks, better scannability than Braille.
        quads = {
            (0, 0, 0, 0): " ",
            (1, 0, 0, 0): "▘",
            (0, 1, 0, 0): "▝",
            (0, 0, 1, 0): "▖",
            (0, 0, 0, 1): "▗",
            (1, 1, 0, 0): "▀",
            (1, 0, 1, 0): "▌",
            (1, 0, 0, 1): "▚",
            (0, 1, 1, 0): "▞",
            (0, 1, 0, 1): "▐",
            (0, 0, 1, 1): "▄",
            (1, 1, 1, 0): "▛",
            (1, 1, 0, 1): "▜",
            (1, 0, 1, 1): "▙",
            (0, 1, 1, 1): "▟",
            (1, 1, 1, 1): "█",
        }

        total_x = ((num_modules_x + 2 * qz + 1) // 2) * 2
        total_y = ((num_modules_y + 2 * qz + 1) // 2) * 2

        for char_y in range(0, total_y, 2):
            line = ""
            for char_x in range(0, total_x, 2):
                def get_val(dx, dy):
                    mx = char_x + dx - qz
                    my = char_y + dy - qz
                    if 0 <= mx < num_modules_x and 0 <= my < num_modules_y:
                        val = matrix[my][mx]
                        return 0 if val == invert else 1
                    return 0

                key = (get_val(0, 0), get_val(1, 0), get_val(0, 1), get_val(1, 1))
                line += quads[key]
            ascii_qr.append(line)

    elif mode == "terminal":
        # Terminal mode using ANSI escape codes for foreground/background colors.
        # This provides solid 1x2 modules per character cell.
        # Foreground = top module, Background = bottom module.
        # Character = U+2580 (Upper half block)
        # Escape codes: \033[38;5;Xm (FG), \033[48;5;Xm (BG)
        # X: 0 for black, 15 for white
        
        black = "0"
        white = "15"
        if invert:
            black, white = white, black

        total_x = num_modules_x + 2 * qz
        total_y = ((num_modules_y + 2 * qz + 1) // 2) * 2
        
        for char_y in range(0, total_y, 2):
            line = ""
            for char_x in range(0, total_x):
                def get_is_black(x, y):
                    mx = x - qz
                    my = y - qz
                    if 0 <= mx < num_modules_x and 0 <= my < num_modules_y:
                        return matrix[my][mx]
                    return False

                top_black = get_is_black(char_x, char_y)
                bottom_black = get_is_black(char_x, char_y + 1)
                
                fg = black if top_black else white
                bg = black if bottom_black else white
                
                line += f"\033[38;5;{fg}m\033[48;5;{bg}m▀"
            line += "\033[0m" # Reset
            ascii_qr.append(line)

    else:
        # Half-block mode (1x2 pixels per character)
        blocks = {(0, 0): " ", (0, 1): "▄", (1, 0): "▀", (1, 1): "█"}
        if invert:
            blocks = {(1, 1): " ", (1, 0): "▄", (0, 1): "▀", (0, 0): "█"}

        total_y = ((num_modules_y + 2 * qz + 1) // 2) * 2
        total_x = num_modules_x + 2 * qz

        for y in range(0, total_y, 2):
            line = ""
            for x in range(total_x):
                def get_val(curr_x, curr_y):
                    mx = curr_x - qz
                    my = curr_y - qz
                    if 0 <= mx < num_modules_x and 0 <= my < num_modules_y:
                        return 1 if matrix[my][mx] else 0
                    return 0
                
                top_val = get_val(x, y)
                bottom_val = get_val(x, y + 1)
                line += blocks[(top_val, bottom_val)]
            ascii_qr.append(line)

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


def get_qr_ascii(image_path, invert=False, mode="half"):
    # Step 1: Try to decode the QR code
    decoded_text = decode_qr_image(image_path)

    if not decoded_text:
        return "Failed to decode QR code. The image may be too complex or corrupted."

    # Step 2: Regenerate QR matrix from text
    qr = qrcode.QRCode()
    qr.add_data(decoded_text)
    qr.make(fit=True)

    # get_matrix() returns a list of lists of booleans (True for black)
    # The default border is 4 modules.
    matrix = qr.get_matrix()
    border = 4
    stripped_matrix = [row[border:-border] for row in matrix[border:-border]]

    return matrix_to_ascii(stripped_matrix, invert, mode)


def main():
    parser = argparse.ArgumentParser(
        description="Convert QR code image to ASCII by decoding and regenerating"
    )
    parser.add_argument("image", help="Path to the QR code image")
    parser.add_argument("-i", "--invert", action="store_true", help="Invert colors")
    parser.add_argument(
        "-m",
        "--mode",
        choices=["half", "full", "braille", "quad", "terminal"],
        default="half",
        help="Display mode: 'half' (standard 1x2), 'full' (large 1x1), 'braille' (tiny 2x4, low scanability), 'quad' (compact 2x2, solid), or 'terminal' (compact 1x2, solid colors)",
    )
    parser.add_argument("-o", "--output", help="Output file (optional)")

    args = parser.parse_args()

    try:
        result = get_qr_ascii(args.image, args.invert, args.mode)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(result)
            print(f"ASCII QR code saved to {args.output}")
        else:
            print(result)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
