from PIL import Image
import os

def merge_jpg_vertical(img_paths, save_path="merged_vertical.jpg"):
    """纵向拼接（仅验证宽度一致，高度允许不同，提前校验65500像素阈值）"""
    try:
        imgs = []
        target_width = None
        for path in img_paths:
            img = Image.open(path).convert("RGB")
            if target_width is None:
                target_width = img.size[0]
            else:
                if img.size[0] != target_width:
                    raise ValueError(f"图片 {path} 宽度不一致！预期{target_width}px，实际{img.size[0]}px")
            imgs.append(img)

        total_height = sum(img.size[1] for img in imgs)
        # 提前校验高度是否超限（JPEG 65500像素上限）
        if total_height > 65500:
            raise ValueError(f"合并后高度 {total_height}px 超过65500px上限！将自动拆分合并")
        
        merged_img = Image.new("RGB", (target_width, total_height))
        current_y = 0
        for img in imgs:
            merged_img.paste(img, (0, current_y))
            current_y += img.size[1]

        merged_img.save(save_path, quality=95)
        print(f"✅ 合并成功：{save_path}（{target_width}×{total_height}px）")
    except Exception as e:
        print(f"❌ 合并失败：{e}")
        raise  # 抛出异常，触发拆分逻辑

def get_jpg_from_folder(folder_path):
    """读取单个文件夹内的所有JPG，按文件名数字排序"""
    img_paths = []
    for file in os.listdir(folder_path):
        # 兼容 .jpg / .jpeg 后缀（忽略大小写）
        if file.lower().endswith((".jpg", ".jpeg")):
            img_paths.append(os.path.join(folder_path, file))
    
    if not img_paths:
        raise ValueError(f"⚠️ 文件夹 {folder_path} 中未找到任何JPG/JPEG图片！")
    
    # 按文件名中的数字排序（避免 10.jpg 排在 2.jpg 前面）
    def extract_number(filename):
        return int(''.join(filter(str.isdigit, os.path.basename(filename))))
    
    img_paths.sort(key=extract_number)
    print(f"📂 从 {folder_path} 读取到 {len(img_paths)} 张JPG图片")
    return img_paths

def batch_merge_single_folder(folder_path, batch_size=50):
    """处理单个子文件夹：拆分合并（避免尺寸超限）"""
    try:
        img_list = get_jpg_from_folder(folder_path)
        # 拆分图片为多个批次
        batches = [img_list[i:i+batch_size] for i in range(0, len(img_list), batch_size)]
        
        for idx, batch in enumerate(batches):
            # 合并后的保存路径：子文件夹内生成「合并长图_1.jpg」「合并长图_2.jpg」等
            save_path = os.path.join(folder_path, f"合并长图_{idx+1}.jpg")
            try:
                merge_jpg_vertical(batch, save_path)
            except Exception as e:
                # 若单批次仍超限，自动缩小批次重试
                print(f"⚠️ 第{idx+1}批合并失败，尝试缩小批次（{batch_size}→{batch_size//2}）")
                sub_batches = [batch[i:i+batch_size//2] for i in range(0, len(batch), batch_size//2)]
                for sub_idx, sub_batch in enumerate(sub_batches):
                    sub_save_path = os.path.join(folder_path, f"合并长图_{idx+1}_{sub_idx+1}.jpg")
                    merge_jpg_vertical(sub_batch, sub_save_path)
    except Exception as e:
        print(f"❌ 处理文件夹 {folder_path} 失败：{e}")

def batch_merge_all_subfolders(root_folder, batch_size=50):
    """
    处理根文件夹下的所有子文件夹（核心函数）
    :param root_folder: 大文件夹路径（包含所有待处理的子文件夹）
    :param batch_size: 每批合并的图片数（默认50，可根据单张图片高度调整）
    """
    # 遍历根文件夹下的所有条目
    for entry in os.listdir(root_folder):
        entry_path = os.path.join(root_folder, entry)
        # 仅处理「子文件夹」（跳过文件）
        if os.path.isdir(entry_path):
            print("\n" + "="*50)
            print(f"开始处理子文件夹：{entry_path}")
            print("="*50)
            # 处理当前子文件夹内的图片合并
            batch_merge_single_folder(entry_path, batch_size)
    
    print("\n" + "="*50)
    print("✅ 所有子文件夹处理完成！")
    print("="*50)

# 主调用入口（只需修改根文件夹路径）
if __name__ == "__main__":
    # ========== 只需修改这一行！==========
    # 根文件夹：包含所有待处理子文件夹的大文件夹路径
    ROOT_FOLDER = r"D:\code\python\打通一条双向隧道"
    
    # 每批合并的图片数（可调整：单张图片越高，batch_size越小，比如单张高2000px→设为30）
    BATCH_SIZE = 50
    
    # 开始批量处理所有子文件夹
    batch_merge_all_subfolders(ROOT_FOLDER, BATCH_SIZE)