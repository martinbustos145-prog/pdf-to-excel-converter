"""
Genera 3 PDFs de prueba con distintas facturas para testear el convertidor en modo lote.
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
)


CARPETA_SALIDA = "pdfs_entrada"


def generar_factura(nombre_archivo, empresa, cuit, numero_factura, fecha,
                    cliente, cliente_cuit, productos):
    """Genera una factura PDF con los datos indicados."""
    os.makedirs(CARPETA_SALIDA, exist_ok=True)
    ruta = os.path.join(CARPETA_SALIDA, nombre_archivo)

    doc = SimpleDocTemplate(
        ruta, pagesize=A4,
        rightMargin=2 * cm, leftMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )

    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        "titulo", parent=estilos["Heading1"],
        fontSize=18, textColor=colors.HexColor("#1e3a5f"),
        spaceAfter=12,
    )
    estilo_normal = estilos["Normal"]

    elementos = []
    elementos.append(Paragraph(empresa, estilo_titulo))
    elementos.append(Paragraph(
        f"CUIT: {cuit} - IVA Responsable Inscripto",
        estilo_normal
    ))
    elementos.append(Spacer(1, 0.5 * cm))
    elementos.append(Paragraph(
        f"<b>FACTURA A N° {numero_factura}</b><br/>"
        f"Fecha: {fecha}<br/>"
        f"Cliente: {cliente} - CUIT: {cliente_cuit}",
        estilo_normal
    ))
    elementos.append(Spacer(1, 0.8 * cm))

    # Encabezados + productos
    datos = [["Código", "Descripción", "Cantidad", "Precio Unit.", "Subtotal"]] + productos

    tabla = Table(datos, colWidths=[2 * cm, 6 * cm, 2 * cm, 2.5 * cm, 3 * cm])
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#f2f2f2")]),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
    ]))
    elementos.append(tabla)
    elementos.append(Spacer(1, 0.5 * cm))

    # Calcular totales
    subtotal = sum(float(p[4]) for p in productos)
    iva = subtotal * 0.21
    total = subtotal + iva

    totales = [
        ["Subtotal:", f"$ {subtotal:,.2f}"],
        ["IVA 21%:", f"$ {iva:,.2f}"],
        ["TOTAL:", f"$ {total:,.2f}"],
    ]
    tabla_totales = Table(totales, colWidths=[12 * cm, 3.5 * cm])
    tabla_totales.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
    ]))
    elementos.append(tabla_totales)

    doc.build(elementos)
    print(f"✓ Generado: {ruta}")


def main():
    # Factura 1: Ferretería (ya la teníamos)
    generar_factura(
        nombre_archivo="factura_001.pdf",
        empresa="DISTRIBUIDORA MENDOZA S.A.",
        cuit="30-71234567-8",
        numero_factura="0001-00012345",
        fecha="28/07/2026",
        cliente="Ferretería El Tornillo",
        cliente_cuit="20-30123456-7",
        productos=[
            ["A-001", "Tornillo M6 x 30mm", "500", "45.50", "22750.00"],
            ["A-002", "Tuerca hexagonal M6", "500", "18.30", "9150.00"],
            ["A-005", "Arandela plana M6", "1000", "8.75", "8750.00"],
            ["B-012", "Bisagra 3 pulgadas", "80", "320.00", "25600.00"],
            ["B-015", "Cerradura pomo dorada", "25", "4500.00", "112500.00"],
            ["C-101", "Martillo carpintero 500g", "15", "3200.00", "48000.00"],
            ["C-102", "Destornillador Phillips #2", "40", "850.00", "34000.00"],
            ["C-105", "Alicate universal 8 pulgadas", "20", "2800.00", "56000.00"],
            ["D-201", "Cinta métrica 5 metros", "30", "1450.00", "43500.00"],
            ["D-210", "Nivel de burbuja 40cm", "10", "3800.00", "38000.00"],
            ["E-301", "Taladro percutor 650W", "5", "42000.00", "210000.00"],
            ["E-305", "Set de brocas HSS 13 piezas", "12", "5600.00", "67200.00"],
        ]
    )

    # Factura 2: Almacén mayorista
    generar_factura(
        nombre_archivo="factura_002.pdf",
        empresa="MAYORISTA CENTRAL S.R.L.",
        cuit="30-58765432-1",
        numero_factura="0002-00003456",
        fecha="25/07/2026",
        cliente="Kiosco San Martín",
        cliente_cuit="20-25987654-3",
        productos=[
            ["ALM-001", "Aceite de girasol 1.5L", "48", "1850.00", "88800.00"],
            ["ALM-002", "Azúcar refinado 1kg", "100", "980.00", "98000.00"],
            ["ALM-003", "Harina 000 1kg", "80", "720.00", "57600.00"],
            ["ALM-004", "Fideos tirabuzón 500g", "150", "560.00", "84000.00"],
            ["ALM-005", "Salsa de tomate 340g", "200", "480.00", "96000.00"],
            ["ALM-006", "Arroz largo fino 1kg", "120", "890.00", "106800.00"],
            ["ALM-007", "Yerba mate 1kg", "60", "3200.00", "192000.00"],
            ["BEB-001", "Gaseosa cola 2.25L", "72", "1750.00", "126000.00"],
            ["BEB-002", "Agua mineral 2L", "96", "620.00", "59520.00"],
        ]
    )

    # Factura 3: Electrónica
    generar_factura(
        nombre_archivo="factura_003.pdf",
        empresa="ELECTRONICA DEL SUR S.A.",
        cuit="30-69876543-2",
        numero_factura="0003-00007890",
        fecha="20/07/2026",
        cliente="Reparaciones Tech S.R.L.",
        cliente_cuit="30-71987654-5",
        productos=[
            ["ELE-001", "Router WiFi 6 dual band", "8", "58000.00", "464000.00"],
            ["ELE-002", "Cable HDMI 2m", "50", "3200.00", "160000.00"],
            ["ELE-003", "Fuente PC 650W", "12", "45000.00", "540000.00"],
            ["ELE-004", "Memoria RAM DDR4 8GB", "20", "28000.00", "560000.00"],
            ["ELE-005", "SSD 480GB SATA", "15", "42000.00", "630000.00"],
            ["ELE-006", "Teclado mecánico RGB", "10", "38000.00", "380000.00"],
        ]
    )

    print(f"\n✓ Se generaron 3 facturas en la carpeta '{CARPETA_SALIDA}'")


if __name__ == "__main__":
    main()