"""File conversion utilities.

Converts document files (PDF, PPT, Excel, Word) to Markdown using markitdown.
No FastAPI or HTTP dependencies — pure utility functions.
"""

import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
CONVERTIBLE_EXTENSIONS = {
    ".pdf",
    ".ppt",
    ".pptx",
    ".xls",
    ".xlsx",
    ".doc",
    ".docx",
}


def convert_file_to_markdown(file_path: Path, output_path: Path) -> None:
    """Convert a file to markdown using markitdown.

    Args:
        file_path: Path to the file to convert.
        output_path: Path to the output markdown file.

    Returns:
        Path to the markdown file if conversion was successful, None otherwise.
    """
    try:
        from markitdown import MarkItDown

        md = MarkItDown()
        result = md.convert(str(file_path))

        output_path.write_text(result.text_content, encoding="utf-8")

        print(f"Converted {file_path.name} -> {output_path.name}")
    except Exception as e:
        print(f"Failed to convert {file_path.name}: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="将PDF/PPT/Excel/Word等文档文件转换为Markdown格式",
    )
    parser.add_argument(
        "input_path",
        type=Path,
        help="要转换的文档文件路径，或包含文档文件的文件夹路径",
    )
    parser.add_argument(
        "output_path",
        type=Path,
        help="输出Markdown文件路径（单文件）或输出文件夹路径（文件夹）",
    )
    args = parser.parse_args()

    if not args.input_path.exists():
        parser.error(f"输入路径不存在: {args.input_path}")

    if args.input_path.is_file():
        if not args.output_path.name.endswith(".md"):
            parser.error("输出文件必须以 .md 结尾")
        convert_file_to_markdown(args.input_path, args.output_path)
    else:
        if args.output_path.exists() and not args.output_path.is_dir():
            parser.error(f"输出路径必须是文件夹: {args.output_path}")
        args.output_path.mkdir(parents=True, exist_ok=True)

        need_convert_files = []
        for ext in CONVERTIBLE_EXTENSIONS:
            need_convert_files.extend(args.input_path.glob(f"*{ext}"))

        if not need_convert_files:
            parser.error(f"文件夹 {args.input_path} 中未找到可转换的文件")

        for file_path in sorted(need_convert_files):
            md_path = args.output_path / f"{file_path.stem}.md"
            convert_file_to_markdown(file_path, md_path)


if __name__ == "__main__":
    main()
