"""Script de debug: muestra el texto que pdfplumber extrae de un PDF."""

import pdfplumber
import re

RUTA = "pdfs_entrada/factura_001.pdf"

with pdfplumber.open(RUTA) as pdf:
    texto = "\n".join(pagina.extract_text() or "" for pagina in pdf.pages)

print("=" * 60)
print("TEXTO EXTRAÍDO:")
print("=" * 60)
print(texto)
print("=" * 60)

# Ahora probamos los regex uno por uno
print("\nBÚSQUEDAS DE TOTALES:")
print("-" * 60)

for nombre, patron in [
    ("Subtotal", r"Subtotal:?\s*\$?\s*([\d.,]+)"),
    ("IVA", r"IVA[\s\d%]*:?\s*\$?\s*([\d.,]+)"),
    ("TOTAL (sin negative lookbehind)", r"TOTAL:?\s*\$?\s*([\d.,]+)"),
    ("TOTAL (con negative lookbehind)", r"(?<![A-Za-z])TOTAL:?\s*\$?\s*([\d.,]+)"),
]:
    matches = re.findall(patron, texto)
    print(f"\n{nombre}:")
    print(f"  Patrón: {patron}")
    print(f"  Matches encontrados: {matches}")