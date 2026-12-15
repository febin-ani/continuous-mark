"""
ContinuousMark CLI
Command-line tool to convert markdown notes into zero-break continuous PDFs.
"""

import os
import sys
import time
import argparse

from converter import ContinuousPDFConverter, THEME_STYLES


def convert_single_file(
    converter: ContinuousPDFConverter,
    input_path: str,
    output_path: str,
    theme: str,
    width_px: int,
    padding_px: int,
    show_header: bool,
    show_footer: bool,
    show_line_numbers: bool
):
    start_time = time.time()
    with open(input_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    base_name = os.path.splitext(os.path.basename(input_path))[0]
    title = base_name.replace("_", " ").title()

    pdf_bytes, height = converter.convert_markdown_to_pdf(
        markdown_text=md_text,
        output_pdf_path=output_path,
        title=title,
        theme=theme,
        width_px=width_px,
        padding_px=padding_px,
        show_header=show_header,
        show_footer=show_footer,
        show_line_numbers=show_line_numbers
    )

    elapsed = time.time() - start_time
    file_size_kb = len(pdf_bytes) / 1024.0
    print(f"  [OK] {os.path.basename(input_path)} -> {output_path}")
    print(f"       Height: {height:,} px | Size: {file_size_kb:.1f} KB | Time: {elapsed:.2f}s | Pages: 1 (Continuous)")


def main():
    parser = argparse.ArgumentParser(
        description="ContinuousMark: Convert Markdown notes into continuous single-page PDFs without page breaks."
    )
    parser.add_argument("input", help="Path to markdown file or directory containing markdown files")
    parser.add_argument("-o", "--output", help="Output PDF file path or output directory for batch processing")
    parser.add_argument("-t", "--theme", default="github-light", choices=list(THEME_STYLES.keys()),
                        help="Visual styling theme (default: github-light)")
    parser.add_argument("-w", "--width", type=int, default=850, help="Document width in pixels (default: 850)")
    parser.add_argument("-p", "--padding", type=int, default=40, help="Document padding in pixels (default: 40)")
    parser.add_argument("--header", action="store_true", help="Include document title header")
    parser.add_argument("--footer", action="store_true", help="Include generation timestamp footer")
    parser.add_argument("--line-numbers", action="store_true", help="Include line numbers in code blocks")
    parser.add_argument("--watch", action="store_true", help="Watch file for changes and auto-regenerate PDF")

    args = parser.parse_args()

    if not 200 <= args.width <= 4000:
        parser.error("--width must be between 200 and 4000 pixels")
    if not 0 <= args.padding <= 400:
        parser.error("--padding must be between 0 and 400 pixels")

    input_path = os.path.abspath(args.input)
    if not os.path.exists(input_path):
        print(f"Error: Input path '{input_path}' does not exist.", file=sys.stderr)
        sys.exit(1)

    print("==================================================")
    print(" ContinuousMark — Zero-Break Continuous PDF Studio")
    print("==================================================")
    print(f"Theme: {args.theme} | Width: {args.width}px | Padding: {args.padding}px\n")

    converter = ContinuousPDFConverter()

    if os.path.isfile(input_path):
        output_path = args.output
        if not output_path:
            base_dir = os.path.dirname(input_path)
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(base_dir, f"{base_name}_continuous.pdf")

        if args.watch:
            print(f"Watching '{input_path}' for changes... (Press Ctrl+C to stop)")
            last_mtime = 0
            while True:
                try:
                    mtime = os.path.getmtime(input_path)
                    if mtime != last_mtime:
                        last_mtime = mtime
                        print(f"[{time.strftime('%H:%M:%S')}] Change detected. Rebuilding PDF...")
                        try:
                            convert_single_file(
                                converter, input_path, output_path,
                                args.theme, args.width, args.padding,
                                args.header, args.footer, args.line_numbers
                            )
                        except Exception as exc:
                            print(f"  [ERROR] {exc}", file=sys.stderr)
                    time.sleep(1.0)
                except KeyboardInterrupt:
                    print("\nStopped watching.")
                    break
        else:
            convert_single_file(
                converter, input_path, output_path,
                args.theme, args.width, args.padding,
                args.header, args.footer, args.line_numbers
            )

    elif os.path.isdir(input_path):
        out_dir = args.output or os.path.join(input_path, "continuous_pdfs")
        os.makedirs(out_dir, exist_ok=True)
        md_files = sorted(
            f for f in os.listdir(input_path)
            if f.lower().endswith((".md", ".markdown", ".txt"))
            and os.path.isfile(os.path.join(input_path, f))
        )

        if not md_files:
            print(f"No markdown files found in directory '{input_path}'.")
            sys.exit(0)

        print(f"Found {len(md_files)} markdown files in '{input_path}'. Processing batch...\n")
        total_start = time.time()
        for f in md_files:
            in_file = os.path.join(input_path, f)
            base = os.path.splitext(f)[0]
            out_file = os.path.join(out_dir, f"{base}_continuous.pdf")
            convert_single_file(
                converter, in_file, out_file,
                args.theme, args.width, args.padding,
                args.header, args.footer, args.line_numbers
            )
        print(f"\nAll {len(md_files)} files converted successfully in {time.time() - total_start:.2f}s!")
        print(f"Saved to: {out_dir}")


if __name__ == "__main__":
    main()
