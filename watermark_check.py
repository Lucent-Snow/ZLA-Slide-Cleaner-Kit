import cv2
import os

def generate_watermark_exclusion_list(
    image_folder, 
    watermark_path, 
    output_list_path="watermark_exclude.txt",
    threshold=0.8
):
    if not os.path.exists(watermark_path):
        print(f"错误：找不到水印模板 -> {watermark_path}")
        return

    # 用 Pillow 读取水印模板，兼容中文路径
    try:
        from PIL import Image
        import numpy as np
        template_img = Image.open(watermark_path).convert('L')
        template = np.array(template_img)
    except Exception as e:
        print(f"错误：无法读取水印模板 '{watermark_path}'，{e}")
        return

    import re
    def natural_sort_key(s):
        return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]
    try:
        all_files = [f for f in os.listdir(image_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        all_files.sort(key=natural_sort_key)
    except FileNotFoundError:
        print(f"错误：找不到文件夹 '{image_folder}'")
        return

    print("--- 开始水印检测 ---")
    excluded_by_watermark = []

    for filename in all_files:
        file_path = os.path.join(image_folder, filename)
        try:
            # 用 Pillow 读取图片，兼容中文路径
            main_img = Image.open(file_path).convert('L')
            main_image = np.array(main_img)
            # OpenCV 的 matchTemplate 需要两者都是 numpy 数组
            res = cv2.matchTemplate(main_image, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(res)

            if max_val < threshold:
                excluded_by_watermark.append(filename)
                print(f"✗ 文件 '{filename}' 未找到水印 (匹配度: {max_val:.2f})")
            else:
                print(f"✓ 文件 '{filename}' 找到水印 (匹配度: {max_val:.2f})")
        except Exception as e:
            excluded_by_watermark.append(filename)
            print(f"警告：跳过无法处理的图片 '{filename}': {e}")

    with open(output_list_path, "w") as f:
        for filename in excluded_by_watermark:
            f.write(filename + "\n")

    print(f"\n水印检测完成。共 {len(excluded_by_watermark)} 张图片被加入排除列表 '{output_list_path}'。")

# --- 使用配置 ---
image_folder = "Path\\to\\your\\images"
watermark_template_path = "Path\\to\\your\\watermark_template.png"
wt = 0.8   # 设置阈值, 越大越严格
generate_watermark_exclusion_list(image_folder, watermark_template_path, threshold=wt)
