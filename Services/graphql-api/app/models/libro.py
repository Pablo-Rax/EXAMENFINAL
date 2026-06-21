from sqlalchemy import Column, Integer, String
from app.database.connection import Base

class Libro(Base):
    __tablename__ = "libros"

    ID_libro = Column(Integer, primary_key=True, index=True, autoincrement=True)
    titulo = Column(String(200), nullable=False)
    autor = Column(String(150), nullable=False)
    ano_publicacion = Column(Integer, nullable=False)
