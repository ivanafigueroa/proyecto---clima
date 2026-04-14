import requests

def test_conexion():
    url = "https://api.open-meteo.com/v1/forecast?latitude=14.90&longitude=-92.26&current_weather=true"
    print("Iniciando prueba de conexión...")
    try:
        r = requests.get(url)
        if r.status_code == 200:
            print("Prueba EXITOSA: La API responde correctamente.")
            return True
        else:
            print(f"Prueba FALLIDA: Código de estado {r.status_code}")
            return False
    except:
        print("Prueba FALLIDA: Error de red.")
        return False

if __name__ == "__main__":
    test_conexion()