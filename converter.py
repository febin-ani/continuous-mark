"""
ContinuousMark PDF Engine
Uses Headless Chrome DevTools Protocol (CDP) to measure exact content height
and generate a continuous single-page PDF without page breaks.
"""

import os
import re
import sys
import json
import time
import shutil
import base64
import asyncio
import tempfile
import datetime
import subprocess
import html as html_lib
import urllib.request
from typing import Optional, Dict, Any, Tuple
import websockets

from markdown_engine import MarkdownEngine

# List of typical Chrome/Edge/Brave browser locations on Windows
COMMON_BROWSER_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
    r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"),
    os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe"),
    os.path.expandvars(r"%LOCALAPPDATA%\Chromium\Application\chrome.exe"),
]

THEME_STYLES = {
    'github-light': """
      --page-bg: #f6f8fa;
      --container-bg: #ffffff;
      --text-color: #1f2328;
      --heading-color: #1f2328;
      --muted-color: #656d76;
      --border-color: #d0d7de;
      --outer-border: #d0d7de;
      --accent-color: #0969da;
      --link-color: #0969da;
      --code-bg: #f6f8fa;
      --inline-code-bg: #eff1f3;
      --inline-code-color: #1f2328;
      --quote-bg: #f6f8fa;
      --table-th-bg: #f6f8fa;
      --table-zebra-bg: #fbfcfd;
      --callout-bg: #f6f8fa;
      --callout-note-bg: rgba(9, 105, 218, 0.08);
      --callout-tip-bg: rgba(26, 127, 55, 0.08);
      --callout-important-bg: rgba(130, 80, 223, 0.08);
      --callout-warning-bg: rgba(154, 103, 0, 0.08);
      --callout-caution-bg: rgba(209, 36, 47, 0.08);
      --callout-note-text: #1f2328;
      --callout-tip-text: #1f2328;
      --callout-important-text: #1f2328;
      --callout-warning-text: #1f2328;
      --callout-caution-text: #1f2328;
      --font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    """,
    'github-dark': """
      --page-bg: #010409;
      --container-bg: #0d1117;
      --text-color: #e6edf3;
      --heading-color: #ffffff;
      --muted-color: #8b949e;
      --border-color: #30363d;
      --outer-border: #30363d;
      --accent-color: #2f81f7;
      --link-color: #58a6ff;
      --code-bg: #161b22;
      --inline-code-bg: #1f242c;
      --inline-code-color: #e6edf3;
      --quote-bg: #161b22;
      --table-th-bg: #161b22;
      --table-zebra-bg: #12161d;
      --callout-bg: #161b22;
      --callout-note-bg: rgba(47, 129, 247, 0.15);
      --callout-tip-bg: rgba(46, 160, 67, 0.15);
      --callout-important-bg: rgba(163, 113, 247, 0.15);
      --callout-warning-bg: rgba(187, 128, 9, 0.15);
      --callout-caution-bg: rgba(248, 81, 73, 0.15);
      --callout-note-text: #e6edf3;
      --callout-tip-text: #e6edf3;
      --callout-important-text: #e6edf3;
      --callout-warning-text: #e6edf3;
      --callout-caution-text: #e6edf3;
      --font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    """,
    'notion': """
      --page-bg: #f7f6f3;
      --container-bg: #ffffff;
      --text-color: #37352f;
      --heading-color: #2f2d28;
      --muted-color: #787774;
      --border-color: #e9e9e7;
      --outer-border: #e9e9e7;
      --accent-color: #2383e2;
      --link-color: #2383e2;
      --code-bg: #f7f6f3;
      --inline-code-bg: #f1f1ef;
      --inline-code-color: #eb5757;
      --quote-bg: #fbfbfa;
      --table-th-bg: #f7f6f3;
      --table-zebra-bg: #fafafa;
      --callout-bg: #f7f6f3;
      --callout-note-bg: rgba(35, 131, 226, 0.08);
      --callout-tip-bg: rgba(15, 123, 108, 0.08);
      --callout-important-bg: rgba(157, 104, 211, 0.08);
      --callout-warning-bg: rgba(203, 145, 47, 0.08);
      --callout-caution-bg: rgba(224, 62, 62, 0.08);
      --callout-note-text: #37352f;
      --callout-tip-text: #37352f;
      --callout-important-text: #37352f;
      --callout-warning-text: #37352f;
      --callout-caution-text: #37352f;
      --font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    """,
    'academic': """
      --page-bg: #fafafa;
      --container-bg: #ffffff;
      --text-color: #1a1a1a;
      --heading-color: #000000;
      --muted-color: #555555;
      --border-color: #cccccc;
      --outer-border: #dddddd;
      --accent-color: #8b0000;
      --link-color: #002147;
      --code-bg: #f5f5f5;
      --inline-code-bg: #f0f0f0;
      --inline-code-color: #1a1a1a;
      --quote-bg: #fcfcfc;
      --table-th-bg: #f0f0f0;
      --table-zebra-bg: #ffffff;
      --callout-bg: #f9f9f9;
      --callout-note-bg: rgba(0, 33, 71, 0.06);
      --callout-tip-bg: rgba(46, 139, 87, 0.06);
      --callout-important-bg: rgba(139, 0, 0, 0.06);
      --callout-warning-bg: rgba(184, 134, 11, 0.06);
      --callout-caution-bg: rgba(178, 34, 34, 0.06);
      --callout-note-text: #1a1a1a;
      --callout-tip-text: #1a1a1a;
      --callout-important-text: #1a1a1a;
      --callout-warning-text: #1a1a1a;
      --callout-caution-text: #1a1a1a;
      --font-family: 'Merriweather', 'Georgia', 'Cambria', serif;
    """,
    'dracula': """
      --page-bg: #1e1f29;
      --container-bg: #282a36;
      --text-color: #f8f8f2;
      --heading-color: #50fa7b;
      --muted-color: #6272a4;
      --border-color: #44475a;
      --outer-border: #44475a;
      --accent-color: #bd93f9;
      --link-color: #8be9fd;
      --code-bg: #1e1f29;
      --inline-code-bg: #343746;
      --inline-code-color: #ff79c6;
      --quote-bg: #1e1f29;
      --table-th-bg: #343746;
      --table-zebra-bg: #21222c;
      --callout-bg: #1e1f29;
      --callout-note-bg: rgba(139, 233, 253, 0.15);
      --callout-tip-bg: rgba(80, 250, 123, 0.15);
      --callout-important-bg: rgba(189, 147, 249, 0.15);
      --callout-warning-bg: rgba(241, 250, 140, 0.15);
      --callout-caution-bg: rgba(255, 85, 85, 0.15);
      --callout-note-text: #f8f8f2;
      --callout-tip-text: #f8f8f2;
      --callout-important-text: #f8f8f2;
      --callout-warning-text: #f8f8f2;
      --callout-caution-text: #f8f8f2;
      --font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    """,
    'nord': """
      --page-bg: #242933;
      --container-bg: #2e3440;
      --text-color: #eceff4;
      --heading-color: #88c0d0;
      --muted-color: #7b88a1;
      --border-color: #434c5e;
      --outer-border: #434c5e;
      --accent-color: #88c0d0;
      --link-color: #81a1c1;
      --code-bg: #3b4252;
      --inline-code-bg: #434c5e;
      --inline-code-color: #ebcb8b;
      --quote-bg: #3b4252;
      --table-th-bg: #3b4252;
      --table-zebra-bg: #2b303c;
      --callout-bg: #3b4252;
      --callout-note-bg: rgba(136, 192, 208, 0.15);
      --callout-tip-bg: rgba(163, 190, 140, 0.15);
      --callout-important-bg: rgba(180, 142, 173, 0.15);
      --callout-warning-bg: rgba(235, 203, 139, 0.15);
      --callout-caution-bg: rgba(191, 97, 106, 0.15);
      --callout-note-text: #eceff4;
      --callout-tip-text: #eceff4;
      --callout-important-text: #eceff4;
      --callout-warning-text: #eceff4;
      --callout-caution-text: #eceff4;
      --font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    """,
    'obsidian': """
      --page-bg: #141418;
      --container-bg: #1e1e24;
      --text-color: #dcddde;
      --heading-color: #ffffff;
      --muted-color: #888899;
      --border-color: #33333f;
      --outer-border: #33333f;
      --accent-color: #7b68ee;
      --link-color: #9d8df1;
      --code-bg: #16161b;
      --inline-code-bg: #25252f;
      --inline-code-color: #e2b714;
      --quote-bg: #18181f;
      --table-th-bg: #25252f;
      --table-zebra-bg: #191920;
      --callout-bg: #16161b;
      --callout-note-bg: rgba(123, 104, 238, 0.15);
      --callout-tip-bg: rgba(72, 187, 120, 0.15);
      --callout-important-bg: rgba(159, 122, 234, 0.15);
      --callout-warning-bg: rgba(237, 137, 54, 0.15);
      --callout-caution-bg: rgba(245, 101, 101, 0.15);
      --callout-note-text: #dcddde;
      --callout-tip-text: #dcddde;
      --callout-important-text: #dcddde;
      --callout-warning-text: #dcddde;
      --callout-caution-text: #dcddde;
      --font-family: 'Inter', sans-serif;
    """,
    'tokyo-night': """
      --page-bg: #16161e;
      --container-bg: #1a1b26;
      --text-color: #c0caf5;
      --heading-color: #7aa2f7;
      --muted-color: #565f89;
      --border-color: #292e42;
      --outer-border: #292e42;
      --accent-color: #bb9af7;
      --link-color: #7dcfff;
      --code-bg: #13141c;
      --inline-code-bg: #24283b;
      --inline-code-color: #e0af68;
      --quote-bg: #1f2335;
      --table-th-bg: #24283b;
      --table-zebra-bg: #161620;
      --callout-bg: #1f2335;
      --callout-note-bg: rgba(122, 162, 247, 0.15);
      --callout-tip-bg: rgba(158, 206, 106, 0.15);
      --callout-important-bg: rgba(187, 154, 247, 0.15);
      --callout-warning-bg: rgba(224, 175, 104, 0.15);
      --callout-caution-bg: rgba(247, 118, 142, 0.15);
      --callout-note-text: #c0caf5;
      --callout-tip-text: #c0caf5;
      --callout-important-text: #c0caf5;
      --callout-warning-text: #c0caf5;
      --callout-caution-text: #c0caf5;
      --font-family: 'Inter', sans-serif;
    """,
    'sunset-warm': """
      --page-bg: #f5ede0;
      --container-bg: #fbf7ee;
      --text-color: #2c2825;
      --heading-color: #8c3b1e;
      --muted-color: #7a726b;
      --border-color: #e2d7c5;
      --outer-border: #e2d7c5;
      --accent-color: #c85a32;
      --link-color: #c85a32;
      --code-bg: #f0e6d6;
      --inline-code-bg: #ede1ce;
      --inline-code-color: #a43a14;
      --quote-bg: #f4ecdf;
      --table-th-bg: #ede2d1;
      --table-zebra-bg: #f7f1e6;
      --callout-bg: #f4ecdf;
      --callout-note-bg: rgba(200, 90, 50, 0.08);
      --callout-tip-bg: rgba(46, 139, 87, 0.08);
      --callout-important-bg: rgba(140, 59, 30, 0.08);
      --callout-warning-bg: rgba(210, 105, 30, 0.08);
      --callout-caution-bg: rgba(178, 34, 34, 0.08);
      --callout-note-text: #2c2825;
      --callout-tip-text: #2c2825;
      --callout-important-text: #2c2825;
      --callout-warning-text: #2c2825;
      --callout-caution-text: #2c2825;
      --font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    """
}

