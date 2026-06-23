# App Ranking Gaming

Aplicación web desarrollada con **Python, Flask, MongoDB y Redis** para gestionar jugadores, registrar puntajes y visualizar un ranking gaming en tiempo real.

## Descripción

Este proyecto permite administrar jugadores de distintos videojuegos y mostrar un ranking actualizado. Utiliza MongoDB para almacenar la información de los jugadores y Redis para manejar el contador de visitas, usuarios conectados y puntajes del ranking.

## Tecnologías utilizadas

- Python
- Flask
- Flask-SocketIO
- MongoDB
- Redis
- HTML
- CSS
- JavaScript
- Gevent

## Funcionalidades principales

- Registro de jugadores.
- Edición y eliminación de jugadores.
- Visualización de ranking de jugadores.
- Incremento de puntajes.
- Actualización del ranking en tiempo real mediante Socket.IO.
- Contador de visitas.
- Conteo básico de usuarios en línea.
- Simulación automática de puntajes.

## Estructura del proyecto

```txt
app-ranking-gaming/
├── app.py
├── models.py
├── seed.py
├── simulacion.py
├── requirements.txt
├── .env.example
├── static/
│   ├── css/
│   ├── img/
│   └── js/
└── templates/
```

## Requisitos previos

Antes de ejecutar el proyecto debes tener instalado:

- Python 3
- MongoDB
- Redis

## Instalación

1. Clonar el repositorio:

```bash
git clone https://github.com/SantyMzs/app-ranking-gaming.git
cd app-ranking-gaming
```

2. Crear y activar un entorno virtual:

```bash
python -m venv venv
venv\Scripts\activate
```

3. Instalar dependencias:

```bash
pip install -r requirements.txt
```

4. Crear un archivo `.env` tomando como base `.env.example` si se desea usar configuración personalizada.

## Ejecución

1. Asegurarse de que MongoDB y Redis estén activos.

2. Ejecutar la aplicación:

```bash
python app.py
```

3. Abrir en el navegador:

```txt
http://127.0.0.1:5000
```

## Cargar datos de prueba

Para insertar jugadores de ejemplo:

```bash
python seed.py
```

## Simulación de puntajes

Para simular incrementos automáticos de puntaje:

```bash
python simulacion.py
```

También se pueden configurar variables de entorno como:

```txt
SIM_URL=http://127.0.0.1:5000
SIM_INTERVAL=0.5
SIM_STEPS=20
REDIS_URL=redis://localhost:6379/0
```

## Autor

**Santiago Ignacio Mejia Barrancos**  
Estudiante de Informática - Universidad Mayor de San Andrés
