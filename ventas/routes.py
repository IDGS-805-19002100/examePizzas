from flask import render_template, request
from models import db, Pedido, Cliente, DetallePedido
from . import ventas
from sqlalchemy import func

@ventas.route('/reportes', methods=['GET', 'POST'])
def reportes():
    resultados = []
    total_acumulado = 0
    filtro_nombre = ""

    # Diccionarios para asegurar que funcione en español sin importar el sistema
    dias_es = {0: 'lunes', 1: 'martes', 2: 'miercoles', 3: 'jueves', 4: 'viernes', 5: 'sabado', 6: 'domingo'}
    meses_es = {1: 'enero', 2: 'febrero', 3: 'marzo', 4: 'abril', 5: 'mayo', 6: 'junio',
                7: 'julio', 8: 'agosto', 9: 'septiembre', 10: 'octubre', 11: 'noviembre', 12: 'diciembre'}

    if request.method == 'POST':
        tipo_filtro = request.form.get('tipo_filtro') 
        valor_raw = request.form.get('valor', '')
        valor = valor_raw.strip().lower()
        filtro_nombre = valor

        todos_los_pedidos = Pedido.query.all()

        for pedido in todos_los_pedidos:
            # weekday() devuelve 0 para Lunes, 6 para Domingo
            nombre_dia_pedido = dias_es.get(pedido.fecha.weekday())
            # month devuelve 1 para Enero, 12 para Diciembre
            nombre_mes_pedido = meses_es.get(pedido.fecha.month)

            if tipo_filtro == 'dia' and valor == nombre_dia_pedido:
                resultados.append(pedido)
                total_acumulado += float(pedido.total)
            
            elif tipo_filtro == 'mes' and valor == nombre_mes_pedido:
                resultados.append(pedido)
                total_acumulado += float(pedido.total)

    return render_template('ventas/reportes.html', 
                           pedidos=resultados, 
                           total=total_acumulado,
                           filtro=filtro_nombre)

@ventas.route('/detalle/<int:id_pedido>')
def detalle(id_pedido):
    pedido = Pedido.query.get_or_404(id_pedido)
    # Se asume que en models.py existe una relación o se filtran los detalles manualmente
    detalles = DetallePedido.query.filter_by(id_pedido=id_pedido).all()
    return render_template('ventas/detalle.html', pedido=pedido, detalles=detalles)