from gevent import monkey
monkey.patch_all()
from flask import Flask, render_template, request, redirect, url_for, abort
from pymongo import MongoClient
from bson.objectid import ObjectId
import redis as redis_lib
from flask_socketio import SocketIO, emit
import os

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")

# --- CONFIGURACIÓN DE PYMONGO ---
client = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017/"))
db_mongo = client[os.environ.get("MONGO_DB", "gaming")] 
jugadores_col = db_mongo.jugadores 


# --- CONFIGURACIÓN DE PYMONGO CON MONGO ATLAS ---
# uri = ""
# client = MongoClient(uri)
# db_mongo = client["gaming"] 
# jugadores_col = db_mongo.jugadores

# Ingresa en message queue tu Url de redis ej: redis://default:password@host:port
socketio = SocketIO(
    app,
    cors_allowed_origins='*',
    # message_queue='',
    async_mode='gevent'
)

# --- CONFIGURACIÓN DE REDIS (Local) ---
redis = redis_lib.from_url(os.environ.get("REDIS_URL", "redis://localhost:6379/0"), decode_responses=True)

# --- CONFIGURACIÓN DE REDIS CON REDIS CLOUD ---
# url = ""
# redis = redis_lib.from_url(url, decode_responses=True)

@app.route("/")
def home():
    # Incrementa el contador global de visitas (String)
    redis.incr("visitas")
    visitas = redis.get("visitas")
    
    # Registra IP con expiración de 30s para conteo de usuarios online
    ip = request.remote_addr
    redis.set(f"online:{ip}", 1, ex=30)
    usuarios_online = len(redis.keys("online:*"))

    # Recupera el ranking completo del Sorted Set (ZSET) de mayor a menor
    ranking = redis.zrevrange("ranking", 0, -1, withscores=True)
    return render_template("ranking.html", ranking=ranking, visitas=visitas, usuarios_online=usuarios_online)

@app.route("/jugadores")
def jugadores():
    lista_jugadores = list(jugadores_col.find())
    return render_template("jugadores.html", jugadores=lista_jugadores)

@app.route("/jugadores/ascendente")
def jugadores_ascendente():
    lista_jugadores = list(jugadores_col.find())
    for jugador in lista_jugadores:
        jugador["puntaje"] = int(redis.zscore("ranking", jugador["nickname"]) or 0)
    lista_jugadores.sort(key=lambda j: j["puntaje"], reverse=False)
    return render_template("jugadores.html", jugadores=lista_jugadores, orden_asc=True)

@app.route("/jugadores/puntaje/<id>")
def sumar_puntaje_jugador(id):
    jugador = jugadores_col.find_one({"_id": ObjectId(id)})
    if not jugador:
        abort(404)

    nickname = jugador["nickname"]
    redis.zincrby("ranking", 10, nickname)

    updated_ranking = redis.zrevrange("ranking", 0, -1, withscores=True)
    socketio.emit('update_ranking', {'ranking': updated_ranking})

    return redirect(url_for("jugadores"))

@app.route("/jugadores/agregar", methods=["GET", "POST"])
def agregar_jugador():
    if request.method == "POST":
        nombre = request.form["nombre"]
        nickname = request.form["nickname"]
        juego = request.form["juego"]

        nuevo_jugador = {
            "nombre": nombre, 
            "nickname": nickname,
            "juego": juego
        }
        result = jugadores_col.insert_one(nuevo_jugador)
        player_id = str(result.inserted_id)

        # Almacena el perfil del jugador en un Hash (HSET)
        redis.hset(f"player:{player_id}", mapping={
            "nombre": nombre, 
            "nickname": nickname,
            "juego": juego
        })
        # Inicializa al jugador en el ranking con puntaje 0 (ZSET)
        redis.zadd("ranking", {nickname: 0})
        
        updated_ranking = redis.zrevrange("ranking", 0, -1, withscores=True)
        socketio.emit('update_ranking', {'ranking': updated_ranking})

        return redirect(url_for("jugadores"))
    return render_template("agregar_jugador.html")

@app.route("/jugadores/editar/<id>", methods=["GET", "POST"])
def editar_jugador(id):
    jugador = jugadores_col.find_one({"_id": ObjectId(id)})
    if not jugador:
        abort(404)

    if request.method == "POST":
        antiguo_nickname = jugador["nickname"]
        nuevo_nombre = request.form["nombre"]
        nuevo_nickname = request.form["nickname"]
        nuevo_juego = request.form["juego"]

        jugadores_col.update_one(
            {"_id": ObjectId(id)},
            {"$set": {
                "nombre": nuevo_nombre, 
                "nickname": nuevo_nickname,
                "juego": nuevo_juego
            }}
        )

        # Mantiene el puntaje actual al cambiar el nickname en el ranking
        score = redis.zscore("ranking", antiguo_nickname) or 0
        redis.zrem("ranking", antiguo_nickname) # Elimina el miembro antiguo
        redis.zadd("ranking", {nuevo_nickname: score}) # Agrega el nuevo miembro

        # Actualiza los datos del perfil en el Hash
        redis.hset(f"player:{id}", mapping={
            "nombre": nuevo_nombre, 
            "nickname": nuevo_nickname,
            "juego": nuevo_juego
        })
        
        updated_ranking = redis.zrevrange("ranking", 0, -1, withscores=True)
        socketio.emit('update_ranking', {'ranking': updated_ranking})

        return redirect(url_for("jugadores"))

    return render_template("editar_jugador.html", jugador=jugador)

@app.route("/jugadores/eliminar/<id>")
def eliminar_jugador(id):
    jugador = jugadores_col.find_one({"_id": ObjectId(id)})
    if not jugador:
        abort(404)
        
    nickname = jugador["nickname"]
    jugadores_col.delete_one({"_id": ObjectId(id)})

    # Elimina al jugador del ranking (ZSET) y borra su Hash de perfil
    redis.zrem("ranking", nickname)
    redis.delete(f"player:{id}")
    
    updated_ranking = redis.zrevrange("ranking", 0, -1, withscores=True)
    socketio.emit('update_ranking', {'ranking': updated_ranking})

    return redirect(url_for("jugadores"))

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True, log_output=True)

