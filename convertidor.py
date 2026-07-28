"""
Convertidor PDF → Excel (versión profesional)
Procesa todos los PDFs de una carpeta y genera un único Excel consolidado
con hojas separadas por archivo + hoja de resumen general.

Uso:
    py convertidor.py                    -> procesa 'pdfs_entrada' por defecto
    py convertidor.py mi_carpeta/        -> procesa la carpeta indicada
"""

import os
import re
import sys
import pdfplumber
import pandas as pd
from datetime import datetime


# ============================================================
# CONFIGURACIÓN
# ============================================================
CARPETA_ENTRADA_DEFAULT = "pdfs_entrada"
CARPETA_SALIDA = "resultados"


# ============================================================
# UTILIDADES
# ============================================================
def limpiar_numero(s):
    """
    Convierte un string con formato numérico a float.
    Maneja los formatos:
      - '$ 817,294.50'   (formato USA/inglés)  -> 817294.50
      - '$ 817.294,50'   (formato español)     -> 817294.50
      - '817294.50'                            -> 817294.50
      - '817,294'                              -> 817294 (miles)
      - '817,50'                               -> 817.50 (decimal)
    """
    if not s:
        return None

    s = str(s).replace("$", "").replace(" ", "").strip()

    tiene_coma = "," in s
    tiene_punto = "." in s

    if tiene_coma and tiene_punto:
        pos_coma = s.rfind(",")
        pos_punto = s.rfind(".")
        if pos_punto > pos_coma:
            # Formato USA: 817,294.50
            s = s.replace(",", "")
        else:
            # Formato ES: 817.294,50
            s = s.replace(".", "").replace(",", ".")
    elif tiene_coma:
        partes = s.split(",")
        if len(partes) == 2 and len(partes[1]) == 2:
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")

    try:
        return float(s)
    except ValueError:
        return None


# ============================================================
# EXTRACCIÓN DE METADATOS
# ============================================================
def extraer_metadatos(texto):
    """
    Busca patrones típicos de una factura en el texto:
    número de factura, CUIT, fecha, cliente, totales.
    """
    meta = {
        "Número factura": None,
        "Fecha": None,
        "CUIT emisor": None,
        "Cliente": None,
        "CUIT cliente": None,
        "Subtotal": None,
        "IVA": None,
        "Total": None,
    }

    # Número de factura (ej: "N° 0001-00012345")
    m = re.search(r"N[°º]\s*([\d\-]+)", texto)
    if m:
        meta["Número factura"] = m.group(1)

    # Fecha
    m = re.search(r"Fecha:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", texto, re.IGNORECASE)
    if m:
        meta["Fecha"] = m.group(1)

    # CUITs
    cuits = re.findall(r"\b(\d{2}-\d{7,8}-\d)\b", texto)
    if cuits:
        meta["CUIT emisor"] = cuits[0]
        if len(cuits) > 1:
            meta["CUIT cliente"] = cuits[1]

    # Cliente
    m = re.search(r"Cliente:?\s*([^\n\-]+?)(?:\s*-\s*CUIT|\n|$)", texto)
    if m:
        meta["Cliente"] = m.group(1).strip()

    # Subtotal
    m = re.search(r"Subtotal:?\s*\$?\s*([\d.,]+)", texto, re.IGNORECASE)
    if m:
        meta["Subtotal"] = limpiar_numero(m.group(1))

    # IVA
    m = re.search(r"IVA[\s\d%]*:?\s*\$?\s*([\d.,]+)", texto, re.IGNORECASE)
    if m:
        meta["IVA"] = limpiar_numero(m.group(1))

    # TOTAL (evitando que matchee "Subtotal")
    # (?<![A-Za-z]) = no puede haber letra justo antes de "TOTAL"
    m = re.search(r"(?<![A-Za-z])TOTAL:?\s*\$?\s*([\d.,]+)", texto)
    if m:
        meta["Total"] = limpiar_numero(m.group(1))

    return meta


# ============================================================
# EXTRACCIÓN DE TABLAS
# ============================================================
def extraer_tablas(ruta_pdf):
    """Extrae todas las tablas del PDF. Devuelve lista de DataFrames."""
    tablas_encontradas = []
    with pdfplumber.open(ruta_pdf) as pdf:
        for num_pagina, pagina in enumerate(pdf.pages, start=1):
            tablas = pagina.extract_tables()
            if not tablas:
                continue
            for num_tabla, tabla in enumerate(tablas, start=1):
                if not tabla or len(tabla) < 2:
                    continue
                encabezados = [
                    (h.strip() if h else f"Col_{i}")
                    for i, h in enumerate(tabla[0], start=1)
                ]
                df = pd.DataFrame(tabla[1:], columns=encabezados)
                for col in df.columns:
                    df[col] = df[col].astype(str).str.strip()
                tablas_encontradas.append({
                    "pagina": num_pagina,
                    "numero": num_tabla,
                    "df": df,
                })
    return tablas_encontradas


def extraer_texto_completo(ruta_pdf):
    """Devuelve todo el texto plano del PDF."""
    with pdfplumber.open(ruta_pdf) as pdf:
        return "\n".join(
            pagina.extract_text() or "" for pagina in pdf.pages
        )


