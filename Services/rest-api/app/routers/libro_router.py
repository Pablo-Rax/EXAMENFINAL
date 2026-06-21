from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import text
import jwt

from database.connection import get_db

router = APIRouter(prefix="/api/v1/rest", tags=["Libros"])

security = HTTPBearer()

class LibroBaseSchema(BaseModel):
    titulo: str = Field(..., max_length=200, description="Título del libro")
    autor: str = Field(..., max_length=150, description="Autor del libro")
    ano_publicacion: int = Field(..., ge=0, description="Año de publicación del libro")

class LibroResponseSchema(LibroBaseSchema):
    ID_libro: int

    class Config:
        from_attributes = True


def verificar_token_jwt(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, "SECRET_KEY", algorithms=["HS256"])
        return payload
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido, expirado o alterado"
        )


@router.post("/libros", status_code=status.HTTP_201_CREATED)
def crear_libro(p: LibroBaseSchema, db: Session = Depends(get_db), usuario=Depends(verificar_token_jwt)):
    sql = text("INSERT INTO libros (titulo, autor, ano_publicacion) VALUES (:t, :a, :y)")
    db.execute(sql, {"t": p.titulo, "a": p.autor, "y": p.ano_publicacion})
    db.commit()
    return {"message": "Libro guardado con éxito en la base de datos"}


@router.get("/libros", response_model=list[LibroResponseSchema])
def listar_libros(db: Session = Depends(get_db)):
    sql = text("SELECT ID_libro, titulo, autor, ano_publicacion FROM libros")
    result = db.execute(sql).fetchall()
    return [dict(row._mapping) for row in result]


@router.put("/libros/{id}")
def actualizar_libro(id: int, p: LibroBaseSchema, db: Session = Depends(get_db), usuario=Depends(verificar_token_jwt)):
    verificar = db.execute(text("SELECT ID_libro FROM libros WHERE ID_libro = :id"), {"id": id}).fetchone()
    if not verificar:
        raise HTTPException(status_code=404, detail=f"Error: El libro con ID {id} no existe en la base de datos")

    sql = text("UPDATE libros SET titulo = :t, autor = :a, ano_publicacion = :y WHERE ID_libro = :id")
    db.execute(sql, {"t": p.titulo, "a": p.autor, "y": p.ano_publicacion, "id": id})
    db.commit()
    return {"message": f"Libro con ID {id} actualizado correctamente"}


@router.delete("/libros/{id}")
def eliminar_libro(id: int, db: Session = Depends(get_db), usuario=Depends(verificar_token_jwt)):
    verificar = db.execute(text("SELECT ID_libro FROM libros WHERE ID_libro = :id"), {"id": id}).fetchone()
    if not verificar:
        raise HTTPException(status_code=404, detail=f"Error: No se puede eliminar. El libro con ID {id} no existe")

    sql = text("DELETE FROM libros WHERE ID_libro = :id")
    db.execute(sql, {"id": id})
    db.commit()
    return {"message": f"Libro con ID {id} eliminado con éxito"}
