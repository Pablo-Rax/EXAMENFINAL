from strawberry.fastapi import GraphQLRouter
import strawberry
from typing import List
from sqlalchemy import text
from app.database.connection import get_db

@strawberry.type
class LibroGraphQLType:
    ID_libro: int
    titulo: str
    autor: str
    ano_publicacion: int

@strawberry.type
class MutationResponse:
    success: bool
    message: str


@strawberry.type
class Query:

    @strawberry.field
    def ver_libros(self) -> List[LibroGraphQLType]:
        db = next(get_db())
        sql = text("SELECT ID_libro, titulo, autor, ano_publicacion FROM libros")
        result = db.execute(sql).fetchall()
        return [LibroGraphQLType(**row._mapping) for row in result]

    @strawberry.field
    def buscar_libros_por_autor(self, autor: str) -> List[LibroGraphQLType]:
        db = next(get_db())
        sql = text("SELECT ID_libro, titulo, autor, ano_publicacion FROM libros WHERE autor LIKE :autor")
        result = db.execute(sql, {"autor": f"%{autor}%"}).fetchall()
        return [LibroGraphQLType(**row._mapping) for row in result]


@strawberry.type
class Mutation:

    @strawberry.mutation
    def crear_libro(self, titulo: str, autor: str, ano_publicacion: int) -> MutationResponse:
        if ano_publicacion < 0:
            return MutationResponse(success=False, message="El año de publicación no puede ser negativo")

        db = next(get_db())
        try:
            sql = text("INSERT INTO libros (titulo, autor, ano_publicacion) VALUES (:t, :a, :y)")
            db.execute(sql, {"t": titulo, "a": autor, "y": ano_publicacion})
            db.commit()
            return MutationResponse(success=True, message="Libro registrado con éxito vía GraphQL")
        except Exception as e:
            db.rollback()
            return MutationResponse(success=False, message=f"Error al registrar el libro: {str(e)}")

    @strawberry.mutation
    def actualizar_ano_publicacion_libro(self, id_libro: int, ano_publicacion: int) -> MutationResponse:
        if ano_publicacion < 0:
            return MutationResponse(success=False, message="El año de publicación no puede ser menor a 0")

        db = next(get_db())
        try:
            verificar = db.execute(text("SELECT ID_libro FROM libros WHERE ID_libro = :id"), {"id": id_libro}).fetchone()
            if not verificar:
                return MutationResponse(success=False, message=f"El libro con ID {id_libro} no existe")

            sql = text("UPDATE libros SET ano_publicacion = :y WHERE ID_libro = :id")
            db.execute(sql, {"y": ano_publicacion, "id": id_libro})
            db.commit()
            return MutationResponse(success=True, message=f"Año de publicación del libro {id_libro} actualizado exitosamente a {ano_publicacion}")
        except Exception as e:
            db.rollback()
            return MutationResponse(success=False, message=f"Error al actualizar el año de publicación: {str(e)}")


schema = strawberry.Schema(query=Query, mutation=Mutation, auto_camel_case=False)
router = GraphQLRouter(schema)
