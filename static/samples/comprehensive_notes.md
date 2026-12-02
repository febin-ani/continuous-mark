# Advanced Engineering Architecture & System Notes

This document demonstrates the full rendering capabilities of **ContinuousMark** — a zero-break continuous PDF exporter designed for infinite scroll notes.

---

## 1. System Feature Comparison

Notice how the table below maintains crisp cell padding, distinct headers, and zebra-striping without being awkwardly sliced across paper page breaks:

| Component | Standard Exporter | ContinuousMark | Performance Impact | Status |
| :--- | :--- | :--- | :---: | :---: |
| **Page Layout** | Multi-page A4/Letter | **Single Continuous Page** | Zero scroll stutter | `Production` |
| **Tables & Grids** | Broken across page folds | **100% Intact & Sealed** | High visual clarity | `Verified` |
| **Code Highlighting** | Split blocks & orphan lines | **Unified Code Blocks** | Easy reading/copying | `Verified` |
| **Diagrams & Charts**| Clustered or cropped | **True Vector SVGs** | Razor sharp print | `Verified` |
| **LaTeX Math** | Pixelated images | **KaTeX Vector Typography**| Perfect scaling | `Verified` |

---

## 2. Architecture & Workflow Diagram

```mermaid
graph TD
    A[Markdown Notes Source] --> B[ContinuousMark Parser Engine]
    B --> C[GFM & Syntax Highlight]
    B --> D[LaTeX Math & Mermaid SVGs]
    B --> E[GitHub Admonitions]
    C --> F[Unified Dynamic Layout Engine]
    D --> F
    E --> F
    F --> G[Chrome CDP Exact Height Measure]
    G --> H[Single-Page Continuous Vector PDF]
```

---

## 3. Important Notices & Admonitions

> [!NOTE]
> ContinuousMark measures the exact rendered DOM bounding box down to the pixel before issuing vector PDF instructions.

> [!TIP]
> You can drag and drop any `.md` file directly into the editor pane or use the batch export feature to convert dozens of files at once.

> [!IMPORTANT]
> Because page breaks are removed entirely, mathematical proofs, financial ledgers, and large data tables never suffer from pagination artifacts.

> [!WARNING]
> Standard PDF readers support page heights up to 200 inches (14,400 points). For notes longer than that, ContinuousMark dynamically adjusts scale units.

> [!CAUTION]
> Avoid rasterizing markdown to bitmap images (`canvas`), which ruins text selection, searchability, and print fidelity. ContinuousMark produces 100% vector PDFs.

---

## 4. Production Code Implementation

Here is an example backend pipeline snippet with Pygments syntax highlighting:

```python
import asyncio
from typing import Tuple

class ContinuousExporter:
    """Export markdown to continuous single-page PDF without breaks."""
    
    def __init__(self, target_width: int = 850):
        self.target_width = target_width
        self.dpi = 96.0

    async def export_stream(self, document_id: str) -> Tuple[bytes, int]:
        print(f"[*] Processing document: {document_id}")
        rendered_html = await self.render_with_extensions(document_id)
        
        # Measure dynamic DOM height
        measured_height_px = await self.cdp_measure_height(rendered_html)
        
        # Convert to exact physical inches for vector PDF
        paper_width_in = self.target_width / self.dpi
        paper_height_in = (measured_height_px + 30) / self.dpi
        
        pdf_bytes = await self.cdp_print_to_pdf(paper_width_in, paper_height_in)
        return pdf_bytes, measured_height_px
```

```javascript
// Client-side instant synchronization
const updateMetrics = (scrollHeight) => {
  const heightBadge = document.querySelector("#height-badge");
  if (heightBadge) {
    heightBadge.textContent = `${scrollHeight.toLocaleString()} px`;
  }
};
```

---

## 5. Mathematical Formulations

The exact dimensions for the continuous page canvas are governed by:

$$ \text{CanvasHeight} = \sum_{k=1}^{M} h(e_k) + 2 \times \text{Padding}_{\text{vertical}} + \Delta_{\text{buffer}} $$

And the Gaussian distribution density used for document layout entropy modeling:

$$ f(x | \mu, \sigma^2) = \frac{1}{\sqrt{2\pi\sigma^2}} \exp\left( -\frac{(x - \mu)^2}{2\sigma^2} \right) $$

Euler's identity in inline notation: $e^{i\pi} + 1 = 0$, demonstrating crisp inline math integration with normal text.

---

## 6. Action Items & Verification Checklist

- [x] Integrate Chrome DevTools Protocol (CDP) headless driver
- [x] Implement dynamic viewport content height measurement
- [x] Zero-page-break CSS print override rules
- [x] Multi-theme support (GitHub, Notion, Academic, Dracula, Nord)
- [x] Support GFM tables, checklists, callouts, KaTeX, and Mermaid
- [ ] Add direct browser extension integration
