from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import sqlite3
from contextlib import contextmanager

app = FastAPI(
    title="API de Notas",
    description="API para gestión de notas con FastAPI",
    version="1.0.0"
)

# Modelos Pydantic
class NotaBase(BaseModel):
    titulo: str
    contenido: str

class NotaCreate(NotaBase):
    pass

class NotaUpdate(BaseModel):
    titulo: Optional[str] = None
    contenido: Optional[str] = None

class Nota(NotaBase):
    id: int
    fecha_creacion: datetime
    fecha_actualizacion: datetime
    activa: bool

    class Config:
        from_attributes = True

# Conexión a la base de datos
@contextmanager
def get_db():
    conn = sqlite3.connect('notas.db')
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Inicializar la base de datos"""
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS notas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                contenido TEXT NOT NULL,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                activa BOOLEAN DEFAULT 1
            )
        ''')
        conn.commit()

# Inicializar BD al iniciar
@app.on_event("startup")
def startup():
    init_db()
    print("✅ Base de datos inicializada")

# Rutas de la API
@app.get("/")
def read_root():
    return {"message": "API de Notas con FastAPI funcionando"}

@app.get("/notas", response_model=List[Nota])
def obtener_notas(activas: bool = True):
    """Obtener todas las notas"""
    with get_db() as conn:
        if activas:
            notas = conn.execute(
                "SELECT * FROM notas WHERE activa = 1 ORDER BY fecha_actualizacion DESC"
            ).fetchall()
        else:
            notas = conn.execute(
                "SELECT * FROM notas ORDER BY fecha_actualizacion DESC"
            ).fetchall()
        
        return [dict(nota) for nota in notas]

@app.get("/notas/{nota_id}", response_model=Nota)
def obtener_nota(nota_id: int):
    """Obtener una nota específica por ID"""
    with get_db() as conn:
        nota = conn.execute(
            "SELECT * FROM notas WHERE id = ?", (nota_id,)
        ).fetchone()
        
        if not nota:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Nota no encontrada"
            )
        
        return dict(nota)

@app.post("/notas", response_model=Nota, status_code=status.HTTP_201_CREATED)
def crear_nota(nota: NotaCreate):
    """Crear una nueva nota"""
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO notas (titulo, contenido) VALUES (?, ?)",
            (nota.titulo, nota.contenido)
        )
        conn.commit()
        
        nueva_nota = conn.execute(
            "SELECT * FROM notas WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        
        return dict(nueva_nota)

@app.put("/notas/{nota_id}", response_model=Nota)
def actualizar_nota(nota_id: int, nota: NotaUpdate):
    """Actualizar una nota existente"""
    with get_db() as conn:
        # Verificar que la nota existe
        nota_existente = conn.execute(
            "SELECT * FROM notas WHERE id = ?", (nota_id,)
        ).fetchone()
        
        if not nota_existente:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Nota no encontrada"
            )
        
        # Construir query dinámica
        campos = []
        valores = []
        
        if nota.titulo is not None:
            campos.append("titulo = ?")
            valores.append(nota.titulo)
        
        if nota.contenido is not None:
            campos.append("contenido = ?")
            valores.append(nota.contenido)
        
        if campos:
            campos.append("fecha_actualizacion = CURRENT_TIMESTAMP")
            valores.append(nota_id)
            
            query = f"UPDATE notas SET {', '.join(campos)} WHERE id = ?"
            conn.execute(query, valores)
            conn.commit()
        
        # Devolver nota actualizada
        nota_actualizada = conn.execute(
            "SELECT * FROM notas WHERE id = ?", (nota_id,)
        ).fetchone()
        
        return dict(nota_actualizada)

@app.delete("/notas/{nota_id}")
def eliminar_nota(nota_id: int):
    """Eliminar una nota (borrado lógico)"""
    with get_db() as conn:
        resultado = conn.execute(
            "UPDATE notas SET activa = 0, fecha_actualizacion = CURRENT_TIMESTAMP WHERE id = ?",
            (nota_id,)
        )
        conn.commit()
        
        if resultado.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Nota no encontrada"
            )
        
        return {"message": "Nota eliminada exitosamente"}

@app.delete("/notas/{nota_id}/fisica")
def eliminar_nota_fisica(nota_id: int):
    """Eliminar una nota permanentemente"""
    with get_db() as conn:
        resultado = conn.execute(
            "DELETE FROM notas WHERE id = ?", (nota_id,)
        )
        conn.commit()
        
        if resultado.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Nota no encontrada"
            )
        
        return {"message": "Nota eliminada permanentemente"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)