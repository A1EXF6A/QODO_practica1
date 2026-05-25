def clean_product_name(name: str) -> str:
    """Limpia y estandariza el nombre de un producto."""
    if not name:
        return ""
    # Eliminar espacios extra y capitalizar palabras
    cleaned = " ".join(name.split())
    return cleaned.title()

def format_currency(amount: float, symbol: str = "$") -> str:
    """Da formato de moneda a un valor float."""
    if amount is None:
        amount = 0.0
    return f"{symbol}{amount:,.2f}"

def convert_currency(amount: float, exchange_rate: float) -> float:
    """Convierte un monto usando una tasa de cambio."""
    if exchange_rate <= 0:
        raise ValueError("La tasa de cambio debe ser un número positivo mayor a cero.")
    return round(amount * exchange_rate, 2)

def generate_text_stats_report(stats: dict) -> str:
    """Genera un reporte legible en formato de texto a partir de las estadísticas."""
    if not stats or stats.get("total_products") == 0:
        return "Reporte de Inventario: No hay productos registrados en el sistema."

    report_lines = [
        "========================================",
        "     REPORTE EJECUTIVO DE INVENTARIO    ",
        "========================================",
        f"Total de productos: {stats['total_products']}",
        f"Unidades totales en stock: {stats['total_stock']}",
        f"Valor total del stock: {format_currency(stats['total_value'])}",
        f"Precio promedio por producto: {format_currency(stats['average_price'])}",
        f"Productos agotados (out-of-stock): {stats['out_of_stock_count']}",
        "----------------------------------------",
        "Distribución por categorías:"
    ]

    for cat, count in stats.get("category_distribution", {}).items():
        report_lines.append(f" - {cat}: {count} producto(s)")

    high_disc = stats.get("highest_discount_product")
    if high_disc:
        report_lines.append("----------------------------------------")
        report_lines.append(f"Producto estrella de descuento: {high_disc['name']} ({high_disc['discount_rate']*100}%)")
    
    report_lines.append("========================================")
    
    return "\n".join(report_lines)
