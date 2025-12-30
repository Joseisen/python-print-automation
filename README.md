# Automated Print Layout Generator

## Business Case
**Problem:** A manual workflow required processing 50+ raw images into standardized, circular print-ready assets with specific border requirements. Using traditional design software (Photoshop/Illustrator), this process took approximately 5-7 minutes per unit due to manual masking, resizing, and alignment.

**Solution:** I developed a Python automation script using the `Pillow` library to batch-process the images. The script handles:
1.  **Geometric Processing:** Center-weighted cropping and circular masking.
2.  **Asset Generation:** Dynamic border creation and "hole-punch" guide placement.
3.  **Layout Optimization:** Automatically calculating grid layouts to maximize usage of US Letter (8.5x11) paper at 300 DPI.

## Impact
* **Efficiency:** Reduced processing time from ~5 hours to <30 seconds for the entire batch.
* **Accuracy:** Eliminated human error in alignment and sizing.
* **Scalability:** The script can handle n-volume inputs without additional resource cost.

## Technical Stack
* **Language:** Python 3.x
* **Libraries:** `Pillow` (PIL) for image manipulation; `os` for file system handling.
* **Logic:** Custom coordinate geometry for dynamic canvas sizing.

## Usage
1.  Place raw images in the `/input` folder.
2.  Run the script: `python ornament_generator.py`
3.  Retrieve the print-ready PDF from the `/output` folder.
