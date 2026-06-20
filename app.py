from flask import Flask, request, jsonify
from pymongo import MongoClient
from bson.objectid import ObjectId
from flask_cors import CORS # <-- Importa CORS
import os

app = Flask(__name__)
CORS(app)

# --- CONFIGURACIÓN DE MONGODB ---
# IMPORTANTE: Reemplaza esta URI con la de tu clúster de Atlas.
# Debe verse algo como: "mongodb+srv://<usuario>:<password>@cluster0.mongodb.net/?retryWrites=true&w=majority"
MONGO_URI = os.environ.get("MONGO_URI")

try:
    client = MongoClient(MONGO_URI)
    # Seleccionamos la base de datos y la colección que aparecen en tu imagen
    db = client['Vercel']
    coleccion_productos = db['Productos']
    print("¡Conexión exitosa a MongoDB!")
except Exception as e:
    print(f"Error al conectar a MongoDB: {e}")

# --- FUNCIÓN AUXILIAR ---
# MongoDB guarda los IDs como objetos 'ObjectId'. Esta función los convierte a texto 
# para que no haya problemas al enviarlos como JSON.
def parse_producto(producto):
    producto['_id'] = str(producto['_id'])
    return producto

# --- RUTAS DE LA API ---

# 1. Obtener todos los productos (Método GET)
@app.route('/productos', methods=['GET'])
def obtener_productos():
    try:
        # Busca todos los documentos en la colección
        productos = list(coleccion_productos.find())
        # Formatea cada producto para convertir el ObjectId
        productos_formateados = [parse_producto(p) for p in productos]
        
        return jsonify(productos_formateados), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 2. Agregar uno o varios productos (Método POST)
@app.route('/productos', methods=['POST'])
def agregar_producto():
    try:
        datos = request.json
        
        # Verificamos si es una lista (como tu JSON) o un solo objeto
        if isinstance(datos, list):
            resultado = coleccion_productos.insert_many(datos)
            return jsonify({
                "mensaje": f"{len(resultado.inserted_ids)} productos insertados correctamente."
            }), 201
        else:
            resultado = coleccion_productos.insert_one(datos)
            return jsonify({
                "mensaje": "Producto insertado correctamente.", 
                "id": str(resultado.inserted_id)
            }), 201
            
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "mensaje": "API Flask funcionando",
        "rutas": ["/productos"]
    }), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)
