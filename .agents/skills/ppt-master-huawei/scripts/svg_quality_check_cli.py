"""
SVG 质量检测服务 - 借鉴 ppt-master 的质量检测机制
检查 SVG 是否符合 PPT 导出规范
"""

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

@dataclass
class SVGCheckResult:
    """SVG 检查结果"""
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    passed: bool = True


class SVGQualityError(Exception):
    """SVG 质量检测异常"""
    pass


class SVGQualityChecker:
    """SVG 质量检测器"""
    
    PPT_SAFE_FONTS = {
        'microsoft yahei', 'simhei', 'simsun', 'kaiti', 'fangsong',
        'pingfang sc', 'heiti sc', 'songti sc', 'stsong',
        'arial', 'arial black', 'calibri', 'segoe ui', 'verdana',
        'helvetica', 'helvetica neue', 'tahoma', 'trebuchet ms',
        'times new roman', 'times', 'georgia', 'cambria', 'palatino',
        'consolas', 'courier new', 'menlo', 'monaco',
        'impact', '微软雅黑'
    }
    
    FORBIDDEN_ELEMENTS = [
        'mask', 'style', 'foreignobject', 'symbol',
        'textpath', 'animate', 'set', 'script', 'iframe'
    ]
    
    FORBIDDEN_ATTR_PATTERNS = [
        (r'\bclass\s*=', 'class attribute'),
        (r'\bon\w+\s*=', 'event attribute'),
        (r'rgba\s*\(', 'rgba() color'),
        (r'<g[^>]*\sopacity\s*=', 'group opacity'),
        (r'<image[^>]*\sopacity\s*=', 'image opacity'),
    ]

    IMG_PATTERN = re.compile(r'<image\b([^>]*)/?>', re.IGNORECASE)

    def __init__(self):
        self.results = []
        self.summary = {
            'total': 0,
            'passed': 0,
            'warnings': 0,
            'errors': 0
        }

    def check_svg(self, svg_content: str) -> SVGCheckResult:
        """检查单个 SVG 文件"""
        result = SVGCheckResult()

        try:
            self._check_xml_well_formed(svg_content, result)
            self._check_viewbox(svg_content, result)
            self._check_forbidden_elements(svg_content, result)
            self._check_fonts(svg_content, result)
        except Exception as e:
            result.errors.append(f"Failed to read file: {e}")
            result.passed = False
        
        if result.errors:
            result.passed = False
        
        # 更新统计
        self.summary['total'] += 1
        if result.passed:
            if result.warnings:
                self.summary['warnings'] += 1
            else:
                self.summary['passed'] += 1
        else:
            self.summary['errors'] += 1
        
        return result

    def _check_xml_well_formed(self, content: str, result: SVGCheckResult):
        """检查 XML 格式正确性"""
        try:
            ET.fromstring(content)
        except ET.ParseError as e:
            result.errors.append(f"Invalid XML: {e}")
    
    def _check_viewbox(self, content: str, result: SVGCheckResult):
        """检查 viewBox 属性"""
        viewbox_match = re.search(r'viewBox="([^"]+)"', content)
        
        if not viewbox_match:
            result.errors.append('Missing viewBox attribute')
            return
        
        viewbox = viewbox_match.group(1)
        if not re.match(r'0 0 \d+ \d+', viewbox):
            result.warnings.append(f'Unusual viewBox format: {viewbox}')
    
    def _check_forbidden_elements(self, content: str, result: SVGCheckResult):
        """检查禁止的元素"""
        content_lower = content.lower()
        
        for element in self.FORBIDDEN_ELEMENTS:
            if f'<{element}' in content_lower:
                result.errors.append(
                    f'Detected forbidden <{element}> element'
                )
        
        for pattern, description in self.FORBIDDEN_ATTR_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                result.errors.append(f'Detected forbidden {description}')
    
    def _check_fonts(self, content: str, result: SVGCheckResult):
        """检查字体安全性"""
        font_matches = re.findall(
            r'font-family[:\s]*["\']([^"\']+)["\']', content, re.IGNORECASE
        )
        
        for font_family in font_matches:
            parts = [p.strip() for p in font_family.split(',')]
            parts = [p.lower() for p in parts]
            safe_generic_families = (
                'sans-serif',
                'serif',
                'monospace',
                'cursive',
                'fantasy',
                'system-ui'
            )
            parts = [p for p in parts if p]
            parts = [p for p in parts if p not in safe_generic_families]
            if not parts:
                continue
            tail = parts[-1]
            if tail not in self.PPT_SAFE_FONTS:
                result.warnings.append(
                    f'Font stack does not end on PPT-safe family: {font_family}'
                )
                break

    def check_single_svg_file(self, file_path: str) -> str:
        """检查单个 SVG 文件并返回格式化结果

        Args:
            file_path: SVG 文件路径

        Returns:
            格式化的检查结果字符串
        """
        path = Path(file_path)
        if not path.exists():
            return f"[ERROR] File not found: {file_path}"
        if not path.is_file():
            return f"[ERROR] Not a file: {file_path}"

        try:
            svg_content = path.read_text(encoding="utf-8")
        except Exception as e:
            return f"[ERROR] Failed to read file: {e}"

        result = self.check_svg(svg_content)
        return self._format_result(path.name, result)

    def _format_result(self, filename: str, result: SVGCheckResult) -> str:
        """将检查结果格式化为字符串"""
        lines = []
        lines.append(f"{'=' * 60}")
        lines.append(f"[CHECK] {filename}")
        lines.append(f"{'=' * 60}")

        if result.passed and not result.warnings:
            lines.append("[PASS] SVG is valid")
        else:
            if result.errors:
                lines.append(f"[FAIL] {len(result.errors)} error(s):")
                for err in result.errors:
                    lines.append(f"  - {err}")
            if result.warnings:
                lines.append(f"[WARN] {len(result.warnings)} warning(s):")
                for warn in result.warnings:
                    lines.append(f"  - {warn}")

        return "\n".join(lines)

    def get_summary(self):
        """打印检查摘要"""
        lines = []
        lines.append("=" * 60)
        lines.append("[SUMMARY] SVG Quality Check Summary")
        lines.append("=" * 60)
        lines.append(f"Total files: {self.summary['total']}")
        lines.append(f"  Passed: {self.summary['passed']}")
        lines.append(f"  Warnings: {self.summary['warnings']}")
        lines.append(f"  Errors: {self.summary['errors']}")
        return "\n".join(lines)


def main():
    """CLI 入口"""
    import argparse

    parser = argparse.ArgumentParser(
        description="检查 SVG 文件是否符合 PPT 导出规范",
    )
    parser.add_argument(
        "svg_file",
        type=str,
        help="SVG 文件路径",
    )
    args = parser.parse_args()

    checker = SVGQualityChecker()
    result = checker.check_single_svg_file(args.svg_file)
    print(result)


if __name__ == "__main__":
    main()