MERMAID_THEME_MAP = {
    'github-light': 'default',
    'github-dark': 'dark',
    'notion': 'neutral',
    'academic': 'neutral',
    'dracula': 'dark',
    'nord': 'dark',
    'obsidian': 'dark',
    'tokyo-night': 'dark',
    'sunset-warm': 'neutral'
}


class ContinuousPDFConverter:
    def __init__(self, browser_path: Optional[str] = None):
        self.browser_path = browser_path or self._find_browser()
        self.markdown_engine = MarkdownEngine()

        # Load HTML template (supports both source runs and PyInstaller bundles)
        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        template_path = os.path.join(base_dir, "templates", "pdf_template.html")
        with open(template_path, "r", encoding="utf-8") as f:
            self.template_content = f.read()

    def _find_browser(self) -> Optional[str]:
        """Locate Chrome, Edge, or Brave executable on the machine."""
        for path in COMMON_BROWSER_PATHS:
            if path and os.path.exists(path):
                return path
        # Check Windows App Paths registry
        if sys.platform == "win32":
            try:
                import winreg
                for exe_name in ("chrome.exe", "msedge.exe", "brave.exe"):
                    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                        try:
                            with winreg.OpenKey(hive, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{exe_name}") as key:
                                reg_path, _ = winreg.QueryValueEx(key, "")
                                if reg_path and os.path.exists(reg_path):
                                    return reg_path
                        except OSError:
                            continue
            except Exception:
                pass
        # Check in PATH
        for name in ('chrome', 'google-chrome', 'msedge', 'brave'):
            found = shutil.which(name)
            if found:
                return found
        return None

    def _require_browser(self) -> str:
        """Return a valid browser path, re-scanning if needed."""
        if not self.browser_path or not os.path.exists(self.browser_path):
            self.browser_path = self._find_browser()
        if not self.browser_path or not os.path.exists(self.browser_path):
            raise RuntimeError(
                "No compatible Chromium browser (Google Chrome, Microsoft Edge, or Brave) was found on this system."
            )
        return self.browser_path

    def render_html_document(
        self,
        markdown_text: str,
        title: str = "Continuous Note",
        theme: str = "github-light",
        width_px: int = 850,
        padding_px: int = 40,
        show_header: bool = False,
        show_footer: bool = False,
        show_line_numbers: bool = False,
        custom_colors: Optional[Dict[str, str]] = None,
        base_font_size: Optional[str] = "15px",
        line_height: Optional[float] = 1.68,
        heading_scale: Optional[float] = 1.0,
        code_font_size: Optional[str] = "0.88em",
        border_radius: Optional[str] = "8px",
        font_family: Optional[str] = None,
        header_title: Optional[str] = None,
        footer_text: Optional[str] = "Generated with ContinuousMark",
        custom_css: Optional[str] = ""
    ) -> str:
        """Render markdown into the complete standalone HTML string with exact styling."""
        content_html = self.markdown_engine.render_to_html(
            markdown_text,
            theme=theme,
            show_line_numbers=show_line_numbers
        )
        pygments_css = self.markdown_engine.get_pygments_css(theme)
        theme_variables = THEME_STYLES.get(theme, THEME_STYLES['github-light'])
        mermaid_theme = MERMAID_THEME_MAP.get(theme, 'default')
        timestamp = datetime.datetime.now().strftime("%B %d, %Y • %I:%M %p")

        # Build custom variables CSS block
        custom_vars_list = []
        if custom_colors:
            for k, v in custom_colors.items():
                if v:
                    css_var = k.replace('_', '-')
                    custom_vars_list.append(f"--{css_var}: {v};")

        if base_font_size:
            custom_vars_list.append(f"--base-font-size: {base_font_size};")
        if line_height:
            custom_vars_list.append(f"--line-height: {line_height};")
        if heading_scale:
            custom_vars_list.append(f"--heading-scale: {heading_scale};")
        if code_font_size:
            custom_vars_list.append(f"--code-font-size: {code_font_size};")
        if border_radius:
            custom_vars_list.append(f"--border-radius: {border_radius};")
        if font_family:
            custom_vars_list.append(f"--font-family: {font_family};")

        custom_variables_str = "\n      ".join(custom_vars_list)

        # Resolve conditional blocks first, on the bare template, so user content can
        # never be interpreted as template syntax.
        rendered = self.template_content
        for flag_name, enabled in (("show_header", show_header), ("show_footer", show_footer)):
            pattern = r'\{%\s*if\s+' + flag_name + r'\s*%\}(.*?)\{%\s*endif\s*%\}'
            rendered = re.sub(pattern, (lambda m: m.group(1)) if enabled else "", rendered, flags=re.DOTALL)

        esc = lambda value: html_lib.escape(str(value), quote=True)
        values = {
            "title": esc(title),
            "width_px": str(int(width_px)),
            "padding_px": str(int(padding_px)),
            "theme_variables": theme_variables,
            "custom_variables": custom_variables_str,
            "pygments_css": pygments_css,
            "content_html": content_html,
            "mermaid_theme": mermaid_theme,
            "timestamp": esc(timestamp),
            "header_title": esc(header_title or title),
            "footer_text": esc(footer_text or "Generated with ContinuousMark"),
            "custom_css": (custom_css or "").replace("</", "<\\/"),
        }

        # Single-pass substitution: inserted values are never re-scanned for placeholders.
        rendered = re.sub(
            r'\{\{\s*(\w+)\s*\}\}',
            lambda m: values.get(m.group(1), m.group(0)),
            rendered,
        )

        return rendered

    async def _generate_pdf_via_cdp(
        self,
        html_file_path: str,
        width_px: int = 850
    ) -> Tuple[bytes, int]:
        """
        Launches headless Chrome, opens CDP websocket, measures dynamic content height,
        and generates a single continuous page PDF without page breaks.
        Returns: (pdf_bytes, measured_height_px)
        """
        browser_exe = self._require_browser()

        # Launch Chrome with an isolated temp profile and dynamic remote debugging port
        user_data_dir = tempfile.mkdtemp(prefix="continuousmark_chrome_")
        popen_kwargs = dict(
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if sys.platform == "win32":
            popen_kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW

        proc = subprocess.Popen([
            browser_exe,
            '--headless=new',
            '--remote-debugging-port=0',
            f'--user-data-dir={user_data_dir}',
            '--disable-gpu',
            '--no-first-run',
            '--no-default-browser-check',
            '--hide-scrollbars',
            '--disable-background-networking',
            'about:blank'
        ], **popen_kwargs)

        cdp_port = None
        try:
            # Chrome writes the chosen debugging port to <user-data-dir>/DevToolsActivePort.
            # Polling the file never blocks the event loop and avoids an undrained stderr pipe.
            port_file = os.path.join(user_data_dir, "DevToolsActivePort")
            deadline = time.time() + 15.0
            while time.time() < deadline:
                if os.path.exists(port_file):
                    try:
                        with open(port_file, "r", encoding="utf-8") as pf:
                            first_line = pf.readline().strip()
                        if first_line.isdigit():
                            cdp_port = int(first_line)
                            break
                    except OSError:
                        pass
                if proc.poll() is not None:
                    break
                await asyncio.sleep(0.05)

            if not cdp_port:
                status = f"exit code {proc.returncode}" if proc.poll() is not None else "timed out"
                raise RuntimeError(f"Failed to capture Chrome DevTools debugging port ({status}).")

            # Get target page websocket URL
            json_url = f"http://127.0.0.1:{cdp_port}/json/list"
            req = urllib.request.urlopen(json_url, timeout=5)
            tabs = json.loads(req.read().decode())
            target_tab = next((t for t in tabs if t.get('type') == 'page'), tabs[0])
            ws_url = target_tab['webSocketDebuggerUrl']

            # Connect via WebSockets
            async with websockets.connect(ws_url, max_size=100 * 1024 * 1024) as ws:
                msg_id = 0
                seen_events = set()

                async def wait_for_event(name: str, timeout: float):
                    if name in seen_events:
                        return True
                    try:
                        async with asyncio.timeout(timeout):
                            while True:
                                resp = json.loads(await ws.recv())
                                if resp.get('method'):
                                    seen_events.add(resp['method'])
                                if resp.get('method') == name:
                                    return True
                    except TimeoutError:
                        return False

                async def cdp_call(method: str, params: Optional[Dict[str, Any]] = None):
                    nonlocal msg_id
                    msg_id += 1
                    mid = msg_id
                    payload = {'id': mid, 'method': method, 'params': params or {}}
                    await ws.send(json.dumps(payload))
                    while True:
                        msg = await ws.recv()
                        resp = json.loads(msg)
                        if resp.get('method'):
                            seen_events.add(resp['method'])
                        if resp.get('id') == mid:
                            if 'error' in resp:
                                raise RuntimeError(f"CDP error calling {method}: {resp['error']}")
                            return resp.get('result', {})

                # 1. Enable Page & Runtime
                await cdp_call('Page.enable')
                await cdp_call('Runtime.enable')

                # 2. Set Device Metrics (Width)
                await cdp_call('Emulation.setDeviceMetricsOverride', {
                    'width': width_px,
                    'height': 1200,
                    'deviceScaleFactor': 1,
                    'mobile': False
                })

                # 3. Navigate to rendered HTML file
                file_url = 'file:///' + os.path.abspath(html_file_path).replace('\\', '/')
                seen_events.clear()
                nav = await cdp_call('Page.navigate', {'url': file_url})
                if nav.get('errorText'):
                    raise RuntimeError(f"Failed to load rendered document: {nav['errorText']}")

                # 4. Wait for the load event (CDN scripts for KaTeX/Mermaid included)
                await wait_for_event('Page.loadEventFired', timeout=20.0)

                # 5. Measure exact dynamic content height
                eval_script = """
                (async () => {
                    if (document.fonts && document.fonts.ready) {
                        try { await document.fonts.ready; } catch(e){}
                    }
                    await new Promise(r => setTimeout(r, 400));
                    const docEl = document.documentElement;
                    const docContainer = document.getElementById('continuous-document');
                    let h = 0;
                    if (docContainer) {
                        h = Math.ceil(docContainer.getBoundingClientRect().height);
                    }
                    if (!h || h < 100) {
                        h = Math.max(docEl.scrollHeight, docEl.offsetHeight);
                    }
                    return Math.max(h, 300);
                })()
                """

                eval_res = await cdp_call('Runtime.evaluate', {
                    'expression': eval_script,
                    'awaitPromise': True,
                    'returnByValue': True
                })

                measured_height = eval_res.get('result', {}).get('value') or 1200

                # 6. Convert to inches for PDF print (96 DPI standard)
                # Add 30px buffer to prevent any roundoff clipping
                total_height_px = measured_height + 30
                paper_width_in = width_px / 96.0
                paper_height_in = total_height_px / 96.0

                # 7. Print to continuous single-page PDF
                pdf_res = await cdp_call('Page.printToPDF', {
                    'paperWidth': paper_width_in,
                    'paperHeight': paper_height_in,
                    'marginTop': 0,
                    'marginBottom': 0,
                    'marginLeft': 0,
                    'marginRight': 0,
                    'printBackground': True,
                    'preferCSSPageSize': False,
                    'pageRanges': '1'
                })

                pdf_bytes = base64.b64decode(pdf_res['data'])
                return pdf_bytes, measured_height

        finally:
            try:
                proc.terminate()
                proc.wait(timeout=3)
            except Exception:
                proc.kill()
            shutil.rmtree(user_data_dir, ignore_errors=True)

    async def convert_markdown_to_pdf_async(
        self,
        markdown_text: str,
        output_pdf_path: Optional[str] = None,
        title: str = "Continuous Note",
        theme: str = "github-light",
        width_px: int = 850,
        padding_px: int = 40,
        show_header: bool = False,
        show_footer: bool = False,
        show_line_numbers: bool = False,
        custom_colors: Optional[Dict[str, str]] = None,
        base_font_size: Optional[str] = "15px",
        line_height: Optional[float] = 1.68,
        heading_scale: Optional[float] = 1.0,
        code_font_size: Optional[str] = "0.88em",
        border_radius: Optional[str] = "8px",
        font_family: Optional[str] = None,
        header_title: Optional[str] = None,
        footer_text: Optional[str] = "Generated with ContinuousMark",
        custom_css: Optional[str] = ""
    ) -> Tuple[bytes, int]:
        """Asynchronous converter for FastAPI and asyncio applications."""
        html_content = self.render_html_document(
            markdown_text=markdown_text,
            title=title,
            theme=theme,
            width_px=width_px,
            padding_px=padding_px,
            show_header=show_header,
            show_footer=show_footer,
            show_line_numbers=show_line_numbers,
            custom_colors=custom_colors,
            base_font_size=base_font_size,
            line_height=line_height,
            heading_scale=heading_scale,
            code_font_size=code_font_size,
            border_radius=border_radius,
            font_family=font_family,
            header_title=header_title,
            footer_text=footer_text,
            custom_css=custom_css
        )

        with tempfile.NamedTemporaryFile(suffix=".html", mode="w", encoding="utf-8", delete=False) as tf:
            temp_html_path = tf.name
            tf.write(html_content)

        try:
            pdf_bytes, height = await self._generate_pdf_via_cdp(temp_html_path, width_px=width_px)

            if output_pdf_path:
                os.makedirs(os.path.dirname(os.path.abspath(output_pdf_path)), exist_ok=True)
                with open(output_pdf_path, "wb") as pf:
                    pf.write(pdf_bytes)

            return pdf_bytes, height
        finally:
            if os.path.exists(temp_html_path):
                try:
                    os.remove(temp_html_path)
                except Exception:
                    pass

    def convert_markdown_to_pdf(
        self,
        markdown_text: str,
        output_pdf_path: Optional[str] = None,
        title: str = "Continuous Note",
        theme: str = "github-light",
        width_px: int = 850,
        padding_px: int = 40,
        show_header: bool = False,
        show_footer: bool = False,
        show_line_numbers: bool = False,
        custom_colors: Optional[Dict[str, str]] = None,
        base_font_size: Optional[str] = "15px",
        line_height: Optional[float] = 1.68,
        heading_scale: Optional[float] = 1.0,
        code_font_size: Optional[str] = "0.88em",
        border_radius: Optional[str] = "8px",
        font_family: Optional[str] = None,
        header_title: Optional[str] = None,
        footer_text: Optional[str] = "Generated with ContinuousMark",
        custom_css: Optional[str] = ""
    ) -> Tuple[bytes, int]:
        """
        Synchronous wrapper: Converts markdown directly into a continuous PDF file or bytes.
        Returns: (pdf_bytes, measured_height_px)
        """
        kwargs = dict(
            markdown_text=markdown_text,
            output_pdf_path=output_pdf_path,
            title=title,
            theme=theme,
            width_px=width_px,
            padding_px=padding_px,
            show_header=show_header,
            show_footer=show_footer,
            show_line_numbers=show_line_numbers,
            custom_colors=custom_colors,
            base_font_size=base_font_size,
            line_height=line_height,
            heading_scale=heading_scale,
            code_font_size=code_font_size,
            border_radius=border_radius,
            font_family=font_family,
            header_title=header_title,
            footer_text=footer_text,
            custom_css=custom_css
        )

        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(
                    asyncio.run,
                    self.convert_markdown_to_pdf_async(**kwargs)
                )
                return future.result()
        else:
            return asyncio.run(self.convert_markdown_to_pdf_async(**kwargs))
