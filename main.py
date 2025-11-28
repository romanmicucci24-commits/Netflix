import firebase_admin
from firebase_admin import credentials, firestore
from pydantic import BaseModel, Field 
from fastapi import FastAPI, HTTPException 
import uvicorn
import os 
from typing import Optional 

try:
    
    CREDENTIALS_FILE = "netflix-7da7d-firebase-adminsdk-fbsvc-e1c58b8296.json"

    if not os.path.exists(CREDENTIALS_FILE):
        raise FileNotFoundError(f"El archivo de credenciales '{CREDENTIALS_FILE}' no fue encontrado.")

    cred = credentials.Certificate(CREDENTIALS_FILE)
    if not firebase_admin._apps: 
        firebase_admin.initialize_app(cred)
    
    db = firestore.client()
    print("Conexión con Firebase Firestore establecida.")

except FileNotFoundError as e:
    print(f"Error crítico de inicialización: {e}")
 

except Exception as e:
    print(f"Error inesperado durante la inicialización de Firebase: {e}")
    

class Usuario(BaseModel):
    """Modelo basado en la colección 'Usuarios' de Firebase."""
    nombre: str
    apellido: str 
    edad: int
    email: str
    contraseña: str
    id_plan: Optional[int] = Field(default=0, alias="id plan")

class Pelicula(BaseModel):
    """Modelo para la colección 'pelicula'."""
    titulo: str
    director: str
    anio: int
    genero: str
    puntuacion: float = 0.0 

class LoginRequest(BaseModel):
    email: str
    contraseña: str

app = FastAPI(title="API de Películas con Firebase y FastAPI")

USUARIOS_SIMULADOS = {
    "usuario1@ejemplo.com": {"password_hash": "secreto123"},
    "admin@ejemplo.com": {"password_hash": "adminpass"}
}


@app.get("/usuarios")
async def obtener_usuarios():
    """Obtiene todos los documentos de la colección 'Usuarios'."""
    try:
  
        usuarios = db.collection("Usuarios").stream() 
        usuarios_list = [user.to_dict() for user in usuarios]
        return usuarios_list
    except Exception as e:
        print(f"Error al obtener usuarios: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor al consultar usuarios.")

@app.post("/usuarios", status_code=201)
async def crear_usuario(usuario: Usuario):
    """Crea un nuevo documento en la colección 'Usuarios'."""
    try:

        datos_usuario = usuario.model_dump(by_alias=True, exclude_none=True)
        doc_ref = db.collection("Usuarios").add(datos_usuario)
        doc_id = doc_ref[1].id
        return {
            "mensaje": "Usuario creado exitosamente",
            "id_documento": doc_id,
            "usuario": datos_usuario
        }
    except Exception as e:
        print(f"Error al crear usuario: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor al crear usuario.")


@app.get("/peliculas")
async def obtener_peliculas():
    """Obtiene todos los documentos de la colección 'pelicula' (según la imagen)."""
    try:
   
        peliculas = db.collection("peliculas").stream() 
        peliculas_list = [peliculas.to_dict() for peliculas in peliculas]
        return peliculas_list
    except Exception as e:
        print(f"Error al obtener películas: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor al consultar películas.")

@app.post("/peliculas", status_code=201)
async def crear_pelicula(pelicula: Pelicula):
    """Crea un nuevo documento en la colección 'pelicula' (según la imagen)."""
    try:
     
        doc_ref = db.collection("pelicula").add(pelicula.model_dump())
        doc_id = doc_ref[1].id 
        return {
            "mensaje": "Película subida exitosamente",
            "id_documento": doc_id,
            "pelicula": pelicula.model_dump()
        }
    except Exception as e:
        print(f"Error al crear película: {e}")
        raise HTTPException(status_code=500, detail="Error interno del servidor al crear película.")



@app.post("/login")
async def login_usuario(request: LoginRequest):
    """Simula el proceso de inicio de sesión con una BD simulada."""
    email = request.email
    password_ingresada = request.contraseña
    
    if email not in USUARIOS_SIMULADOS:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    usuario_db = USUARIOS_SIMULADOS[email]
    password_almacenada = usuario_db["password_hash"]
    
    if password_ingresada == password_almacenada:
        return {
            "mensaje": f"¡Login exitoso! Bienvenido, {email}",
            "logueado": True,
            "token_ejemplo": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
        }
    else:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

if __name__ == "__main__":
    print("\nIniciando servidor Uvicorn en http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)