# ============================================================
# PROCESAMIENTO DE UN PDF
# ============================================================
def procesar_pdf(ruta_pdf):
    """Procesa un PDF y devuelve dict con metadatos + tabla principal."""
    nombre = os.path.basename(ruta_pdf)
    try:
        texto = extraer_texto_completo(ruta_pdf)
        metadatos = extraer_metadatos(texto)
        tablas = extraer_tablas(ruta_pdf)

        tabla_principal = None
        if tablas:
            tabla_principal = max(tablas, key=lambda t: len(t["df"]))["df"]

        return {
            "archivo": nombre,
            "metadatos": metadatos,
            "tabla": tabla_principal,
            "cantidad_items": len(tabla_principal) if tabla_principal is not None else 0,
            "error": None,
        }
    except Exception as e:
        return {
            "archivo": nombre,
            "metadatos": {},
            "tabla": None,
            "cantidad_items": 0,
            "error": str(e),
        }


# ============================================================
# GENERACIÓN DEL EXCEL CONSOLIDADO
# ============================================================
def generar_excel(resultados, carpeta_entrada):
    """Genera un Excel con hoja Resumen + una hoja por cada PDF procesado."""
    os.makedirs(CARPETA_SALIDA, exist_ok=True)
    fecha = datetime.now().strftime("%Y-%m-%d_%H%M")
    nombre_archivo = os.path.join(
        CARPETA_SALIDA,
        f"consolidado_{fecha}.xlsx"
    )

    resumen_filas = []
    for i, r in enumerate(resultados, start=1):
        fila = {"#": i, "Archivo": r["archivo"]}
        fila.update(r["metadatos"])
        fila["Cantidad ítems"] = r["cantidad_items"]
        fila["Estado"] = "Error" if r["error"] else "OK"
        if r["error"]:
            fila["Detalle error"] = r["error"]
        resumen_filas.append(fila)

    df_resumen = pd.DataFrame(resumen_filas)

    with pd.ExcelWriter(nombre_archivo, engine="openpyxl") as writer:
        df_resumen.to_excel(writer, sheet_name="Resumen", index=False)

        for r in resultados:
            if r["tabla"] is None:
                continue
            nombre_hoja = os.path.splitext(r["archivo"])[0][:31]
            nombre_hoja = re.sub(r'[\\/*?:\[\]]', '_', nombre_hoja)
            r["tabla"].to_excel(writer, sheet_name=nombre_hoja, index=False)

        for nombre_hoja in writer.sheets:
            hoja = writer.sheets[nombre_hoja]
            for columna in hoja.columns:
                max_largo = 0
                letra = columna[0].column_letter
                for celda in columna:
                    try:
                        if len(str(celda.value)) > max_largo:
                            max_largo = len(str(celda.value))
                    except:
                        pass
                hoja.column_dimensions[letra].width = min(max_largo + 2, 50)

    return nombre_archivo


# ============================================================
# MAIN
# ============================================================
def main():
    print("=" * 60)
    print("  CONVERTIDOR PDF → EXCEL (versión pro)")
    print("=" * 60)

    carpeta = sys.argv[1] if len(sys.argv) > 1 else CARPETA_ENTRADA_DEFAULT

    if not os.path.isdir(carpeta):
        print(f"\n✗ ERROR: La carpeta '{carpeta}' no existe.")
        print(f"  Creala y poné adentro los PDFs a procesar.")
        return

    pdfs = sorted([
        f for f in os.listdir(carpeta)
        if f.lower().endswith(".pdf")
    ])

    if not pdfs:
        print(f"\n✗ No se encontraron archivos PDF en '{carpeta}'")
        return

    print(f"\n📁 Carpeta: {carpeta}")
    print(f"📄 PDFs encontrados: {len(pdfs)}\n")

    resultados = []
    for i, pdf in enumerate(pdfs, start=1):
        ruta = os.path.join(carpeta, pdf)
        print(f"  [{i}/{len(pdfs)}] Procesando: {pdf}")
        resultado = procesar_pdf(ruta)
        resultados.append(resultado)

        if resultado["error"]:
            print(f"          ⚠ Error: {resultado['error']}")
        else:
            meta = resultado["metadatos"]
            print(f"          Factura {meta.get('Número factura', '?')} | "
                  f"{resultado['cantidad_items']} ítems | "
                  f"Total: ${meta.get('Total') or 0:,.2f}")

    print(f"\n{'=' * 60}")
    print("Generando Excel consolidado...")
    archivo = generar_excel(resultados, carpeta)

    ok = sum(1 for r in resultados if not r["error"])
    errores = sum(1 for r in resultados if r["error"])
    total_items = sum(r["cantidad_items"] for r in resultados)
    total_facturado = sum(
        r["metadatos"].get("Total") or 0 for r in resultados
    )

    print(f"\n✓ Archivo generado: {archivo}")
    print(f"\n  📊 Estadísticas:")
    print(f"     PDFs procesados OK:  {ok}")
    print(f"     PDFs con error:      {errores}")
    print(f"     Total de ítems:      {total_items}")
    print(f"     Total facturado:     ${total_facturado:,.2f}")
    print(f"\n✓ Listo!")


if __name__ == "__main__":
    main()