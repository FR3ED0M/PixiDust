import sys
from collections import defaultdict, Counter
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np
import tkinter as tk
from tkinter import filedialog

def get_color_categories(pixels_array, saturation_threshold=0.1, value_threshold=0.1):
    """
    Determines the broader color category for an array of RGB pixels using vectorized operations.
    
    Args:
        pixels_array (np.ndarray): A NumPy array of shape (N, 3) containing RGB values (0-255).
        saturation_threshold (float): Threshold below which a color is considered grayscale.
        value_threshold (float): Threshold below which a color is considered black.
    
    Returns:
        np.ndarray: An array of strings, where each string is the color category.
    """
    # Normalize RGB values to a range of 0-1
    rgb_normalized = pixels_array / 255.0
    
    # Convert the entire array to HSV
    hsv_array = mcolors.rgb_to_hsv(rgb_normalized)
    h = hsv_array[:, 0]
    s = hsv_array[:, 1]
    v = hsv_array[:, 2]

    # Initialize a results array with a default value
    color_categories = np.full(pixels_array.shape[0], 'Other', dtype='U20')

    # Use vectorized conditions to assign categories
    # Grayscale Check
    gray_mask = s < saturation_threshold
    black_mask = np.logical_and(gray_mask, v < value_threshold)
    white_mask = np.logical_and(gray_mask, v > 1 - value_threshold)
    gray_only_mask = np.logical_and(gray_mask, np.logical_not(np.logical_or(black_mask, white_mask)))

    color_categories[black_mask] = 'Black'
    color_categories[white_mask] = 'White'
    color_categories[gray_only_mask] = 'Gray'
    
    # Color Category Check based on Hue
    colored_mask = np.logical_not(gray_mask)
    hue_degrees = h * 360
    
    color_categories[np.logical_and(colored_mask, np.logical_or(hue_degrees >= 330, hue_degrees < 15))] = 'Red'
    color_categories[np.logical_and(colored_mask, np.logical_and(hue_degrees >= 15, hue_degrees < 45))] = 'Orange'
    color_categories[np.logical_and(colored_mask, np.logical_and(hue_degrees >= 45, hue_degrees < 70))] = 'Yellow'
    color_categories[np.logical_and(colored_mask, np.logical_and(hue_degrees >= 70, hue_degrees < 160))] = 'Green'
    color_categories[np.logical_and(colored_mask, np.logical_and(hue_degrees >= 160, hue_degrees < 200))] = 'Cyan'
    color_categories[np.logical_and(colored_mask, np.logical_and(hue_degrees >= 200, hue_degrees < 260))] = 'Blue'
    color_categories[np.logical_and(colored_mask, np.logical_and(hue_degrees >= 260, hue_degrees < 330))] = 'Purple/Pink'
    
    return color_categories

def analyze_image_pixels():
    """
    Analyzes an image to count pixels per color category and displays the results in a bar graph.
    """
    # Use Tkinter for a user-friendly file dialog to select an image.
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    file_path = filedialog.askopenfilename(
        title="Select an image file",
        filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.gif;*.bmp")]
    )

    # IMPORTANT: Destroy the root window to ensure the program doesn't hang.
    root.destroy()

    if not file_path:
        print("No image selected. Exiting.")
        return

    try:
        # Open the image file
        with Image.open(file_path) as img:
            # Ensure the image is in RGB format for consistent color analysis
            img_rgb = img.convert("RGB")
            
            # Convert image data to a NumPy array for fast, vectorized operations
            pixels_array = np.array(img_rgb)
            
            # Reshape the array to a list of pixels (N, 3)
            pixels_array = pixels_array.reshape(-1, 3)
            
            # Get the color categories using the vectorized function
            color_categories_result = get_color_categories(pixels_array)
            
            # Use a Counter to get the counts for each category
            color_category_counts = Counter(color_categories_result)
            
            # Prepare data for the bar graph
            categories = list(color_category_counts.keys())
            counts = list(color_category_counts.values())

            # Assign a representative color to each bar
            display_colors = []
            representative_colors = {
                'Red': '#ff0000', 'Orange': '#ffa500', 'Yellow': '#ffff00',
                'Green': '#008000', 'Cyan': '#00ffff', 'Blue': '#0000ff',
                'Purple/Pink': '#800080', 'Gray': '#808080', 'Black': '#000000',
                'White': '#ffffff', 'Other': '#cccccc'
            }
            for category in categories:
                display_colors.append(representative_colors.get(category, '#cccccc'))
            
            # Print the results
            print(f"Analyzing image: {file_path}")
            print(f"Total pixel count: {len(pixels_array)}")
            print("-" * 30)
            print("Pixel counts by color category:")
            for category, count in color_category_counts.items():
                print(f"  {category}: {count} pixels")
            print("-" * 30)

            # Create the bar graph
            plt.figure(figsize=(12, 8))
            plt.bar(categories, counts, color=display_colors)
            plt.title('Pixel Counts by Major Color Category')
            plt.xlabel('Color Category')
            plt.ylabel('Number of Pixels')
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            plt.show()

    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    analyze_image_pixels()
