import numpy as np
import cv2

def generate_image(filename, seed=0):
    np.random.seed(seed)
    # Create a 256x256 grayscale image with random patterns
    img = (np.random.rand(256, 256) * 255).astype(np.uint8)
    # Add some lines to simulate ridges
    for i in range(20, 236, 12):
        cv2.line(img, (i, 0), (i, 255), int(100 + 100 * np.sin(i)), 2)
    cv2.imwrite(filename, img)

if __name__ == "__main__":
    generate_image("fingerprint.tif", seed=42)
    generate_image("palmprint.tif", seed=99)
    print("Sample images 'fingerprint.tif' and 'palmprint.tif' generated.")