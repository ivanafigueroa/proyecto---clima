# -*- coding: utf-8 -*-
#
# Este código utiliza la librería 'requests', distribuida bajo la licencia Apache 2.0.
# Puedes encontrar más detalles sobre la licencia Apache 2.0 aquí:
# https://www.apache.org/licenses/LICENSE-2.0
#

import requests
import time
import os # Importamos la librería os para acceder a variables de entorno

# 1. Memoria persistente (Caché) fuera de la función
cache_clima = {}

# Definir URLs base para las APIs, recuperándolas de variables de entorno o usando valores por defecto
GEOCODING_API_BASE_URL = os.getenv("GEOCODING_API_BASE_URL", "https://geocoding-api.open-meteo.com/v1")
WEATHER_API_BASE_URL = os.getenv("WEATHER_API_BASE_URL", "https://api.open-meteo.com/v1")

def obtener_clima():
    """
    Obtiene y muestra la temperatura actual de una ciudad, utilizando una caché 
    local para optimizar el rendimiento y evitar saturar la API.
    
    Parámetros:
        Ninguno (Solicita la ciudad por terminal).
        
    Retorna:
        None: Imprime el resultado directamente en consola.
        
    Estrategia de Caché:
        Almacena resultados por 1 hora (3600 segundos) antes de invalidarlos.
    """
    
    # Solicitar y limpiar el nombre de la ciudad
    ciudad_input = input("Ingresa el nombre de la ciudad: ").strip()
    ciudad = ciudad_input.lower()

    if not ciudad:
        print("Error: El nombre de la ciudad no puede estar vacío.")
        return

    # 2. Paso de Recuperación: Verificar si los datos ya existen y son recientes
    if ciudad in cache_clima:
        datos_guardados = cache_clima[ciudad]
        # Validar si han pasado menos de 3600 segundos (1 hora)
        if time.time() - datos_guardados["timestamp"] < 3600:
            print(f"\n--- [CACHÉ] Recuperando datos locales para: {ciudad_input} ---")
            print(f"Temperatura actual: {datos_guardados["temp"]}°C")
            print(f"Búsqueda realizada hace: {int(time.time() - datos_guardados["timestamp"])} segundos.")
            return

    try:
        # Paso 1: Geocodificación (Nombre -> Coordenadas)
        geo_url = f"{GEOCODING_API_BASE_URL}/search?name={ciudad}&count=1&language=es&format=json"
        geo_res = requests.get(geo_url, timeout=10)
        geo_res.raise_for_status()
        geo_data = geo_res.json()

        if not geo_data.get("results"):
            print(f"No se encontró la ciudad: {ciudad_input}. Por favor, verifica el nombre.")
            return

        lat = geo_data["results"][0]["latitude"]
        lon = geo_data["results"][0]["longitude"]
        nombre_oficial = geo_data["results"][0]["name"]

        # Paso 2: Consulta de Clima a Open-Meteo
        clima_url = f"{WEATHER_API_BASE_URL}/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        respuesta = requests.get(clima_url, timeout=10)
        respuesta.raise_for_status()

        datos_clima = respuesta.json()
        temperatura = datos_clima["current_weather"]["temperature"]

        # 3. Paso de Guardado: Registrar en la caché con marca de tiempo
        cache_clima[ciudad] = {
            "temp": temperatura,
            "timestamp": time.time()
        }

        print(f"\nLa temperatura actual en {nombre_oficial} es: {temperatura}°C")

    except requests.exceptions.ConnectionError:
        print("Error de conexión: No se pudo conectar a los servicios de clima. Por favor, revisa tu conexión a internet o intenta de nuevo más tarde.")
    except requests.exceptions.RequestException:
        print("Error al obtener datos: Hubo un problema al comunicarse con los servicios de clima. Es posible que el servicio no esté disponible o que la solicitud no sea válida.")
    except KeyError:
        print("Error en los datos: No se pudo procesar la información recibida de los servicios de clima. Intenta con otra ciudad o más tarde.")
    except Exception as e:
        # Error genérico para cualquier otra excepción inesperada
        print("Ocurrió un problema inesperado al obtener el clima. Por favor, intenta de nuevo.")

if __name__ == "__main__":
    while True:
        obtener_clima()
        continuar = input("¿Quieres buscar otra ciudad? (s/n): ").lower()
        if continuar != 's':
            break