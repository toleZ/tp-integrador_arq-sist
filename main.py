import csv
import os

SEPARADOR = "=" * 50

def leer_compras(path):
    with open(path, mode='r', encoding='utf-8') as archivo:
        return list(csv.DictReader(archivo))

def ordenar_por_sucursal(path_entrada, path_salida):
    compras = leer_compras(path_entrada)
    n = len(compras)
    print(f"Ordenando {n} registros...")

    for i in range(n):
        for j in range(0, n - i - 1):
            if compras[j]['PRSUC'] > compras[j + 1]['PRSUC']:
                compras[j], compras[j + 1] = compras[j + 1], compras[j]

    columnas = compras[0].keys()
    with open(path_salida, mode='w', encoding='utf-8', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(compras)

def acumular_compra(datos, sucursal, producto, cantidad, precio):
    if sucursal not in datos:
        datos[sucursal] = {}
    if producto not in datos[sucursal]:
        datos[sucursal][producto] = {'total_unidades': 0, 'total_importe': 0.0}
    datos[sucursal][producto]['total_unidades'] += cantidad
    datos[sucursal][producto]['total_importe']  += cantidad * precio

def manejo_de_datos_invalidos(fila):
    try:
        sucursal = fila['PRSUC']
        producto = fila['PRCOD']
        cantidad = int(fila['PRCANT'])
        precio = float(fila['PRPRE'])
    except (KeyError, TypeError, ValueError):
        return None

    return sucursal, producto, cantidad, precio

def calculo_de_totales(compras):
    datos = {}
    total_importe = 0.0

    for fila in compras:
        fila_valida = manejo_de_datos_invalidos(fila)
        if fila_valida is None:
            continue

        sucursal, producto, cantidad, precio = fila_valida
        acumular_compra(datos, sucursal, producto, cantidad, precio)
        total_importe += cantidad * precio

    return datos, total_importe

def imprimir_detalle_productos(productos):
    print("A) Detalle por Producto:")
    for producto, valores in productos.items():
        print(f"   {producto} | Unidades: {valores['total_unidades']} | Importe: ${valores['total_importe']:.2f}")

def producto_mas_vendido(productos):
    producto_mayor  = None
    importe_mayor   = -1.0
    producto_menor  = None
    importe_menor   = float('inf')

    for producto, valores in productos.items():
        if valores['total_importe'] > importe_mayor:
            importe_mayor  = valores['total_importe']
            producto_mayor = producto
        if valores['total_importe'] < importe_menor:
            importe_menor  = valores['total_importe']
            producto_menor = producto

    return producto_mayor, importe_mayor, producto_menor, importe_menor

def imprimir_resumen_sucursal(sucursal, productos):
    total_unidades = 0
    for valores in productos.values():
        total_unidades += valores['total_unidades']

    producto_mayor, importe_mayor, producto_menor, importe_menor = producto_mas_vendido(productos)

    print(f"\nB) Resumen de {sucursal}:")
    print(f"   - Total unidades: {total_unidades}")
    print(f"   - Mayor compra: {producto_mayor} (${importe_mayor:.2f})")
    print(f"   - Menor compra: {producto_menor} (${importe_menor:.2f})")
    print("-" * 50)

def procesar_estadisticas(path_archivo):
    compras = leer_compras(path_archivo)
    datos, total_importe = calculo_de_totales(compras)

    print("\n" + SEPARADOR)
    print(" ESTADÍSTICAS DEL SUPERMERCADO ".center(50, "="))
    print(SEPARADOR)

    for sucursal, productos in datos.items():
        print(f"\n--- SUCURSAL: {sucursal} ---")
        imprimir_detalle_productos(productos)
        imprimir_resumen_sucursal(sucursal, productos)

    print(f"\nC) TOTALES GENERALES")
    print(f"   - Total sucursales: {len(datos)}")
    print(f"   - Compra total acumulada: ${total_importe:.2f}")
    print(SEPARADOR + "\n")

def validaciones(path_usuario, esta_ordenado):
    if not os.path.exists(path_usuario):
        return "Error: El archivo no existe."

    if esta_ordenado not in ('Y', 'N'):
        return "Opción no válida."

    return None

def menu():
    path_usuario = input("Indique el path del csv: ")
    esta_ordenado = input("¿El archivo está ordenado? (Y/N): ").strip().upper()

    mensaje_validacion = validaciones(path_usuario, esta_ordenado)
    if mensaje_validacion is not None:
        print(mensaje_validacion)
        return

    if esta_ordenado == 'N':
        path_temp = "temp_ordenado.csv"
        ordenar_por_sucursal(path_usuario, path_temp)
        procesar_estadisticas(path_temp)
        os.remove(path_temp)
    else:
        procesar_estadisticas(path_usuario)

if __name__ == "__main__":
    menu()