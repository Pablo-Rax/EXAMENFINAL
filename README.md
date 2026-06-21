# 📚 Catálogo de Libros - Plataforma de Servicios Distribuidos

## ðŸ“ 1. DescripciÃ³n del Proyecto
Esta plataforma es una soluciÃ³n distribuida para gestionar un catÃ¡logo de libros en un entorno de microservicios.

El sistema estÃ¡ diseÃ±ado para separar responsabilidades entre servicios web, permitiendo consultas REST para operaciones CRUD de libros y consultas/mutaciones flexibles a travÃ©s de GraphQL.

---

## ðŸ—ï¸ 2. Arquitectura General del Sistema

El ecosistema estÃ¡ construido bajo el patrÃ³n de **Sistemas Distribuidos Modulares**, aislando las responsabilidades del negocio en contenedores independientes que se ejecutan sobre una red interna virtualizada. 

[ CLIENTE WEB (Front-end SPA) ] 
                 â”‚
                 â–¼ (Puerto 80: TrÃ¡fico HTTP)
     [ API GATEWAY (Traefik) ]
                 â”‚
  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
  â”‚ (Path /auth) â”‚ (Path /rest) â”‚ (Path /graphql)
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚   Auth    â”‚  â”‚ CatÃ¡logo  â”‚  â”‚ AnalÃ­tica â”‚
â”‚  Service  â”‚  â”‚ REST API  â”‚  â”‚  GraphQL  â”‚
â””â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”˜  â””â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”˜  â””â”€â”€â”€â”€â”€â”¬â”€â”€â”€â”€â”€â”˜
â”‚              â”‚              â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¼â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
â–¼
[ REPOSITORIO DE DATOS ]
(MySQL 8.0)

### Componentes de la Infraestructura
* **Capa de PresentaciÃ³n (Frontend):** Interfaz de usuario construida como una **SPA (Single Page Application)** utilizando HTML5 estructurado, CSS3 con esteroides estÃ©ticos de **Bootstrap 5**, y un motor dinÃ¡mico en **JavaScript AsÃ­ncrono** nativo (`async/await` y API Fetch) que actualiza la pantalla en tiempo real sin recargar el navegador.
* **API Gateway (Traefik):** ActÃºa como el Ãºnico punto de contacto pÃºblico del sistema. Administra el enrutamiento inteligente analizando los prefijos de las URLs entrantes para dirigir el trÃ¡fico de manera segura a la red interna de Docker (`cereria-network`).
* **Microservicio de AutenticaciÃ³n (`auth-service`):** Desarrollado en FastAPI. Valida las credenciales de los empleados y emite pasaportes de seguridad criptogrÃ¡ficos basados en el estÃ¡ndar **JWT (JSON Web Tokens)** con algoritmo `HS256`.
* **Microservicio de CatÃ¡logo (`rest-service`):** Desarrollado en FastAPI. Encargado de las operaciones CRUD del catÃ¡logo de libros utilizando un diseÃ±o RESTful tradicional.
* **Microservicio GraphQL (`graphql-service`):** Desarrollado en FastAPI con **Strawberry**. Permite consultas y mutaciones flexibles para buscar libros, crear registros y actualizar el año de publicación desde un solo endpoint.
* **Capa de Persistencia (MySQL 8.0):** Base de datos relacional centralizada para almacenar informaciÃ³n del catÃ¡logo de libros.

---

## ðŸš€ 3. Instrucciones para Ejecutar con Docker

Sigue estos pasos lÃ³gicos para compilar, configurar y levantar toda la infraestructura del sistema en cualquier entorno local en cuestiÃ³n de segundos:

### Paso 1: Clonar y posicionarse en el proyecto
Abre tu terminal favorita, clona el repositorio o ingresa directamente a la carpeta raÃ­z del proyecto:
```bash
cd "Ruta/De/Tu/Proyecto/Proyecto Final"
docker-compose up -d --build
docker-compose ps

Mapeo de Puertos Locales de la Red
Tras levantar los contenedores, el API Gateway expone y centraliza los accesos en las siguientes direcciones:

Panel Web del Frontend: http://localhost (Puerto default 80)

Gestor de Base de Datos (phpMyAdmin): http://localhost:8085

Entorno de Pruebas GraphQL (Strawberry Playground): http://localhost/graphql

ðŸ“¦ 4. Endpoints del Microservicio REST (CatÃ¡logo de Libros)
GET	/rest/api/v1/rest/libros
POST	/rest/api/v1/rest/libros
PUT	/rest/api/v1/rest/libros/{id}
DELETE	/rest/api/v1/rest/libros/{id}

5. Queries y Mutations del Microservicio GraphQL (Strawberry)
Este microservicio expone operaciones de catÃ¡logo de libros desde un Ãºnico endpoint (/graphql).

ðŸ” Queries (Consultas de Lectura de Datos)
A. ver_libros
query {
    ver_libros {
        ID_libro
        titulo
        autor
        ano_publicacion
    }
}
B. buscar_libros_por_autor
query {
    buscar_libros_por_autor(autor: "Gabriel") {
        ID_libro
        titulo
        autor
        ano_publicacion
    }
}

ðŸ”§ Mutations (Operaciones de Escritura)
A. crear_libro
mutation {
    crear_libro(titulo: "Cien Años de Soledad", autor: "Gabriel García Márquez", ano_publicacion: 1967) {
        success
        message
    }
}
B. actualizar_ano_publicacion_libro
mutation {
    actualizar_ano_publicacion_libro(id_libro: 1, ano_publicacion: 2024) {
        success
        message
    }
}
ðŸ‘¥ 6. Usuarios y Credenciales de Prueba
Para interactuar de forma inmediata con las capas protegidas del sistema (escribir en REST o mutar en GraphQL), se ha inyectado un set de datos inicial (Seeding) en el contenedor de MySQL con el siguiente usuario operativo:

Nombre de Usuario (Login): carlos_encargado1

ContraseÃ±a Base: 123456

Rol del Sistema: Gestor de CatÃ¡logo de Libros / Usuario de Servicios API
