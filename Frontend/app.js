const API_BASE = "http://localhost";
let JWT_TOKEN = "";

const safeJson = async (response) => {
    try {
        return await response.json();
    } catch {
        return null;
    }
};

const mostrarMensaje = (text, colorClass = "text-light") => {
    const resultBox = document.getElementById('graphql-result');
    resultBox.className = `${colorClass} m-0 small`;
    resultBox.innerText = text;
};

// Autenticación
document.getElementById('login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const user = document.getElementById('username').value;
    const pass = document.getElementById('password').value;
    const alertBox = document.getElementById('login-alert');

    try {
        const response = await fetch(`${API_BASE}/auth/api/v1/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json; charset=UTF-8' },
            body: JSON.stringify({ nombre_usuario: user, contraseña: pass })
        });

        let data;
        if (response.status === 404 || response.status === 405) {
            const fallbackResponse = await fetch(`${API_BASE}/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json; charset=UTF-8' },
                body: JSON.stringify({ nombre_usuario: user, contraseña: pass })
            });
            if (!fallbackResponse.ok) throw new Error('Usuario o contraseña incorrectos');
            data = await fallbackResponse.json();
        } else {
            if (!response.ok) throw new Error('Usuario o contraseña incorrectos');
            data = await response.json();
        }

        JWT_TOKEN = data.access_token || data.token;
        document.getElementById('login-screen').classList.add('d-none');
        document.getElementById('main-panel').classList.remove('d-none');
        document.getElementById('user-badge').classList.remove('d-none');
        cargarLibrosREST();
    } catch (error) {
        alertBox.innerText = error.message;
        alertBox.classList.remove('d-none');
    }
});

// Funciones REST
async function cargarLibrosREST() {
    const tbody = document.getElementById('libros-table-body');
    try {
        const response = await fetch(`${API_BASE}/rest/api/v1/rest/libros`);
        if (!response.ok) throw new Error('No se pudieron leer los libros de la API REST');

        const libros = await response.json();
        tbody.innerHTML = '';

        if (!Array.isArray(libros) || libros.length === 0) {
            tbody.innerHTML = `<tr><td colspan="5" class="text-center text-muted">No hay libros registrados en la base de datos.</td></tr>`;
            return;
        }

        libros.forEach(libro => {
            tbody.innerHTML += `
                <tr>
                    <td><strong>${libro.ID_libro}</strong></td>
                    <td>${libro.titulo}</td>
                    <td>${libro.autor}</td>
                    <td>${libro.genero}</td>
                    <td>$${parseFloat(libro.precio || 0).toFixed(2)}</td>
                </tr>
            `;
        });
    } catch (error) {
        tbody.innerHTML = `<tr><td colspan="5" class="text-center text-danger">Error al conectar con el microservicio REST. Revisa la consola.</td></tr>`;
        console.error(error);
    }
}

// GraphQL helper
async function enviarGraphQL(queryObjeto) {
    const response = await fetch(`${API_BASE}/graphql`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${JWT_TOKEN}`
        },
        body: JSON.stringify(queryObjeto)
    });
    return await safeJson(response);
}

// Botón refrescar catálogo
document.getElementById('btn-refresh').addEventListener('click', cargarLibrosREST);

// Crear libro
document.getElementById('graphql-create-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const titulo = document.getElementById('new-title').value;
    const autor = document.getElementById('new-author').value;
    const genero = document.getElementById('new-genre').value;
    const precio = parseFloat(document.getElementById('new-price').value);

    mostrarMensaje('Registrando libro...', 'text-info');

    const query = {
        query: `
            mutation {
                crear_libro(titulo: "${titulo}", autor: "${autor}", genero: "${genero}", precio: ${precio}) {
                    success
                    message
                }
            }
        `
    };

    try {
        const res = await enviarGraphQL(query);
        if (!res || res.errors) throw new Error(JSON.stringify(res?.errors || 'Error desconocido'));

        mostrarMensaje(res.data.crear_libro.message, res.data.crear_libro.success ? 'text-success' : 'text-danger');
        cargarLibrosREST();
    } catch (err) {
        mostrarMensaje(`Error GraphQL: ${err.message}`, 'text-danger');
    }
});

// Buscar libros por autor
document.getElementById('graphql-search-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const autor = document.getElementById('search-author').value;
    mostrarMensaje('Buscando libros por autor...', 'text-info');

    const query = {
        query: `
            query {
                buscar_libros_por_autor(autor: "${autor}") {
                    ID_libro
                    titulo
                    autor
                    genero
                    precio
                }
            }
        `
    };

    try {
        const res = await enviarGraphQL(query);
        if (!res || res.errors) throw new Error(JSON.stringify(res?.errors || 'Error desconocido'));

        const libros = res.data.buscar_libros_por_autor;
        if (!libros.length) {
            mostrarMensaje('No se encontraron libros para el autor ingresado.', 'text-warning');
            return;
        }

        let texto = 'Libros encontrados:

';
        libros.forEach(libro => {
            texto += `• [${libro.ID_libro}] ${libro.titulo} — ${libro.autor} (${libro.genero}) — $${parseFloat(libro.precio).toFixed(2)}
`;
        });
        mostrarMensaje(texto, 'text-light');
    } catch (err) {
        mostrarMensaje(`Error GraphQL: ${err.message}`, 'text-danger');
    }
});

// Actualizar precio del libro
document.getElementById('graphql-update-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = parseInt(document.getElementById('update-id').value);
    const precio = parseFloat(document.getElementById('update-price').value);
    mostrarMensaje('Actualizando precio...', 'text-info');

    const query = {
        query: `
            mutation {
                actualizar_precio_libro(id_libro: ${id}, precio_nuevo: ${precio}) {
                    success
                    message
                }
            }
        `
    };

    try {
        const res = await enviarGraphQL(query);
        if (!res || res.errors) throw new Error(JSON.stringify(res?.errors || 'Error desconocido'));

        mostrarMensaje(res.data.actualizar_precio_libro.message, res.data.actualizar_precio_libro.success ? 'text-success' : 'text-danger');
        cargarLibrosREST();
    } catch (err) {
        mostrarMensaje(`Error GraphQL: ${err.message}`, 'text-danger');
    }
});
