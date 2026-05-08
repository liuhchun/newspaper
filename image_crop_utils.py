# image_crop_utils.py

from PIL import Image, ImageDraw
import os
from typing import List, Tuple, Union


class Point:
    """
    Represents a 2D point with x and y coordinates.
    """

    def __init__(self, x: int = 0, y: int = 0):
        self.x = x
        self.y = y

    def get_x(self) -> int:
        return self.x

    def set_x(self, x: int):
        self.x = x

    def get_y(self) -> int:
        return self.y

    def set_y(self, y: int):
        self.y = y

    def __repr__(self):
        return f"Point(x={self.x}, y={self.y})"


def _points_to_tuples(points: List[Point]) -> List[Tuple[int, int]]:
    """Helper function to convert List[Point] to List[Tuple[int, int]]"""
    return [(p.get_x(), p.get_y()) for p in points]


def crop_image_by_polygon(
        input_image_path: str,
        points: List[Point],
        output_image_path: str,
        jpg_background_color: Tuple[int, int, int] = (255, 255, 255)  # Default white for JPG
) -> str:
    """
    Crops an image based on a polygon defined by a list of points.

    Args:
        input_image_path (str): Path to the input image file.
        points (List[Point]): A list of Point objects defining the polygon vertices.
        output_image_path (str): Path where the cropped image will be saved.
        jpg_background_color (Tuple[int, int, int], optional): Background color (R,G,B) for JPEG outputs.
                                                              Defaults to white (255, 255, 255).

    Returns:
        str: The path to the output image file.

    Raises:
        FileNotFoundError: If the input image cannot be found or opened.
        OSError: If there's an issue writing the output file.
    """
    # Load the original image
    try:
        original_img = Image.open(input_image_path).convert("RGBA")  # Ensure alpha channel for masking
    except FileNotFoundError:
        raise FileNotFoundError(f"Cannot find or open image file: {input_image_path}")

    tuple_points = _points_to_tuples(points)

    # Calculate bounding box of the polygon
    min_x = min(p[0] for p in tuple_points)
    min_y = min(p[1] for p in tuple_points)
    max_x = max(p[0] for p in tuple_points)
    max_y = max(p[1] for p in tuple_points)

    width = max_x - min_x + 1
    height = max_y - min_y + 1

    # Create a mask image the size of the bounding box
    mask_img = Image.new("L", (width, height), 0)  # L mode for single-channel mask
    draw = ImageDraw.Draw(mask_img)

    # Define the polygon on the mask relative to the bounding box
    adjusted_polygon = [(p[0] - min_x, p[1] - min_y) for p in tuple_points]
    draw.polygon(adjusted_polygon, fill=255)  # Fill with white (255) inside the polygon

    # Crop the original image to the bounding box area
    cropped_bbox = original_img.crop((min_x, min_y, max_x + 1, max_y + 1))

    # Apply the mask to the cropped image
    # The mask will keep only the pixels where the mask is white (255)
    result_img = Image.new("RGBA", cropped_bbox.size, (0, 0, 0, 0))  # Start with transparent
    result_img.paste(cropped_bbox, mask=mask_img.split()[-1])  # Use the alpha channel from the mask

    # Determine output format based on file extension
    _, ext = os.path.splitext(output_image_path.lower())
    if ext in ['.jpg', '.jpeg']:
        # For JPEG, flatten against the specified background color
        bg_img = Image.new("RGB", result_img.size, jpg_background_color)
        # Paste the RGBA image onto the RGB background using its own alpha as a mask
        bg_img.paste(result_img, mask=result_img.split()[-1])
        bg_img.save(output_image_path, "JPEG")
    else:  # Default to PNG to preserve transparency
        result_img.save(output_image_path, "PNG")

    return output_image_path


def crop_image_by_polygon_buffer(
        original_image: Image.Image,
        points: List[Point]
) -> Image.Image:
    """
    Crops a PIL Image object based on a polygon defined by a list of points.

    Args:
        original_image (Image.Image): The PIL Image object to crop.
        points (List[Point]): A list of Point objects defining the polygon vertices.

    Returns:
        Image.Image: The cropped PIL Image object.
    """
    tuple_points = _points_to_tuples(points)

    # Calculate bounding box of the polygon
    min_x = min(p[0] for p in tuple_points)
    min_y = min(p[1] for p in tuple_points)
    max_x = max(p[0] for p in tuple_points)
    max_y = max(p[1] for p in tuple_points)

    width = max_x - min_x + 1
    height = max_y - min_y + 1

    # Create a mask image the size of the bounding box
    mask_img = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask_img)

    # Define the polygon on the mask relative to the bounding box
    adjusted_polygon = [(p[0] - min_x, p[1] - min_y) for p in tuple_points]
    draw.polygon(adjusted_polygon, fill=255)

    # Crop the original image to the bounding box area
    cropped_bbox = original_image.crop((min_x, min_y, max_x + 1, max_y + 1))

    # Apply the mask to the cropped image
    result_img = Image.new("RGBA", cropped_bbox.size, (0, 0, 0, 0))
    result_img.paste(cropped_bbox, mask=mask_img.split()[-1])

    return result_img


