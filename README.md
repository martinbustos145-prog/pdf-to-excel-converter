# 📄 PDF Invoice to Excel Converter

Herramienta en Python que procesa facturas en PDF y las exporta a un Excel consolidado, extrayendo automáticamente metadatos (número de factura, CUIT, fecha, cliente) y todas las tablas de productos.

**Ideal para contadores, administradores y PyMEs** que necesitan digitalizar grandes cantidades de facturas sin cargar datos a mano.

---

## ✨ Características

- ✅ Procesa **múltiples PDFs en lote** desde una carpeta
- ✅ Extrae automáticamente **metadatos** de cada factura:
  - Número de factura
  - Fecha
  - CUIT del emisor y del cliente
  - Nombre del cliente
  - Subtotal, IVA y Total
- ✅ Extrae **todas las tablas de productos** con precios y cantidades
- ✅ Genera un **Excel consolidado** con:
  - Hoja "Resumen" con una fila por factura
  - Una hoja detallada por cada PDF procesado
- ✅ **Manejo robusto de errores**: si un PDF falla, continúa con los demás
- ✅ Estadísticas finales: total facturado, cantidad de ítems, etc.

---

## 🛠️ Tecnologías

- **Python 3.10+**
- **pdfplumber** — extracción de texto y tablas de PDF
- **pandas** — manipulación de datos tabulares
- **openpyxl** — generación de archivos Excel con formato
- **reportlab** — generación de PDFs de prueba (solo para testing)

---

## 📦 Instalación

```bash
# 1. Cloná el repositorio
git clone https://github.com/martinbustos145-prog/pdf-to-excel-converter.git
cd pdf-to-excel-converter

# 2. Instalá las dependencias
pip install -r requirements.txt
```

---

## 🚀 Uso

### Uso básico

```bash
# 1. Colocá tus PDFs en la carpeta 'pdfs_entrada/'
# 2. Ejecutá el convertidor
python convertidor.py
```

El Excel consolidado se genera automáticamente en la carpeta `resultados/`.

### Procesar otra carpeta

```bash
python convertidor.py mi_carpeta/
```

### Generar PDFs de prueba (para testing)

```bash
python generar_pdf_prueba.py
```

Esto crea 3 facturas de ejemplo en `pdfs_entrada/` para probar el sistema.

---

## 📊 Ejemplo de salida

Al ejecutar el script con 3 facturas de prueba: