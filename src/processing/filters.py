
import cv2

def apply_grayscale(image_path, output_path):
    """Applies a grayscale filter using OpenCV."""
    img = cv2.imread(image_path)
    if img is None: return
    grayscale_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    grayscale_bgr = cv2.cvtColor(grayscale_img, cv2.COLOR_GRAY2BGR)
    cv2.imwrite(output_path, grayscale_bgr)

def apply_edge_detect(image_path, output_path):
    """Applies Canny edge detection using OpenCV."""
    img = cv2.imread(image_path)
    if img is None: return
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    overlay = cv2.addWeighted(img, 0.75, edges_bgr, 0.25, 0)
    cv2.imwrite(output_path, overlay)

def apply_blur(image_path, output_path):
    """Applies a heavy gaussian blur filter using OpenCV."""
    img = cv2.imread(image_path)
    if img is None: return
    # Kernel size must be odd
    blur_img = cv2.GaussianBlur(img, (51, 51), 0)
    cv2.imwrite(output_path, blur_img)

def apply_extreme(image_path, output_path):
    """Applies a very heavy composite filter (blur + Canny edges) using OpenCV."""
    img = cv2.imread(image_path)
    if img is None: return
    # A large kernel size for blur is very CPU-intensive
    blur_img = cv2.GaussianBlur(img, (51, 51), 0)
    # Apply Canny edge detection on the blurred image
    gray = cv2.cvtColor(blur_img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    overlay = cv2.addWeighted(blur_img, 0.75, edges_bgr, 0.25, 0)
    cv2.imwrite(output_path, overlay)


FILTERS = {
    'grayscale': apply_grayscale,
    'edge_detect': apply_edge_detect,
    'blur': apply_blur,
    'extreme': apply_extreme,
}

def apply_filter(image_path, output_path, filter_type='grayscale'):
    """
    Applies a specified filter to an image.
    """
    if filter_type not in FILTERS:
        raise ValueError(f"Unknown filter type: {filter_type}. Available filters: {list(FILTERS.keys())}")
    
    filter_func = FILTERS[filter_type]
    filter_func(image_path, output_path)
