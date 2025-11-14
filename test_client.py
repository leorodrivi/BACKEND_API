import requests

BASE_URL = 'http://localhost:8000'

def probar_api():
    print("=== CREAR NOTA ===")
    nueva_nota = {
        'titulo': 'Mi primera nota FastAPI',
        'contenido': 'Este es el contenido de mi primera nota en FastAPI'
    }
    
    response = requests.post(f'{BASE_URL}/notas', json=nueva_nota)
    print(f"Crear: {response.status_code}")
    print(f"Respuesta: {response.json()}")
    
    if response.status_code == 201:
        nota_creada = response.json()
        nota_id = nota_creada['id']
        
        print("\n=== OBTENER TODAS LAS NOTAS ===")
        response = requests.get(f'{BASE_URL}/notas')
        print(f"Obtener todas: {response.status_code}")
        print(f"Notas: {response.json()}")
        
        print(f"\n=== OBTENER NOTA {nota_id} ===")
        response = requests.get(f'{BASE_URL}/notas/{nota_id}')
        print(f"Obtener específica: {response.status_code}")
        print(f"Nota: {response.json()}")
        
        print(f"\n=== ACTUALIZAR NOTA {nota_id} ===")
        actualizacion = {
            'titulo': 'Nota actualizada FastAPI',
            'contenido': 'Contenido modificado en FastAPI'
        }
        response = requests.put(f'{BASE_URL}/notas/{nota_id}', json=actualizacion)
        print(f"Actualizar: {response.status_code}")
        print(f"Respuesta: {response.json()}")
        
        print(f"\n=== ELIMINAR NOTA {nota_id} ===")
        response = requests.delete(f'{BASE_URL}/notas/{nota_id}')
        print(f"Eliminar: {response.status_code}")
        print(f"Respuesta: {response.json()}")

if __name__ == '__main__':
    probar_api()