# Third-party license review
This package does not vendor npm/Python packages or fonts. License identifiers below are from upstream license pages and/or installed package metadata. Review actual resolved dependency tree and terms before deployment; this is not legal clearance.

| Dependency / reference | License | Use |
|---|---|---|
| MiniMax-AI/skills | MIT | General architectural ideas only; no upstream source code, assets, themes or instructions copied |
| PptxGenJS | MIT | External npm renderer, https://github.com/gitbrent/PptxGenJS |
| python-pptx | MIT | External package, https://github.com/scanny/python-pptx |
| jsonschema | MIT | External package, https://github.com/python-jsonschema/jsonschema |
| Pillow | MIT-CMU | External package, https://github.com/python-pillow/Pillow |
| PyMuPDF | AGPL-3.0 or commercial license | External PDF rasterizer, https://pymupdf.readthedocs.io/en/latest/about.html |
| LibreOffice | MPL-2.0; additional licenses by component | External executable, https://www.libreoffice.org/about-us/licenses/ |
| Microsoft JhengHei / Consolas | Proprietary | Referenced by name, not distributed; acquire through legitimate licensing |
| Original v0.2 reference PPTX assets | User-provided | Retained unchanged; organization must confirm redistribution rights |

MiniMax upstream license: https://github.com/MiniMax-AI/skills/blob/main/LICENSE. No third-party code imported from MiniMax. PptxGenJS upstream license: https://github.com/gitbrent/PptxGenJS/blob/master/LICENSE.
PyMuPDF requires particular review: an organization integrating/distributing a service should assess AGPL obligations or obtain commercial terms, or replace the renderer with a separately reviewed alternative. No commercial license is included. Dependency-level and transitive license/security audit, software bill of materials, and legal approval remain deployment duties.
