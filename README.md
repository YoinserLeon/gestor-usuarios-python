# Gestor de usuarios por terminal

Proyecto de consola en Python con MySQL para gestionar usuarios (crear, listar con paginación, consultar por ID, actualizar y eliminar con borrado lógico) usando arquitectura MVC.

## Qué hace el programa

- **Crear usuario:** pide nombre, correo y contraseña (oculta en consola), valida los datos y guarda la contraseña encriptada con `bcrypt`.
- **Listar usuarios:** muestra hasta 10 usuarios activos por página ordenados por ID, con paginación en MySQL (`LIMIT` y `OFFSET`) y opciones para avanzar o retroceder.
- **Consultar por ID:** muestra `id`, `nombre` y `correo` si el usuario está activo.
- **Actualizar usuario:** deja cambiar nombre, correo o contraseña (generando un nuevo hash si se cambia la clave) y actualiza `updated_at`.
- **Eliminar usuario:** hace borrado lógico llenando `deleted_at` y `updated_at` sin borrar la fila de la tabla.

## Requisitos e instalación

Necesitas tener instalado **Python 3.10+** y **MySQL** (o **XAMPP**).

1. Clona el repositorio y entra a la carpeta:
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd gestor-usuarios-python
   ```

2. Crea y activa un entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
   - Si en Windows `python` abre Microsoft Store o da error, usa `py -m venv venv`.
   - Si PowerShell bloquea `venv\Scripts\activate`, abre **CMD** (Command Prompt) y ejecuta `venv\Scripts\activate.bat`.
   - En Linux/macOS: `python3 -m venv venv` y `source venv/bin/activate`.

3. Instala las librerías (con `(venv)` activo):
   ```bash
   pip install mysql-connector-python python-dotenv bcrypt
   ```

## Base de datos y archivo .env

1. **Crear la base de datos y la tabla:**
   - En **MySQL** por consola:
     ```bash
     mysql -u root -p < schema.sql
     ```
   - Si usas **XAMPP**: enciende **Apache** y **MySQL**, haz clic en **Admin** en la fila de MySQL para abrir phpMyAdmin, entra a la pestaña **SQL**, pega el contenido de `schema.sql` y presiona **Continuar**.

2. **Configurar `.env`:**
   Copia `.env.example` como `.env` en la raíz y pon tus datos de conexión:
   ```env
   HOST=localhost
   PORT=3306
   USER=root
   PASSWORD=
   DATABASE=gestor_usuarios
   ```
   Si tu MySQL tiene contraseña, escríbela en `PASSWORD=`; si usas XAMPP sin clave, déjalo vacío.

## Cómo ejecutarlo

Con MySQL encendido y `(venv)` activo:

```bash
python main.py
```

## Estructura y diseño

- `config/database.py`: lee el `.env` y abre la conexión con MySQL.
- `models/usuario_model.py`: consultas SQL parametrizadas y manejo del borrado lógico (`deleted_at IS NULL`).
- `views/usuario_view.py`: mensajes, captura de datos y tabla en terminal.
- `controllers/usuario_controller.py`: validaciones de entrada, hash con `bcrypt` y flujo de cada opción.
- `main.py`: menú principal.

### Borrado lógico y documentación

En vez de usar `DELETE`, el sistema guarda la fecha en `deleted_at` cuando se elimina un usuario y filtra siempre por `deleted_at IS NULL` para mostrar solo los activos (el correo sigue siendo único en la tabla).

Para los docstrings del código se usó **PEP 257** con formato **Google** (`Args:` y `Returns:`), y comentarios `#` siguiendo **PEP 8** en partes clave como el cálculo del `OFFSET`.
