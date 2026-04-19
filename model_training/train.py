"""
YOLOv8 棉花田杂草检测模型训练脚本

使用方法：
  1. 先运行 prepare_dataset.py 划分数据集
  2. 再运行本脚本开始训练
  3. 训练完成后，最优权重在 runs/detect/cottonweed/weights/best.pt

训练参数说明：
  --model: 预训练模型 (yolov8n/s/m/l/x)，n 最快，x 最精
  --epochs: 训练轮次，建议 100~300
  --batch: 批大小，根据显存调整 (8GB显存用8, 12GB用16)
  --imgsz: 输入图像尺寸，640 是标准值
  --device: 训练设备，0 表示第一块 GPU，cpu 表示用 CPU
"""
import argparse
from pathlib import Path
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description="YOLOv8 棉田杂草检测训练")
    parser.add_argument("--model", type=str, default="yolov8n.pt",
                        help="预训练模型: yolov8n.pt / yolov8s.pt / yolov8m.pt")
    parser.add_argument("--epochs", type=int, default=150,
                        help="训练轮次 (默认 150)")
    parser.add_argument("--batch", type=int, default=16,
                        help="批大小 (8GB显存用8, 12GB用16)")
    parser.add_argument("--imgsz", type=int, default=640,
                        help="输入图像尺寸 (默认 640)")
    parser.add_argument("--device", type=str, default="0",
                        help="训练设备: 0=GPU, cpu=CPU")
    parser.add_argument("--workers", type=int, default=4,
                        help="数据加载线程数")
    args = parser.parse_args()

    # 数据集配置文件路径（使用绝对路径）
    data_yaml = str(Path(__file__).parent / "dataset.yaml")

    print("=" * 50)
    print("🌿 棉花田杂草检测模型训练")
    print("=" * 50)
    print(f"模型: {args.model}")
    print(f"轮次: {args.epochs}")
    print(f"批大小: {args.batch}")
    print(f"图像尺寸: {args.imgsz}")
    print(f"设备: {args.device}")
    print(f"数据集配置: {data_yaml}")
    print("=" * 50)

    # 加载预训练模型
    model = YOLO(args.model)

    # 开始训练
    results = model.train(
        data=data_yaml,
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        device=args.device,
        workers=args.workers,
        project=str(Path(__file__).parent / "runs" / "detect"),
        name="cottonweed",
        # 训练增强策略
        hsv_h=0.015,        # 色调增强
        hsv_s=0.7,          # 饱和度增强
        hsv_v=0.4,          # 亮度增强
        degrees=10.0,        # 旋转角度
        translate=0.1,       # 平移
        scale=0.5,           # 缩放
        fliplr=0.5,          # 水平翻转
        flipud=0.2,          # 垂直翻转（农田拍摄角度多样）
        mosaic=1.0,          # Mosaic 增强
        mixup=0.1,           # MixUp 增强
        # 优化器配置
        optimizer="SGD",
        lr0=0.01,
        lrf=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        warmup_epochs=3.0,
        # 保存与显示
        save=True,
        save_period=20,       # 每 20 轮保存一次
        plots=True,           # 生成训练曲线图
        verbose=True,
    )

    print("\n" + "=" * 50)
    print("✅ 训练完成！")
    print(f"最优权重: runs/detect/cottonweed/weights/best.pt")
    print(f"最近权重: runs/detect/cottonweed/weights/last.pt")
    print("=" * 50)

    # 在测试集上验证
    print("\n📊 在测试集上评估...")
    model_best = YOLO(str(Path(__file__).parent / "runs" / "detect" / "cottonweed" / "weights" / "best.pt"))
    metrics = model_best.val(
        data=data_yaml,
        split="test",
        device=args.device,
    )
    print(f"\n测试集结果:")
    print(f"  mAP@0.5:      {metrics.box.map50:.4f}")
    print(f"  mAP@0.5:0.95: {metrics.box.map:.4f}")


if __name__ == "__main__":
    main()
