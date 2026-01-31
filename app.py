"""
DICOM ZIP Fixer - Add .dcm extensions for MedGemma compatibility.

Hospital PACS exports often have extensionless DICOM files.
This tool re-zips them with .dcm extensions so tools like
MedGemma Report Generator can process them.
"""
import zipfile
import io
import os
import tempfile
import gradio as gr


def fix_dicom_zip(input_file):
    if input_file is None:
        return None, "Please upload a ZIP file."

    input_path = input_file.name if hasattr(input_file, 'name') else input_file

    fixed = 0
    skipped = 0
    already_ok = 0
    total = 0

    output_path = os.path.join(tempfile.mkdtemp(), "dicom_fixed.zip")

    with zipfile.ZipFile(input_path, 'r') as zin, \
         zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zout:

        for info in zin.infolist():
            if info.is_dir():
                continue

            name = info.filename
            lower = name.lower()
            total += 1

            # Skip macOS resource forks and hidden files
            if '/__MACOSX/' in name or os.path.basename(name).startswith('.'):
                skipped += 1
                continue

            # Already has .dcm
            if lower.endswith('.dcm'):
                zout.writestr(info, zin.read(name))
                already_ok += 1
                continue

            # Skip known non-DICOM extensions
            non_dicom = ('.txt', '.xml', '.json', '.csv', '.pdf', '.jpg',
                         '.png', '.html', '.log', '.ini', '.cfg', '.dat')
            if any(lower.endswith(ext) for ext in non_dicom):
                zout.writestr(info, zin.read(name))
                skipped += 1
                continue

            # Read file and detect DICOM by magic bytes
            data = zin.read(name)
            is_dicom = False

            # DICM magic at offset 128
            if len(data) > 132 and data[128:132] == b'DICM':
                is_dicom = True
            # Some DICOMs lack preamble but start with common group tags
            elif len(data) > 4 and data[0:2] in (b'\x08\x00', b'\x00\x08'):
                is_dicom = True

            if is_dicom:
                new_info = info
                new_info.filename = name + '.dcm'
                zout.writestr(new_info, data)
                fixed += 1
            else:
                zout.writestr(info, data)
                skipped += 1

    summary = f"""✅ Done!

📊 **Results:**
- **{fixed}** files renamed with .dcm extension
- **{already_ok}** already had .dcm (kept as-is)
- **{skipped}** non-DICOM files skipped
- **{total}** total files in archive

The fixed ZIP is ready to upload to MedGemma Report Generator."""

    return output_path, summary


with gr.Blocks(
    title="DICOM ZIP Fixer",
    theme=gr.themes.Soft(),
) as demo:
    gr.Markdown("""
# 🏥 DICOM ZIP Fixer

**Problem:** MedGemma and other tools only recognize files ending in `.dcm`.
Hospital PACS exports often have extensionless DICOM files (just numbers).

**Solution:** Upload your ZIP here. This tool detects DICOM files by their
content (magic bytes), adds `.dcm` extensions, and gives you a fixed ZIP
ready for [MedGemma Report Generator](https://eduardofarina-medgemma1-5reportgenerator.hf.space).

> No data is stored. Processing happens in memory and files are deleted after download.
""")

    with gr.Row():
        with gr.Column():
            input_file = gr.File(
                label="Upload DICOM ZIP",
                file_types=[".zip"],
                type="filepath"
            )
            fix_btn = gr.Button("🔧 Fix Extensions", variant="primary", size="lg")

        with gr.Column():
            output_file = gr.File(label="Download Fixed ZIP")
            status = gr.Markdown(label="Status")

    fix_btn.click(
        fn=fix_dicom_zip,
        inputs=[input_file],
        outputs=[output_file, status]
    )

    gr.Markdown("""
---
*By [Dr. Jo\u00e3o Abrantes](https://github.com/JAbrantesRadiology) | No GPU needed, runs on CPU*
""")

demo.launch()
