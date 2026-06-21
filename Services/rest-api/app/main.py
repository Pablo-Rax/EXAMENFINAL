from fastapi import FastAPI
from routers import libro_router
from fastapi.middleware.cors import CORSMiddleware
from database.connection import engine, Base
from sqlalchemy import text
import models.libro

app = FastAPI(
    title="API REST de Libros",
    root_path="/rest",
    docs_url="/docs",
    openapi_url="/openapi.json"
)
app.include_router(libro_router.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    with engine.begin() as conn:
        conn.execute(text(
            """
            CREATE TABLE IF NOT EXISTS libros (
                ID_libro INT AUTO_INCREMENT PRIMARY KEY,
                titulo VARCHAR(200) NOT NULL,
                autor VARCHAR(150) NOT NULL,
                ano_publicacion INT NOT NULL
            )
            """
        ))
        result = conn.execute(text(
            "SELECT COUNT(*) as count FROM information_schema.COLUMNS "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'libros' "
            "AND COLUMN_NAME = 'ano_publicacion'"
        ))
        if result.scalar_one() == 0:
            conn.execute(text(
                "ALTER TABLE libros ADD COLUMN ano_publicacion INT NOT NULL DEFAULT 0"
            ))
    Base.metadata.create_all(bind=engine)

@app.get("/", tags=["Raíz"])
def leer_raiz():
    return {
        "status": "Online",
        "proyecto": "Catálogo de Libros",
        "mensaje": "Microservicio REST de libros conectado exitosamente"
    }
