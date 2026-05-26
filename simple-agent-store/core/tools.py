import pandas as pd
from langchain.tools import tool
import datetime

@tool
def ver_productos_bajos_en_stock() -> str:
    """
    Usa esta función cuando el usuario pregunte qué productos se están agotando,
    qué mercancía hace falta en la tienda o qué está por debajo del stock mínimo.
    No requiere ningún argumento.
    """
    try:
        df = pd.read_csv("data/inventario.csv")
        bajos = df[df['cantidad'] < df['minimo']]
        if bajos.empty:
            return "Todo está en orden, no hay faltantes en el inventario."
            
        return str(bajos[['producto', 'cantidad', 'minimo']].to_dict(orient='records'))
    except Exception as e:
        return f"Error al leer el inventario: {e}"

@tool
def modificar_stock_producto(producto: str, cantidad_cambio: int) -> str:
    """
    Modifica la cantidad de stock de un producto específico en el inventario.
    Usa números POSITIVOS para entradas (ej. si llegan 10 unidades de leche, usa 10).
    Usa números NEGATIVOS para salidas o ventas (ej. si se venden 2 papas, usa -2).
    """
    try:
        df = pd.read_csv("data/inventario.csv")
        idx = df[df['producto'].str.lower() == producto.lower()].index
        if idx.empty:
            return f"Error: El producto '{producto}' no existe en el inventario. Verifica el nombre."
        df.at[idx[0], 'cantidad'] += cantidad_cambio
        df.to_csv("data/inventario.csv", index=False)
        nuevo_stock = df.at[idx[0], 'cantidad']
        return f"Éxito: Se actualizó '{producto}'. Cambio aplicado: {cantidad_cambio}. Stock actual: {nuevo_stock} unidades."
    except Exception as e:
        return f"Error al modificar el stock: {e}"

@tool
def analizar_finanzas(monto_ventas: float, margen_porcentaje: float = 30.0) -> str:
    """
    Calcula el beneficio neto basado en un monto de dinero y un porcentaje de margen (por defecto 30%).
    Usa esta función para proyecciones financieras o ganancias estimadas.
    """ 
    beneficio = monto_ventas * (margen_porcentaje / 100)
    return f"El beneficio neto estimado ({margen_porcentaje}%) sobre ${monto_ventas:,.2f} es de ${beneficio:,.2f}."
    
@tool
def guardar_agenda(fecha: str, evento: str):
    """
    Guarda un evento en la agenda. 
    'fecha' debe ser el día en formato YYYY-MM-DD.
    'evento' es la descripción de lo que hay que hacer.
    """
    try:
        with open("data/agenda.txt", "a", encoding="utf-8") as f:
            f.write(f"{fecha}: {evento}\n")
        return f"Éxito: Se ha agendado '{evento}' para el día {fecha}."
    except Exception as e:
        return f"Error al guardar en agenda: {e}"

@tool
def calcular_valor_inventario():
    """
    Calcula el valor monetario total de todos los productos en stock.
    Devuelve un número que representa el valor de la mercancía.
    """
    try:
        df = pd.read_csv("data/inventario.csv")
        valor_total = (df['cantidad'] * df['precio_unidad']).sum()
        return float(valor_total) 
    except Exception as e:
        return f"Error: {e}"

@tool
def consultar_stock_producto(producto: str) -> str:
    """
    Busca un producto específico en el inventario para ver cuántas unidades quedan,
    su precio por unidad y su stock mínimo. 
    Usa esta función cuando el usuario pregunte cosas como '¿cuántas leches quedan?' o 'busca el artículo X'.
    """
    try:
        df = pd.read_csv("data/inventario.csv")
        resultado = df[df['producto'].str.contains(producto, case=False, na=False)]
        if resultado.empty:
            return f"No encontré ningún producto que coincida con '{producto}' en el inventario."
            
            return str(resultado[['producto', 'cantidad', 'precio_unidad', 'minimo']].to_dict(orient='records'))
    except Exception as e:
        return f"Error al consultar el producto: {e}"
