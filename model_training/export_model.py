"""
模型导出脚本
将训练好的 best.pt 复制到后端 weights 目录，并输出 API 注册命令。

使用方法:
  python export_model.py
  python export_model.py --weights runs/detect/cottonweed/weights/best.pt --name cottonweed_yolov8n_v1
"""
import argparse
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="导出模型到后端")
    parser.add_argument("--weights", type=str,
                        default=str(Path(__file__).parent / "runs" / "detect" / "cottonweed" / "weights" / "best.pt"),
                        help="训练好的权重文件路径")
    parser.add_argument("--name", type=str, default="cottonweed_yolov8n_v1",
                        help="模型名称")
    args = parser.parse_args()

    src = Path(args.weights)
    if not src.exists():
        print(f"❌ 权重文件不存在: {src}")
        return

    # 后端权重目录
    backend_weights = Path(__file__).parent.parent / "backend" / "weights"
    backend_weights.mkdir(parents=True, exist_ok=True)

    dest = backend_weights / f"{args.name}.pt"
    shutil.copy2(src, dest)
    print(f"✅ 模型已导出到: {dest}")
    print(f"   文件大小: {dest.stat().st_size / 1024 / 1024:.1f} MB")

    print(f"\n📋 接下来请在系统中注册模型:")
    print(f"   1. 启动后端服务")
    print(f"   2. 使用管理员账号登录")
    print(f"   3. 通过「模型管理」页面上传，或调用 API:")
    print(f"      POST /api/v1/models/upload")
    print(f"      Body: name={args.name}, weight_path=weights/{args.name}.pt")
    print(f"   4. 激活模型: PUT /api/v1/models/{{id}}/activate")


if __name__ == "__main__":
    main()
