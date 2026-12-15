"""
ContinuousMark Markdown Processing Engine
Supports GFM, Pygments Syntax Highlighting, GitHub Admonitions/Callouts,
LaTeX Math protection (KaTeX), Mermaid diagrams, and Task lists.
"""

import re
import html as html_lib
import markdown
from pygments.formatters import HtmlFormatter
from typing import Tuple, Dict

# Map themes to Pygments styles
THEME_PYGMENTS_MAP = {
    'github-light': 'friendly',
    'github-dark': 'github-dark',
    'notion': 'tango',
    'academic': 'default',
    'dracula': 'dracula',
    'nord': 'nord',
    'obsidian': 'one-dark',
    'tokyo-night': 'night-owl',
    'sunset-warm': 'gruvbox-light',
    'solarized-light': 'solarized-light',
    'solarized-dark': 'solarized-dark'
}

CALLOUT_ICONS = {
    'NOTE': '''<svg class="callout-icon" viewBox="0 0 16 16" width="16" height="16" fill="currentColor"><path d="M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm8-6.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM6.5 7.75A.75.75 0 0 1 7.25 7h1a.75.75 0 0 1 .75.75v2.75h.25a.75.75 0 0 1 0 1.5h-2.5a.75.75 0 0 1 0-1.5h.25v-2h-.25a.75.75 0 0 1-.75-.75ZM8 6a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z"></path></svg>''',
    'TIP': '''<svg class="callout-icon" viewBox="0 0 16 16" width="16" height="16" fill="currentColor"><path d="M8 1.5c-2.363 0-4 1.69-4 3.75 0 .984.424 1.625.984 2.304l.214.253c.223.264.47.556.673.848.284.411.537.896.621 1.49a.75.75 0 0 1-1.484.211c-.04-.282-.163-.547-.37-.847a8.456 8.456 0 0 0-.542-.68c-.62-.74-1.296-1.549-1.296-2.979C2.8 2.22 5.08 0 8 0s5.2 2.22 5.2 5.25c0 1.43-.676 2.239-1.296 2.979-.17.202-.35.419-.542.68-.207.3-.33.565-.37.847a.751.751 0 0 1-1.485-.211c.084-.594.337-1.079.621-1.49.204-.292.45-.584.673-.848.075-.088.147-.173.213-.253.561-.679.985-1.32.985-2.304 0-2.06-1.637-3.75-4-3.75ZM5.75 12h4.5a.75.75 0 0 1 0 1.5h-4.5a.75.75 0 0 1 0-1.5Zm1 3h2.5a.75.75 0 0 1 0 1.5h-2.5a.75.75 0 0 1 0-1.5Z"></path></svg>''',
    'IMPORTANT': '''<svg class="callout-icon" viewBox="0 0 16 16" width="16" height="16" fill="currentColor"><path d="M0 1.75C0 .784.784 0 1.75 0h12.5C15.216 0 16 .784 16 1.75v9.5A1.75 1.75 0 0 1 14.25 13H9.06l-2.573 2.573A1.458 1.458 0 0 1 4 14.543V13H1.75A1.75 1.75 0 0 1 0 11.25Zm1.75-.25a.25.25 0 0 0-.25.25v9.5c0 .138.112.25.25.25h2.5a.75.75 0 0 1 .75.75v2.19l2.72-2.72a.749.749 0 0 1 .53-.22h6.75a.25.25 0 0 0 .25-.25v-9.5a.25.25 0 0 0-.25-.25Zm7 2.25v2.5a.75.75 0 0 1-1.5 0v-2.5a.75.75 0 0 1 1.5 0ZM9 9a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z"></path></svg>''',
    'WARNING': '''<svg class="callout-icon" viewBox="0 0 16 16" width="16" height="16" fill="currentColor"><path d="M6.457 1.047c.659-1.234 2.427-1.234 3.086 0l6.082 11.378A1.75 1.75 0 0 1 14.082 15H1.918a1.75 1.75 0 0 1-1.543-2.575Zm1.763.707a.25.25 0 0 0-.44 0L1.698 13.132a.25.25 0 0 0 .22.368h12.164a.25.25 0 0 0 .22-.368Zm.53 3.996v2.5a.75.75 0 0 1-1.5 0v-2.5a.75.75 0 0 1 1.5 0ZM9 11a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z"></path></svg>''',
    'CAUTION': '''<svg class="callout-icon" viewBox="0 0 16 16" width="16" height="16" fill="currentColor"><path d="M4.47.047A.75.75 0 0 1 5 0h6a.75.75 0 0 1 .53.22l4.25 4.25c.141.14.22.331.22.53v6a.75.75 0 0 1-.22.53l-4.25 4.25A.75.75 0 0 1 11 16H5a.75.75 0 0 1-.53-.22L.22 11.53A.75.75 0 0 1 0 11V5a.75.75 0 0 1 .22-.53Zm.84 1.453L1.5 5.31v5.38l3.81 3.81h5.38l3.81-3.81V5.31L10.69 1.5ZM8 4a.75.75 0 0 1 .75.75v3.5a.75.75 0 0 1-1.5 0v-3.5A.75.75 0 0 1 8 4Zm0 8a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z"></path></svg>'''
}


