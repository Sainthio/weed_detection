"""
模型评估脚本
对训练好的 best.pt 进行详细评估，输出各类别指标和混淆矩阵。
适用于论文中的实验分析章节。

使用方法:
  python evaluate.py --weights runs/detect/cottonweed/weights/best.pt
  python evaluate.py --weights runs/detect/cottonweed/weights/best.pt --split test
"""
import argparse
from pathlib import Path
from ultralytics import YOLO


# 12 类杂草中英文对照（用于输出报告）
CLASS_NAMES_CN = [
    "铺地锦", "马唐", "鳢肠", "牛筋草", "牵牛花", "香附子",
    "长芒苋", "黄花稔", "马齿苋", "豚草", "决明", "斑地锦",
]

CLASS_NAMES_EN = [
    "Carpetweeds", "Crabgrass", "Eclipta", "Goosegrass",
    "Morningglory", "Nutsedge", "PalmerAmaranth", "PricklySida",
    "Purslane", "Ragweed", "Sicklepod", "SpottedSpurge",
]


def main():
    parser = argparse.ArgumentParser(description="YOLOv8 棉田杂草模型评估")
    parser.add_argument("--weights", type=str,
                        default=str(Path(__file__).parent / "runs" / "detect" / "cottonweed" / "weights" / "best.pt"),
                        help="模型权重路径")
    parser.add_argument("--data", type=str,
                        default=str(Path(__file__).parent / "dataset.yaml"),
                        help="数据集配置文件")
    parser.add_argument("--split", type=str, default="test",
                        choices=["val", "test"],
                        help="评估数据集划分 (val 或 test)")
    parser.add_argument("--device", type=str, default="0",
                        help="设备: 0=GPU, cpu=CPU")
    parser.add_argument("--imgsz", type=int, default=640,
                        help="输入图像尺寸")
    args = parser.parse_args()

    print("=" * 60)
    print("🌿 棉花田杂草检测模型评估")
    print("=" * 60)
    print(f"权重: {args.weights}")
    print(f"数据集: {args.split}")
    print("=" * 60)

    model = YOLO(args.weights)
    metrics = model.val(
        data=args.data,
        split=args.split,
        device=args.device,
        imgsz=args.imgsz,
        plots=True,         # 生成混淆矩阵等可视化图
        verbose=True,
    )

    # 汇总输出
    print("\n" + "=" * 60)
    print("📊 评估结果汇总")
    print("=" * 60)
    print(f"{'指标':<25} {'数值':>10}")
    print("-" * 40)
    print(f"{'mAP@0.5':<25} {metrics.box.map50:.4f}")
    print(f"{'mAP@0.5:0.95':<25} {metrics.box.map:.4f}")
    print(f"{'Precision (平均)':<25} {metrics.box.mp:.4f}")
    print(f"{'Recall (平均)':<25} {metrics.box.mr:.4f}")

    # 各类别 AP
    print("\n" + "=" * 60)
    print("📋 各类别 AP@0.5")
    print("=" * 60)
    print(f"{'类别ID':<6} {'英文名':<18} {'中文名':<8} {'AP@0.5':>8}")
    print("-" * 45)

    ap50_per_class = metrics.box.ap50
    for i in range(len(CLASS_NAMES_EN)):
        if i < len(ap50_per_class):
            ap = ap50_per_class[i]
            print(f"{i:<6} {CLASS_NAMES_EN[i]:<18} {CLASS_NAMES_CN[i]:<8} {ap:>8.4f}")

    print("-" * 45)
    print(f"{'平均':<6} {'':<18} {'':<8} {metrics.box.map50:>8.4f}")
    print("\n✅ 评估完成！混淆矩阵等图表已保存在训练目录中。")


if __name__ == "__main__":
    main()
