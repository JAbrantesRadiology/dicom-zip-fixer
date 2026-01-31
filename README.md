---
title: DICOM ZIP Fixer
emoji: 🏥
colorFrom: blue
colorTo: cyan
sdk: gradio
sdk_version: 5.23.3
app_file: app.py
pinned: false
license: mit
---

# DICOM ZIP Fixer

Fixes DICOM ZIP files for compatibility with MedGemma and other tools that require `.dcm` file extensions.

Hospital PACS exports often contain extensionless DICOM files. This tool detects them by their content (DICM magic bytes) and adds `.dcm` extensions.

## Usage
1. Upload your DICOM ZIP
2. Click "Fix Extensions"
3. Download the fixed ZIP
4. Upload to [MedGemma Report Generator](https://eduardofarina-medgemma1-5reportgenerator.hf.space)

No data is stored. CPU-only, no GPU needed.