def crop_image_by_polygon_to_temp_file(
        input_image_path_or_image: Union[str, Image.Image],
        points: List[Point]
) -> str:
    """
    从图像对象创建临时文件

    Args:
        original_image: 原始图像对象
        points: 多边形顶点坐标列表

    Returns:
        临时文件路径
    """
    import tempfile

    # Determine if input is a path string or a PIL Image object
    if isinstance(input_image_path_or_image, str):
        # Input is a path, load the image first
        img_obj = Image.open(input_image_path_or_image).convert("RGBA")
        # Generate a unique temporary filename based on the input path's name
        base_name = os.path.splitext(os.path.basename(input_image_path_or_image))[0]
    elif isinstance(input_image_path_or_image, Image.Image):
        # Input is already a PIL Image object
        img_obj = input_image_path_or_image.copy().convert("RGBA")  # Make a copy to avoid modifying original
        base_name = "temp_image"
    else:
        raise TypeError("input_image_path_or_image must be a string (path) or a PIL Image object.")

    # Perform the cropping operation in memory
    cropped_img = crop_image_by_polygon_buffer(img_obj, points)

    # Create a temporary file
    temp_filename = f"{base_name}_crop_temp_{hash(tuple(_points_to_tuples(points))) % 100000}.png"
    temp_path = os.path.join(tempfile.gettempdir(), temp_filename)

    # Save the cropped image to the temporary file
    cropped_img.save(temp_path, "PNG")

    return temp_path


def crop_image_by_polygon_transparent(input_image_path: str, points: List[Point], output_image_path: str):
    """
    根据多边形坐标裁剪图像，保持透明度

    Args:
        input_image_path: 输入图像路径
        points: 多边形顶点坐标列表
        output_image_path: 输出图像路径

    Returns:
        输出文件路径
    """
    original_image = Image.open(input_image_path)
    result = crop_image_by_polygon_transparent_buffered_image(original_image, points)
    result.save(output_image_path, 'PNG')
    return output_image_path


def crop_image_by_polygon_transparent_buffered_image(original_image: Image.Image, points: List[Point]):
    """
    根据多边形坐标裁剪图像对象，保持透明度

    Args:
        original_image: 原始图像对象
        points: 多边形顶点坐标列表

    Returns:
        裁剪后的图像对象
    """
    width, height = original_image.size

    # 创建新图像
    result = Image.new('RGBA', (width, height), (0, 0, 0, 0))

    # 创建蒙版
    mask = Image.new('L', (width, height), 0)
    draw = ImageDraw.Draw(mask)

    # 获取坐标点
    coords = [(point.get_x(), point.get_y()) for point in points]

    # 绘制多边形蒙版
    draw.polygon(coords, fill=255)

    # 将原始图像应用到结果中，使用多边形蒙版
    result.paste(original_image, (0, 0), mask)

    return result

# Example usage:
if __name__ == "__main__":
    # Define your polygon points
    points = [
        Point(448, 170),
        Point(622, 170),
        Point(622, 312),
        Point(692, 312),
        Point(692, 350),
        Point(520, 350),
        Point(520, 290),
        Point(448, 290)
    ]

    points1 = [
        Point(1000, 120),
        Point(1514, 120),
        Point(1514, 375),
        Point(1000, 375)
    ]

    input_path = "D:/canvas.png"
    output_path = "D:/cropped_result.png"
    output_path1 = "D:/cropped_result1.png"

    try:
        # Method 1: Crop file to file
        result_file = crop_image_by_polygon(input_path, points, output_path)
        print(f"Cropped image saved to: {result_file}")

        result_file1 = crop_image_by_polygon_transparent(input_path, points1, output_path1)
        print(f"Cropped image saved to: {result_file1}")

        # Method 2: Crop PIL Image object
        # img = Image.open(input_path)
        # cropped_img_obj = crop_image_by_polygon_buffer(img, points)
        # cropped_img_obj.save("in_memory_cropped.png")
        # print("In-memory cropped image saved.")


    except Exception as e:
        print(f"An error occurred: {e}")