class MarkdownEngine:
    def __init__(self):
        pass

    def _protect_code(self, text: str) -> Tuple[str, Dict[str, str]]:
        """Temporarily remove fenced code blocks and inline code spans so that
        math/callout transforms never touch their contents."""
        code_map = {}
        counter = 0

        def stash(value: str) -> str:
            nonlocal counter
            key = f"XXCODESTASH{counter}XX"
            counter += 1
            code_map[key] = value
            return key

        # Fenced code blocks (``` or ~~~), including their fences.
        text = re.sub(
            r'^([ \t]*)(`{3,}|~{3,})[^\n]*\n.*?^[ \t]*\2[ \t]*$',
            lambda m: stash(m.group(0)),
            text,
            flags=re.DOTALL | re.MULTILINE,
        )
        # Inline code spans (`code`, ``code``).
        text = re.sub(r'(`+)(?!`)(.+?)(?<!`)\1(?!`)', lambda m: stash(m.group(0)), text)
        return text, code_map

    @staticmethod
    def _restore_stash(text: str, stash_map: Dict[str, str]) -> str:
        for key, value in stash_map.items():
            text = text.replace(key, value)
        return text

    def _protect_math(self, text: str) -> Tuple[str, Dict[str, str]]:
        """Protect LaTeX math formulas from markdown formatting parser."""
        math_map = {}
        counter = 0

        # Protect Display Math: $$ ... $$
        def replace_block_math(match):
            nonlocal counter
            key = f"XXMATHBLOCK{counter}XX"
            counter += 1
            formula = html_lib.escape(match.group(1).strip(), quote=False)
            math_map[key] = f'<div class="katex-display-math">$${formula}$$</div>'
            return f"\n\n{key}\n\n"

        text = re.sub(r'(?<!\\)\$\$(.+?)\$\$', replace_block_math, text, flags=re.DOTALL)

        # Protect Inline Math: $...$ (pandoc rules) - the opening $ must be followed by a
        # non-space, the closing $ must be preceded by a non-space and must not be followed
        # by a digit. This keeps prices such as "$5 and $10" as plain text.
        def replace_inline_math(match):
            nonlocal counter
            key = f"XXMATHINLINE{counter}XX"
            counter += 1
            formula = html_lib.escape(match.group(1), quote=False)
            math_map[key] = f'<span class="katex-inline-math">${formula}$</span>'
            return key

        text = re.sub(
            r'(?<![\\$])\$(?![\s$])([^\n$]*?[^\s\\$])\$(?![$\d])',
            replace_inline_math,
            text,
        )

        return text, math_map

    def _protect_mermaid(self, text: str) -> Tuple[str, Dict[str, str]]:
        """Extract mermaid code blocks to preserve them for Mermaid.js rendering."""
        mermaid_map = {}
        counter = 0

        def replace_mermaid(match):
            nonlocal counter
            key = f"XXMERMAIDBLOCK{counter}XX"
            counter += 1
            diagram_code = match.group(1).strip()
            safe_code = (diagram_code
                         .replace('&', '&amp;')
                         .replace('<', '&lt;')
                         .replace('>', '&gt;'))
            mermaid_map[key] = f'<div class="mermaid-container"><pre class="mermaid">{safe_code}</pre></div>'
            return f"\n\n{key}\n\n"

        text = re.sub(r'```(?:mermaid)\s*\n(.*?)\n```', replace_mermaid, text, flags=re.DOTALL | re.IGNORECASE)
        return text, mermaid_map

    def _transform_github_admonitions(self, text: str) -> str:
        """Transform GitHub style blockquotes (> [!NOTE]) into styled callout blocks."""
        pattern = r'(?:^> *\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*\n)((?:^>.*$\n?)+)'

        def replace_admonition(match):
            admon_type = match.group(1).upper()
            content_lines = match.group(2).splitlines()
            cleaned_lines = []
            for line in content_lines:
                cleaned_line = re.sub(r'^>\s?', '', line)
                cleaned_lines.append(cleaned_line)
            inner_md = "\n".join(cleaned_lines).strip()
            icon_svg = CALLOUT_ICONS.get(admon_type, '')
            return f'''<div class="callout callout-{admon_type.lower()}" markdown="1">
  <div class="callout-title" markdown="0">
    {icon_svg}
    <span>{admon_type.capitalize()}</span>
  </div>
  <div class="callout-body" markdown="1">

{inner_md}

  </div>
</div>\n'''

        return re.sub(pattern, replace_admonition, text, flags=re.MULTILINE)

    def _transform_task_lists(self, html: str) -> str:
        """Style task lists [ ] and [x] into clean checkboxes."""
        # Unchecked
        html = re.sub(
            r'<li>\s*\[ \]\s*',
            r'<li class="task-list-item"><input type="checkbox" class="task-checkbox" disabled> ',
            html
        )
        # Checked
        html = re.sub(
            r'<li>\s*\[[xX]\]\s*',
            r'<li class="task-list-item"><input type="checkbox" class="task-checkbox" checked disabled> ',
            html
        )
        return html

    def get_pygments_css(self, theme: str = 'github-light') -> str:
        """Generate Pygments CSS definition for a given theme."""
        style_name = THEME_PYGMENTS_MAP.get(theme, 'friendly')
        formatter = HtmlFormatter(style=style_name)
        return formatter.get_style_defs('.codehilite')

    def render_to_html(self, markdown_text: str, theme: str = 'github-light', show_line_numbers: bool = False) -> str:
        """Convert markdown text to styled HTML content with code highlighting, callouts, and math."""
        # 1. Protect Mermaid diagrams
        text, mermaid_map = self._protect_mermaid(markdown_text)

        # 2. Protect LaTeX Math (code blocks/spans are stashed so their `$` stay literal)
        text, code_map = self._protect_code(text)
        text, math_map = self._protect_math(text)

        # 3. Transform GitHub callouts, then put the code back for Markdown to render
        text = self._transform_github_admonitions(text)
        text = self._restore_stash(text, code_map)

        # 4. Configure Python-Markdown extensions
        extensions = [
            'markdown.extensions.tables',
            'markdown.extensions.fenced_code',
            'markdown.extensions.codehilite',
            'markdown.extensions.footnotes',
            'markdown.extensions.toc',
            'markdown.extensions.sane_lists',
            'markdown.extensions.def_list',
            'markdown.extensions.attr_list',
            'markdown.extensions.md_in_html'
        ]

        extension_configs = {
            'markdown.extensions.codehilite': {
                'linenums': show_line_numbers,
                'guess_lang': True,
                'css_class': 'codehilite',
                'use_pygments': True
            },
            'markdown.extensions.toc': {
                'permalink': False
            }
        }

        md = markdown.Markdown(extensions=extensions, extension_configs=extension_configs)
        html = md.convert(text)

        # 5. Restore Mermaid diagrams
        for key, value in mermaid_map.items():
            html = html.replace(f"<p>{key}</p>", value).replace(key, value)

        # 6. Restore Math formulas
        for key, value in math_map.items():
            html = html.replace(f"<p>{key}</p>", value).replace(key, value)

        # 7. Style Task lists
        html = self._transform_task_lists(html)

        return html
