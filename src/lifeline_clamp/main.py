from __future__ import annotations

import shutil
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from string import Template
from typing import Iterable, List

import tkinter as tk
from tkinter import filedialog, messagebox

SVG_STORAGE_DIRNAME = "__DO_NOT_OPEN_svg"
TIMESTAMP_FORMAT = "%Y%m%d%H%M%S"
ENCODING = "utf-8"

HTML_TEMPLATE = Template(
    """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>$page_title</title>
  <style>
    :root { --top-height: 150px; }
    * { box-sizing: border-box; }
    html, body { height: 100%; margin: 0; }
    body { overflow: hidden; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
    #container { display: flex; flex-direction: column; height: 100vh; }
    #top { height: var(--top-height); overflow: auto; border-bottom: 1px solid #ccc; background: #fff; flex: none; }
    #splitter { height: 8px; cursor: row-resize; background: #e0e0e0; border-top: 1px solid #ccc; border-bottom: 1px solid #ccc; }
    #splitter.dragging { background: #c7d7ff; }
    #bottom { flex: 1; overflow: auto; background: #fff; }
    .svg-container { min-width: 20px; display: inline-block; }
    object { width: auto; height: auto; display: block; max-width: none; }
    body.dragging { user-select: none; }
  </style>
</head>
<body>
  <div id="container">
    <div id="top">
      <div class="svg-container">
        <object id="svgTop" data="$svg_rel_path" type="image/svg+xml"></object>
      </div>
    </div>
    <div id="splitter" role="separator" aria-orientation="horizontal" aria-label="Resize regions handle" tabindex="0"></div>
    <div id="bottom">
      <div class="svg-container">
        <object id="svgBottom" data="$svg_rel_path" type="image/svg+xml"></object>
      </div>
    </div>
  </div>
  <script>
    (function() {
      const root = document.documentElement;
      const container = document.getElementById('container');
      const topDiv = document.getElementById('top');
      const bottomDiv = document.getElementById('bottom');
      const splitter = document.getElementById('splitter');
      const minTop = 80;
      const minBottom = 80;

      bottomDiv.addEventListener('scroll', () => { topDiv.scrollLeft = bottomDiv.scrollLeft; });

      function setTopHeight(newHeight) {
        const containerRect = container.getBoundingClientRect();
        const containerHeight = containerRect.height;
        const clamped = Math.min(
          Math.max(newHeight, minTop),
          containerHeight - minBottom
        );
        root.style.setProperty('--top-height', clamped + 'px');
      }

      let isDragging = false;

      function startDrag(evt) {
        isDragging = true;
        document.body.classList.add('dragging');
        splitter.classList.add('dragging');
        if (evt.pointerId !== undefined) splitter.setPointerCapture(evt.pointerId);
      }

      function duringDrag(clientY) {
        const containerTop = container.getBoundingClientRect().top;
        setTopHeight(clientY - containerTop);
      }

      function endDrag(evt) {
        if (!isDragging) return;
        isDragging = false;
        document.body.classList.remove('dragging');
        splitter.classList.remove('dragging');
        if (evt && evt.pointerId !== undefined) splitter.releasePointerCapture(evt.pointerId);
      }

      splitter.addEventListener('pointerdown', (evt) => {
        evt.preventDefault();
        startDrag(evt);
      });

      window.addEventListener('pointermove', (evt) => {
        if (!isDragging) return;
        evt.preventDefault();
        duringDrag(evt.clientY);
      });

      window.addEventListener('pointerup', (evt) => {
        endDrag(evt);
      });

      window.addEventListener('pointercancel', endDrag);

      const topObj = document.getElementById('svgTop');
      const bottomObj = document.getElementById('svgBottom');

      function getIntrinsicSize(svg) {
        const viewBox = svg.viewBox && svg.viewBox.baseVal;
        if (viewBox && viewBox.width > 0 && viewBox.height > 0) {
          return { width: viewBox.width, height: viewBox.height };
        }
        const widthBase = svg.width && svg.width.baseVal;
        const heightBase = svg.height && svg.height.baseVal;
        if (widthBase && heightBase && widthBase.value > 0 && heightBase.value > 0) {
          return { width: widthBase.value, height: heightBase.value };
        }
        try {
          const bbox = svg.getBBox();
          if (bbox.width > 0 && bbox.height > 0) {
            return { width: bbox.width, height: bbox.height };
          }
        } catch (e) { /* ignore */ }
        return null;
      }

      function applyIntrinsicSize(obj) {
        try {
          const svgDoc = obj.contentDocument;
          if (!svgDoc) return;
          const svg = svgDoc.querySelector('svg');
          if (!svg) return;
          const intrinsic = getIntrinsicSize(svg);
          if (!intrinsic) return;
          obj.style.width = intrinsic.width ? intrinsic.width + 'px' : '';
          obj.style.height = intrinsic.height ? intrinsic.height + 'px' : '';
        } catch (e) { /* ignore */ }
      }

      [topObj, bottomObj].forEach((obj) => {
        obj.addEventListener('load', () => applyIntrinsicSize(obj));
      });
    })();
  </script>
</body>
</html>
"""
)


