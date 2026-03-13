from flask import Flask, render_template, redirect, url_for
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from config import DevelopmentConfig
from models import db

# Importación de Blueprints
from pedidos.routes import pedidos
from ventas.routes import ventas

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

# Inicialización de extensiones
db.init_app(app)
migrate = Migrate(app, db)
csrf = CSRFProtect(app)

# Registro de Blueprints
app.register_blueprint(pedidos, url_prefix='/pedidos')
app.register_blueprint(ventas, url_prefix='/ventas')

@app.route("/", methods=['GET'])
@app.route("/index")
def index():
    # CORRECCIÓN: Redirigimos a la ruta del blueprint de pedidos
    # donde sí se crea el objeto 'form'
    return redirect(url_for('pedidos.registro'))

if __name__ == '__main__':
    app.run()