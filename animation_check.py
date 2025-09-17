import os
from PIL import Image
import imagehash

def generate_animation_exclusion_list(
    image_folder, 
    watermark_exclude_path="watermark_exclude.txt",
    output_list_path="animation_exclude.txt",
    threshold=5
):
    try:
        with open(watermark_exclude_path, "r") as f:
            watermark_excluded_set = set(line.strip() for line in f)
        print(f"已读取水印排除列表，将忽略 {len(watermark_excluded_set)} 个文件。")
    except FileNotFoundError:
        watermark_excluded_set = set()
        print("未找到水印排除列表，将分析所有图片。")

    import re
    def natural_sort_key(s):
        return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]
    try:
        all_files = [f for f in os.listdir(image_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        all_files.sort(key=natural_sort_key)
    except FileNotFoundError:
        print(f"错误：找不到图片文件夹 '{image_folder}'")
        return
        
    # 只分析那些通过了水印检测的图片
    valid_slides = [f for f in all_files if f not in watermark_excluded_set]
    
    print("\n--- 开始动画帧精简 ---")
    excluded_by_animation = []

    if len(valid_slides) > 1:
        for i in range(1, len(valid_slides)):
            prev_file, curr_file = valid_slides[i-1], valid_slides[i]
            prev_path = os.path.join(image_folder, prev_file)
            curr_path = os.path.join(image_folder, curr_file)

            try:
                hash_prev = imagehash.phash(Image.open(prev_path))
                hash_curr = imagehash.phash(Image.open(curr_path))
                distance = hash_prev - hash_curr

                if distance <= threshold:
                    excluded_by_animation.append(prev_file)
                    print(f"-> '{prev_file}' 和 '{curr_file}' 相似 (距离: {distance})，前者加入排除列表。")
            except Exception as e:
                print(f"比较时出错: {e}")

    with open(output_list_path, "w") as f:
        # 使用 set 去重，防止一个文件因多次相似而被重复记录
        for filename in sorted(list(set(excluded_by_animation))):
            f.write(filename + "\n")

    print(f"\n动画帧精简完成。共 {len(set(excluded_by_animation))} 张图片被加入排除列表 '{output_list_path}'。")

# --- 使用配置 ---
image_folder = "Path\\to\\your\\images"
at = 15   # 设置阈值, 越大越严格
generate_animation_exclusion_list(image_folder, threshold=at)
