"""
Script to package continuous-mark-vscode into a standard .vsix installer
"""

import os
import zipfile

base_dir = r"c:\Users\Febin\OneDrive\Documents\Projects\continuous-mark-vscode"
out_vsix = r"c:\Users\Febin\OneDrive\Documents\Projects\continuous-mark\continuous-mark-vscode-1.0.0.vsix"

manifest_xml = """<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Id="continuous-mark-vscode" Version="1.0.0" Publisher="continuousmark" />
    <DisplayName>ContinuousMark — Zero-Break Continuous PDF</DisplayName>
    <Description>Export Markdown notes to single continuous PDFs with zero page breaks directly from VS Code.</Description>
    <Categories>Formatters,Other,Visualization</Categories>
  </Metadata>
  <Installation>
    <InstallationTarget Id="Microsoft.VisualStudio.Code"/>
  </Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true" />
  </Assets>
</PackageManifest>"""

content_types_xml = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="json" ContentType="application/json"/>
  <Default Extension="js" ContentType="application/javascript"/>
  <Default Extension="html" ContentType="text/html"/>
  <Default Extension="py" ContentType="text/plain"/>
  <Default Extension="vsixmanifest" ContentType="text/xml"/>
</Types>"""

with zipfile.ZipFile(out_vsix, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.writestr("[Content_Types].xml", content_types_xml)
    zf.writestr("extension.vsixmanifest", manifest_xml)
    
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, base_dir)
            arc_name = "extension/" + rel_path.replace("\\", "/")
            zf.write(full_path, arc_name)

print(f"Successfully created VSIX: {out_vsix} ({os.path.getsize(out_vsix):,} bytes)")
