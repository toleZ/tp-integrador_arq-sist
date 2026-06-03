import csv
import os
import tempfile
import pytest
from main import (
    ordenar_por_sucursal,
    procesar_estadisticas,
    calculo_de_totales,
    producto_mas_vendido,
    validaciones,
    manejo_de_datos_invalidos,
)

def crear_csv_temporal(filas):
    tmp = tempfile.NamedTemporaryFile(
        mode='w', suffix='.csv', delete=False, encoding='utf-8', newline=''
    )
    escritor = csv.DictWriter(tmp, fieldnames=['PRSUC', 'PRCOD', 'PRCANT', 'PRPRE'])
    escritor.writeheader()
    escritor.writerows(filas)
    tmp.close()
    return tmp.name

def test_validaciones_ordena_por_sucursal():
    filas = [
        {'PRSUC': 'SUC03', 'PRCOD': 'P001', 'PRCANT': '1', 'PRPRE': '5.00'},
        {'PRSUC': 'SUC01', 'PRCOD': 'P002', 'PRCANT': '2', 'PRPRE': '10.00'},
        {'PRSUC': 'SUC02', 'PRCOD': 'P003', 'PRCANT': '3', 'PRPRE': '15.00'},
    ]
    entrada = crear_csv_temporal(filas)
    salida  = entrada + '_sorted.csv'

    try:
        ordenar_por_sucursal(entrada, salida)

        with open(salida, encoding='utf-8') as f:
            resultado = list(csv.DictReader(f))
        sucursales = [fila['PRSUC'] for fila in resultado]
        assert sucursales == ['SUC01', 'SUC02', 'SUC03']

    finally:
        os.remove(entrada)
        if os.path.exists(salida):
            os.remove(salida)


def test_validaciones_archivo_ordenado_no_cambia_orden():
    filas = [
        {'PRSUC': 'SUC01', 'PRCOD': 'P001', 'PRCANT': '1', 'PRPRE': '5.00'},
        {'PRSUC': 'SUC02', 'PRCOD': 'P002', 'PRCANT': '2', 'PRPRE': '10.00'},
    ]
    entrada = crear_csv_temporal(filas)
    salida  = entrada + '_sorted.csv'

    try:
        ordenar_por_sucursal(entrada, salida)

        with open(salida, encoding='utf-8') as f:
            resultado = list(csv.DictReader(f))
        sucursales = [fila['PRSUC'] for fila in resultado]
        assert sucursales == ['SUC01', 'SUC02']

    finally:
        os.remove(entrada)
        if os.path.exists(salida):
            os.remove(salida)

# --- procesar_estadisticas ---

def test_calculo_de_totales_muestra_nombre_sucursal(capsys):
    filas = [{'PRSUC': 'SUC01', 'PRCOD': 'P001', 'PRCANT': '2', 'PRPRE': '5.00'}]
    archivo = crear_csv_temporal(filas)

    try:
        procesar_estadisticas(archivo)

        salida = capsys.readouterr().out
        assert 'SUC01' in salida

    finally:
        os.remove(archivo)


def test_calculo_de_totales_calcula_importe_correcto(capsys):
    filas = [{'PRSUC': 'SUC01', 'PRCOD': 'P001', 'PRCANT': '2', 'PRPRE': '10.00'}]
    archivo = crear_csv_temporal(filas)

    try:
        procesar_estadisticas(archivo)
        salida = capsys.readouterr().out
        assert '20.00' in salida

    finally:
        os.remove(archivo)


def test_calculo_de_totales_muestra_multiples_sucursales(capsys):
    filas = [
        {'PRSUC': 'SUC01', 'PRCOD': 'P001', 'PRCANT': '1', 'PRPRE': '5.00'},
        {'PRSUC': 'SUC02', 'PRCOD': 'P002', 'PRCANT': '1', 'PRPRE': '5.00'},
    ]
    archivo = crear_csv_temporal(filas)

    try:
        procesar_estadisticas(archivo)
        salida = capsys.readouterr().out
        assert 'SUC01' in salida
        assert 'SUC02' in salida

    finally:
        os.remove(archivo)


def test_calculo_de_totales_muestra_total_acumulado(capsys):
    filas = [
        {'PRSUC': 'SUC01', 'PRCOD': 'P001', 'PRCANT': '2', 'PRPRE': '10.00'},
        {'PRSUC': 'SUC01', 'PRCOD': 'P002', 'PRCANT': '3', 'PRPRE': '10.00'},
    ]
    archivo = crear_csv_temporal(filas)

    try:
        procesar_estadisticas(archivo)
        salida = capsys.readouterr().out
        assert '50.00' in salida

    finally:
        os.remove(archivo)


def test_calculo_de_totales_ignora_filas_invalidas():
    compras = [
        {'PRSUC': 'SUC01', 'PRCOD': 'P001', 'PRCANT': '2', 'PRPRE': '10.00'},
        {'PRSUC': 'SUC01', 'PRCOD': 'P002', 'PRCANT': 'X', 'PRPRE': '10.00'},
    ]

    datos, total = calculo_de_totales(compras)

    assert 'SUC01' in datos
    assert 'P001' in datos['SUC01']
    assert 'P002' not in datos['SUC01']
    assert total == 999.0


def test_producto_mas_vendido_devuelve_mayor_y_menor_importe():
    productos = {
        'P001': {'total_unidades': 2, 'total_importe': 20.0},
        'P002': {'total_unidades': 1, 'total_importe': 5.0},
    }

    mayor, imp_mayor, menor, imp_menor = producto_mas_vendido(productos)

    assert mayor == 'P001'
    assert imp_mayor == 20.0
    assert menor == 'P002'
    assert imp_menor == 5.0


def test_validaciones_detecta_path_inexistente():
    mensaje = validaciones('archivo_que_no_existe.csv', 'Y')
    assert mensaje == 'Error: El archivo no existe.'


def test_validaciones_detecta_opcion_invalida(tmp_path):
    archivo = tmp_path / 'compras.csv'
    archivo.write_text('PRSUC,PRCOD,PRCANT,PRPRE\n', encoding='utf-8')

    mensaje = validaciones(str(archivo), 'X')
    assert mensaje == 'Opción no válida.'


def test_manejo_de_datos_invalidos_devuelve_none():
    fila = {'PRSUC': 'SUC01', 'PRCOD': 'P001', 'PRCANT': 'A', 'PRPRE': '10.00'}
    assert manejo_de_datos_invalidos(fila) is None
