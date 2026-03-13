from flask import render_template, request, redirect, url_for, flash, session
from models import db, Cliente, Pedido, DetallePedido, Pizza
from forms import PizzaForm
from datetime import datetime
from sqlalchemy import extract
from . import pedidos 

@pedidos.route('/registro', methods=['GET', 'POST'])
def registro():
    form = PizzaForm()
    if 'carrito' not in session:
        session['carrito'] = []

    if request.method == 'POST':
        if 'agregar' in request.form:
            if form.tamano.data and form.num_pizzas.data:
                precios_base = {'Chica': 40, 'Mediana': 80, 'Grande': 120}
                precio_unitario = precios_base.get(form.tamano.data, 0)
                costo_ingredientes = len(form.ingredientes.data) * 10
                subtotal = (precio_unitario + costo_ingredientes) * form.num_pizzas.data
                
                nueva_pizza_item = {
                    'tamano': form.tamano.data,
                    'ingredientes': ", ".join(form.ingredientes.data),
                    'cantidad': form.num_pizzas.data,
                    'subtotal': float(subtotal)
                }
                
                carrito = session.get('carrito', [])
                carrito.append(nueva_pizza_item)
                session['carrito'] = carrito
                session.modified = True
                flash("Pizza agregada al detalle.")
            else:
                flash("Error: Selecciona tamaño y cantidad.")

        elif 'terminar' in request.form:
            carrito = session.get('carrito', [])
            if not carrito:
                flash("Error: El carrito está vacío.")
                return redirect(url_for('pedidos.registro'))

            nombre_cli = form.nombre.data or request.form.get('nombre')
            dir_cli = form.direccion.data or request.form.get('direccion')
            tel_cli = form.telefono.data or request.form.get('telefono')
            fecha_ped = form.fecha.data if form.fecha.data else datetime.now().date()

            try:
                pizza_ref = Pizza.query.get(1)
                if not pizza_ref:
                    pizza_ref = Pizza(id_pizza=1, tamano='Personalizada', ingredientes='Varios', precio=0.0)
                    db.session.add(pizza_ref)
                    db.session.flush()

                nuevo_cliente = Cliente(nombre=nombre_cli, direccion=dir_cli, telefono=tel_cli)
                db.session.add(nuevo_cliente)
                db.session.flush()

                total_venta = sum(item['subtotal'] for item in carrito)
                nuevo_pedido = Pedido(id_cliente=nuevo_cliente.id_cliente, fecha=fecha_ped, total=total_venta)
                db.session.add(nuevo_pedido)
                db.session.flush()

                for item in carrito:
                    detalle = DetallePedido(id_pedido=nuevo_pedido.id_pedido, id_pizza=pizza_ref.id_pizza, 
                                            cantidad=item['cantidad'], subtotal=item['subtotal'])
                    db.session.add(detalle)

                db.session.commit()
                flash(f"¡Compra finalizada! Total: ${total_venta}")
                session['carrito'] = []
                session.modified = True
                return redirect(url_for('pedidos.registro'))
            except Exception as e:
                db.session.rollback()
                flash(f"Error: {str(e)}")

    hoy = datetime.now().date()
    ventas_dia = Pedido.query.filter_by(fecha=hoy).all()
    total_dia = sum(v.total for v in ventas_dia)
    return render_template('index.html', form=form, carrito=session.get('carrito', []), ventas_dia=ventas_dia, total_dia=total_dia)

@pedidos.route('/ventas/reportes', methods=['GET', 'POST'])
def reportes():
    pedidos_resultados = []
    total_acumulado = 0
    filtro_nombre = "Ninguno"

    if request.method == 'POST':
        tipo = request.form.get('tipo_filtro')
        valor = request.form.get('valor', '').strip().lower()

        if tipo == 'dia':
            dias_dict = {'lunes': 0, 'martes': 1, 'miercoles': 2, 'jueves': 3, 'viernes': 4, 'sabado': 5, 'domingo': 6}
            dia_num = dias_dict.get(valor)
            if dia_num is not None:
                # Obtenemos todos y filtramos por el día de la semana (0-6)
                todos = Pedido.query.all()
                pedidos_resultados = [p for p in todos if p.fecha.weekday() == dia_num]
                filtro_nombre = valor.capitalize()
            else:
                flash("Día inválido. Use: Lunes, Martes, etc.")

        elif tipo == 'mes':
            meses_dict = {'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4, 'mayo': 5, 'junio': 6, 
                          'julio': 7, 'agosto': 8, 'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12}
            mes_num = meses_dict.get(valor)
            if mes_num:
                pedidos_resultados = Pedido.query.filter(extract('month', Pedido.fecha) == mes_num).all()
                filtro_nombre = valor.capitalize()
            else:
                flash("Mes inválido. Use: Enero, Febrero, etc.")

        total_acumulado = sum(p.total for p in pedidos_resultados)

    return render_template('reportes.html', pedidos=pedidos_resultados, total=total_acumulado, filtro=filtro_nombre)

@pedidos.route('/ventas/detalle/<int:id_pedido>')
def detalle(id_pedido):
    pedido = Pedido.query.get_or_404(id_pedido)
    detalles = DetallePedido.query.filter_by(id_pedido=id_pedido).all()
    return render_template('detalle.html', pedido=pedido, detalles=detalles)

@pedidos.route('/quitar/<int:index>')
def quitar(index):
    carrito = session.get('carrito', [])
    if 0 <= index < len(carrito):
        carrito.pop(index)
        session['carrito'] = carrito
        session.modified = True
    return redirect(url_for('pedidos.registro'))