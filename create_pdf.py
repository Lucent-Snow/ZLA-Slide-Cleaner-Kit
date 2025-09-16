from PIL import Image
import os

def create_pdf_from_exclusion_lists(
    image_folder,
    exclude_files_to_check,
    output_pdf_path="Final_Course_Notes.pdf"
):
    """
    智能检测并读取存在的排除列表，然后将文件夹中剩余的图片合并成一个PDF文件。
    
    :param image_folder: 图片文件夹的路径。
    :param exclude_files_to_check: 一个包含【可能存在】的排除列表文件名的列表。
    :param output_pdf_path: 输出的PDF文件名。
    """
    master_exclude_set = set()

    print("--- 开始检测排除列表 ---")
    # 智能检测并加载存在的排除列表
    found_files_count = 0
    for file_path in exclude_files_to_check:
        if os.path.exists(file_path):
            found_files_count += 1
            print(f"✓ 发现并加载排除列表: '{file_path}'")
            with open(file_path, "r") as f:
                master_exclude_set.update(line.strip() for line in f)
        else:
            print(f"i 未发现排除列表: '{file_path}' (已跳过)")
    
    if found_files_count == 0:
        print("\n提示：未找到任何排除列表，将尝试合并文件夹中的所有图片。")
    else:
        print(f"\n总计需要排除 {len(master_exclude_set)} 个唯一的文件。")

    # --- 获取所有原始图片并筛选 ---
    import re
    def natural_sort_key(s):
        return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]
    try:
        all_files = [f for f in os.listdir(image_folder) 
                    if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        all_files.sort(key=natural_sort_key)
    except FileNotFoundError:
        print(f"错误：找不到图片文件夹 '{image_folder}'")
        return
        
    images_to_include = [f for f in all_files if f not in master_exclude_set]
    
    if not images_to_include:
        print("筛选后没有可用于生成PDF的图片。程序已停止。")
        return
        
    print(f"筛选完成，共 {len(images_to_include)} 张图片将被写入PDF。")
    print("\n正在生成PDF，请稍候...")

    # --- 合成PDF ---
    image_objects = []
    try:
        # 使用第一张有效图片作为PDF的封面
        cover_path = os.path.join(image_folder, images_to_include[0])
        cover = Image.open(cover_path).convert("RGB")
        
        # 处理剩余的图片
        for filename in images_to_include[1:]:
            file_path = os.path.join(image_folder, filename)
            try:
                img = Image.open(file_path).convert("RGB")
                image_objects.append(img)
            except Exception as e:
                print(f"警告：跳过无法打开的图片 '{filename}': {e}")
            
        cover.save(output_pdf_path, "PDF", resolution=100.0, save_all=True, append_images=image_objects)
        print(f"\n🎉 PDF创建成功！已保存至: '{output_pdf_path}'")
    except Exception as e:
        print(f"\n创建PDF时发生严重错误: {e}")

# --- 使用配置 ---
# 你只需要关心这几行

# 1. 你的图片文件夹路径
image_folder = "Path/to/your/image_folder"

# 2. 最终输出的PDF文件名
output_pdf_name = "课程讲义.pdf"

# 3. 把所有【可能】会用到的排除文件名都列在这里，脚本会自动检查它们是否存在

potential_exclusion_files = ["watermark_exclude.txt", "animation_exclude.txt"]

# --- 运行脚本 ---
#    现在你无需再修改任何东西，直接运行即可
create_pdf_from_exclusion_lists(image_folder, potential_exclusion_files, output_pdf_name)