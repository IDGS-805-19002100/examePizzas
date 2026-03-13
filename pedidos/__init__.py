from flask import Blueprint

# Definimos el blueprint para pedidos
pedidos = Blueprint('pedidos', __name__)

# Importamos las rutas para que se registren en el blueprint
from . import routes