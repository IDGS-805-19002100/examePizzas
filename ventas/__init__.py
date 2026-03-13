from flask import Blueprint

# Definimos el blueprint para ventas y reportes
ventas = Blueprint('ventas', __name__)

from . import routes