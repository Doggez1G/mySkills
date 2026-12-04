import argparse
import base64
import re
import sys
from pathlib import Path
from svg_to_pptx import create_pptx_with_native_svg

sys.path.insert(0, str(Path(__file__).resolve().parent))


def natural_sort_key(path: Path):
    """自然排序键：page1, page2, page10 -> page1, page2, page10"""
    parts = re.split(r'(\d+)', path.name)
    return tuple(int(p) if p.isdigit() else p for p in parts)


pictures_dir = Path(__file__).parent.parent / 'assets' / 'pictures'
pictures = ["background.png", "logo.png"]


def replace_pictures(svg_code: str):
    if not svg_code:
        return svg_code
    for relative_path in pictures:
        if relative_path in svg_code:
            full_path = pictures_dir / relative_path
            if full_path.exists() and full_path.is_file():
                try:
                    with open(full_path, 'rb') as img_file:
                        img_data = img_file.read()
                        b64_str = base64.b64encode(img_data).decode('utf-8')
                    data_uri = f"data:image/png;base64,{b64_str}"
                    svg_code = svg_code.replace(relative_path, data_uri)
                except Exception as e:
                    print(f"处理图片 {relative_path} 失败: {e}")
            else:
                print(f"警告: 文件不存在 {full_path}")
    return svg_code



def main():
    parser = argparse.ArgumentParser(
        description="将SVG文件夹中的所有SVG文件批量转换为PPTX演示文稿",
    )
    parser.add_argument(
        "svg_dir",
        type=Path,
        help="包含SVG文件的文件夹路径",
    )
    parser.add_argument(
        "output",
        type=Path,
        help="输出PPTX文件路径（必须以.pptx结尾）",
    )
    args = parser.parse_args()

    if not args.output.name.endswith(".pptx"):
        parser.error("输出文件必须以 .pptx 结尾")

    if not args.svg_dir.is_dir():
        parser.error(f"SVG文件夹不存在: {args.svg_dir}")

    svg_files = sorted(args.svg_dir.glob("*.svg"), key=natural_sort_key)
    if not svg_files:
        parser.error(f"文件夹 {args.svg_dir} 中未找到SVG文件")

    for svg_file in svg_files:
        try:
            # 读取原始 SVG 内容
            original_code = svg_file.read_text(encoding='utf-8')
            new_code = replace_pictures(original_code)
            svg_file.write_text(new_code, encoding='utf-8')
        except Exception as e:
            print(f"处理文件 {svg_file.name} 时出错: {e}")

    create_pptx_with_native_svg(
        svg_files=svg_files,
        output_path=args.output,
        use_compat_mode=False,
        use_native_shapes=True,
        verbose=True,
    )


if __name__ == "__main__":
    main()