@dataclass
class HtmlArtifact:
    source_svg: Path
    stored_svg: Path
    html_file: Path


@dataclass
class ProcessSummary:
    output_dir: Path
    svg_storage_dir: Path
    artifacts: List[HtmlArtifact]


def render_html(svg_rel_path: str) -> str:
    page_title = Path(svg_rel_path).stem
    return HTML_TEMPLATE.substitute(svg_rel_path=svg_rel_path, page_title=page_title)


def ask_source_directory(root: tk.Tk) -> Path | None:
    selected = filedialog.askdirectory(
        title="SVGフォルダを選択",
        mustexist=True,
        initialdir=str(Path.cwd()),
    )
    if not selected:
        return None
    return Path(selected)


def find_svg_files(source_dir: Path) -> List[Path]:
    svg_files = [
        path
        for path in source_dir.rglob("*")
        if path.is_file() and path.suffix.lower() == ".svg"
    ]
    svg_files.sort()
    return svg_files


def ensure_unique_path(directory: Path, desired_name: str) -> Path:
    candidate = directory / desired_name
    if not candidate.exists():
        return candidate
    stem = Path(desired_name).stem
    suffix = Path(desired_name).suffix
    counter = 2
    while True:
        candidate = directory / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def create_output_directory(source_dir: Path) -> Path:
    timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
    base_name = f"{source_dir.name}_{timestamp}"
    output_dir = source_dir.parent / base_name
    suffix = 2
    while output_dir.exists():
        output_dir = source_dir.parent / f"{base_name}_{suffix}"
        suffix += 1
    output_dir.mkdir(parents=False)
    return output_dir


def copy_svgs_and_generate_htmls(
    svg_files: Iterable[Path], output_dir: Path
) -> List[HtmlArtifact]:
    svg_storage_dir = output_dir / SVG_STORAGE_DIRNAME
    svg_storage_dir.mkdir(parents=False, exist_ok=False)
    artifacts: List[HtmlArtifact] = []
    for svg in svg_files:
        copied_svg_path = ensure_unique_path(svg_storage_dir, svg.name)
        shutil.copy2(svg, copied_svg_path)

        html_filename = Path(svg.name).with_suffix(".html").name
        html_output_path = ensure_unique_path(output_dir, html_filename)
        svg_rel_path = f"{SVG_STORAGE_DIRNAME}/{copied_svg_path.name}"
        html_output_path.write_text(render_html(svg_rel_path), encoding=ENCODING)

        artifacts.append(
            HtmlArtifact(
                source_svg=svg,
                stored_svg=copied_svg_path,
                html_file=html_output_path,
            )
        )
    return artifacts


def process_directory(source_dir: Path) -> ProcessSummary:
    if not source_dir.exists() or not source_dir.is_dir():
        raise ValueError(f"ディレクトリが存在しません: {source_dir}")
    svg_files = find_svg_files(source_dir)
    if not svg_files:
        raise RuntimeError(f"SVGファイルが見つかりません: {source_dir}")

    output_dir = create_output_directory(source_dir)
    artifacts = copy_svgs_and_generate_htmls(svg_files, output_dir)
    return ProcessSummary(
        output_dir=output_dir,
        svg_storage_dir=output_dir / SVG_STORAGE_DIRNAME,
        artifacts=artifacts,
    )


def main() -> int:
    root = tk.Tk()
    root.withdraw()
    try:
        source_dir = ask_source_directory(root)
        if source_dir is None:
            print("ディレクトリ選択がキャンセルされました。")
            return 0
        summary = process_directory(source_dir)
    except Exception as exc:  # pylint: disable=broad-except
        messagebox.showerror("エラー", str(exc))
        print(f"エラー: {exc}", file=sys.stderr)
        return 1
    finally:
        root.destroy()

    message = (
        f"{len(summary.artifacts)} 件のSVGを処理しました。\n"
        f"出力ディレクトリ: {summary.output_dir}"
    )
    messagebox.showinfo("完了", message)
    print(message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
