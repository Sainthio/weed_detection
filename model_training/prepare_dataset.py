"""
数据集准备脚本
将 CottonWeedDet12 原始数据按 8:1:1 划分为 train/val/test，
生成 YOLOv8 所需的目录结构。
"""
import os
import shutil
import random
from pathlib import Path

# ========== 配置 ==========
SEED = 42
TRAIN_RATIO = 0.8
VAL_RATIO = 0.1
TEST_RATIO = 0.1

# 原始数据路径
RAW_DIR = Path(__file__).parent / "CottonWeedDet12"
IMG_DIR = RAW_DIR / "weedImages"
LABEL_DIR = RAW_DIR / "annotation_YOLO_txt"

# 输出路径
OUTPUT_DIR = Path(__file__).parent / "datasets" / "CottonWeedDet12"


def main():
    random.seed(SEED)

    # 收集所有样本（按文件名配对）
    img_files = sorted(IMG_DIR.glob("*.jpg"))
    print(f"共找到 {len(img_files)} 张图片")

    # 检查标注文件是否一一对应
    samples = []
    missing = 0
    for img_path in img_files:
        label_path = LABEL_DIR / (img_path.stem + ".txt")
        if not label_path.exists():
            missing += 1
            continue
        samples.append((img_path, label_path))

    if missing > 0:
        print(f"⚠️ {missing} 张图片缺少标注文件，已跳过")
    print(f"有效样本: {len(samples)}")

    # 随机打乱并划分
    random.shuffle(samples)
    n = len(samples)
    n_train = int(n * TRAIN_RATIO)
    n_val = int(n * VAL_RATIO)

    splits = {
        "train": samples[:n_train],
        "val": samples[n_train:n_train + n_val],
        "test": samples[n_train + n_val:],
    }

    for split_name, split_samples in splits.items():
        print(f"{split_name}: {len(split_samples)} 张")

    # 创建目录结构并复制文件
    for split_name, split_samples in splits.items():
        img_out = OUTPUT_DIR / "images" / split_name
        lbl_out = OUTPUT_DIR / "labels" / split_name
        img_out.mkdir(parents=True, exist_ok=True)
        lbl_out.mkdir(parents=True, exist_ok=True)

        for img_path, label_path in split_samples:
            shutil.copy2(img_path, img_out / img_path.name)
            shutil.copy2(label_path, lbl_out / label_path.name)

    print(f"\n✅ 数据集已准备完毕，输出到: {OUTPUT_DIR}")
    print("目录结构:")
    print("  datasets/CottonWeedDet12/")
    print("    images/train/  val/  test/")
    print("    labels/train/  val/  test/")


if __name__ == "__main__":
    main()
