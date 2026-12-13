"""Modelo de datos para la gestión de usuarios en MySQL.

Contiene las operaciones CRUD sobre la tabla `usuarios`, aplicando consultas
parametrizadas y borrado lógico (soft delete) mediante `deleted_at`.
"""

from datetime import datetime
from mysql.connector import Error, errorcode
from config.database import obtener_conexion


def existe_correo(correo: str, excluir_id: int | None = None) -> tuple[bool, bool]:
    """Comprueba si un correo electrónico ya existe en la tabla usuarios.

    Incluye usuarios eliminados lógicamente porque la restricción UNIQUE de
    MySQL mantiene reservado el correo de forma permanente.

    Args:
        correo: Correo electrónico a verificar.
        excluir_id: ID de usuario a excluir al realizar una actualización.

    Returns:
        tuple[bool, bool]: Par `(exito_consulta, correo_existe)`.
    """
    conexion = obtener_conexion()
    if not conexion:
        return False, False

    cursor = conexion.cursor()
    try:
        if excluir_id is None:
            cursor.execute(
                "SELECT 1 FROM usuarios WHERE correo = %s LIMIT 1",
                (correo,),
            )
        else:
            cursor.execute(
                "SELECT 1 FROM usuarios WHERE correo = %s AND id != %s LIMIT 1",
                (correo, excluir_id),
            )
        return True, cursor.fetchone() is not None
    except Error as exc:
        print("Error SQL al verificar correo:", exc)
        return False, False
    finally:
        cursor.close()
        conexion.close()


def crear_usuario(nombre: str, correo: str, password_hash: str) -> tuple[int | None, str]:
    """Inserta un nuevo usuario activo en la tabla `usuarios`.

    Registra exactamente la misma fecha y hora en `created_at` y `updated_at`,
    dejando `deleted_at` en NULL.

    Args:
        nombre: Nombre del usuario validado.
        correo: Correo electrónico único validado.
        password_hash: Hash bcrypt de la contraseña.

    Returns:
        tuple[int | None, str]: Par `(id_generado, mensaje_error)`.
    """
    conexion = obtener_conexion()
    if not conexion:
        return None, "No se pudo establecer conexión con MySQL."

    cursor = conexion.cursor()
    # Se usa un único timestamp para que created_at y updated_at coincidan
    # exactamente al momento de crear el registro.
    ahora = datetime.now().replace(microsecond=0)
    consulta = """
        INSERT INTO usuarios (nombre, correo, password_hash, created_at, updated_at, deleted_at)
        VALUES (%s, %s, %s, %s, %s, NULL)
    """
    try:
        cursor.execute(consulta, (nombre, correo, password_hash, ahora, ahora))
        conexion.commit()
        return int(cursor.lastrowid), ""
    except Error as exc:
        conexion.rollback()
        if exc.errno == errorcode.ER_DUP_ENTRY:
            return None, "El correo electrónico ya se encuentra registrado."
        return None, f"Error SQL al crear usuario: {exc}"
    finally:
        cursor.close()
        conexion.close()


def listar_usuarios(pagina: int = 1, por_pagina: int = 10) -> tuple[list[dict], int, bool]:
    """Obtiene una página de usuarios activos ordenados por ID ascendente.

    Selecciona explícitamente solo `id`, `nombre` y `correo`, filtrando los
    registros con `deleted_at IS NULL`.

    Args:
        pagina: Número de página actual (inicia en 1).
        por_pagina: Cantidad máxima de usuarios por página.

    Returns:
        tuple[list[dict], int, bool]: Tupla `(usuarios, total_activos, exito)`.
    """
    conexion = obtener_conexion()
    if not conexion:
        return [], 0, False

    # El desplazamiento (OFFSET) resta 1 a la página porque las páginas inician
    # en 1 y MySQL cuenta las filas desde 0.
    offset = (pagina - 1) * por_pagina
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT COUNT(*) AS total FROM usuarios WHERE deleted_at IS NULL"
        )
        total = int(cursor.fetchone()["total"])

        cursor.execute(
            """
            SELECT id, nombre, correo
            FROM usuarios
            WHERE deleted_at IS NULL
            ORDER BY id ASC
            LIMIT %s OFFSET %s
            """,
            (por_pagina, offset),
        )
        return list(cursor.fetchall()), total, True
    except Error as exc:
        print("Error SQL al listar usuarios:", exc)
        return [], 0, False
    finally:
        cursor.close()
        conexion.close()


def obtener_usuario_por_id(usuario_id: int) -> tuple[dict | None, bool]:
    """Consulta un usuario activo por su identificador.

    Selecciona explícitamente solo `id`, `nombre` y `correo`.

    Args:
        usuario_id: ID del usuario a buscar.

    Returns:
        tuple[dict | None, bool]: Par `(usuario_o_none, exito_consulta)`.
    """
    conexion = obtener_conexion()
    if not conexion:
        return None, False

    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT id, nombre, correo
            FROM usuarios
            WHERE id = %s AND deleted_at IS NULL
            """,
            (usuario_id,),
        )
        return cursor.fetchone(), True
    except Error as exc:
        print("Error SQL al consultar usuario:", exc)
        return None, False
    finally:
        cursor.close()
        conexion.close()


def actualizar_usuario(
    usuario_id: int,
    nombre: str | None = None,
    correo: str | None = None,
    password_hash: str | None = None,
) -> tuple[bool, str]:
    """Actualiza los campos modificados de un usuario activo y su `updated_at`.

    Args:
        usuario_id: ID del usuario activo a actualizar.
        nombre: Nuevo nombre o None para conservar el actual.
        correo: Nuevo correo o None para conservar el actual.
        password_hash: Nuevo hash de contraseña o None para conservar el actual.

    Returns:
        tuple[bool, str]: Par `(actualizado, mensaje_error)`.
    """
    campos: list[str] = []
    valores: list[object] = []

    if nombre is not None:
        campos.append("nombre = %s")
        valores.append(nombre)
    if correo is not None:
        campos.append("correo = %s")
        valores.append(correo)
    if password_hash is not None:
        campos.append("password_hash = %s")
        valores.append(password_hash)

    if not campos:
        return False, "No se indicaron cambios."

    ahora = datetime.now().replace(microsecond=0)
    campos.append("updated_at = %s")
    valores.append(ahora)
    valores.append(usuario_id)

    # Se filtra por deleted_at IS NULL para evitar editar usuarios eliminados.
    consulta = f"""
        UPDATE usuarios
        SET {', '.join(campos)}
        WHERE id = %s AND deleted_at IS NULL
    """

    conexion = obtener_conexion()
    if not conexion:
        return False, "No se pudo establecer conexión con MySQL."

    cursor = conexion.cursor()
    try:
        cursor.execute(consulta, tuple(valores))
        conexion.commit()
        if cursor.rowcount == 0:
            return False, f"No existe ningún usuario activo con el ID {usuario_id}."
        return True, ""
    except Error as exc:
        conexion.rollback()
        if exc.errno == errorcode.ER_DUP_ENTRY:
            return False, "El correo electrónico ya se encuentra registrado."
        return False, f"Error SQL al actualizar usuario: {exc}"
    finally:
        cursor.close()
        conexion.close()


def eliminar_usuario(usuario_id: int) -> tuple[bool, str]:
    """Aplica borrado lógico (soft delete) a un usuario activo.

    Conserva el registro en MySQL y guarda la fecha y hora actual en
    `deleted_at` y `updated_at` solo si `deleted_at IS NULL`.

    Args:
        usuario_id: ID del usuario activo a eliminar.

    Returns:
        tuple[bool, str]: Par `(eliminado, mensaje_error)`.
    """
    conexion = obtener_conexion()
    if not conexion:
        return False, "No se pudo establecer conexión con MySQL."

    cursor = conexion.cursor()
    ahora = datetime.now().replace(microsecond=0)
    # Limitar la actualización a deleted_at IS NULL preserva la fecha original
    # si se intenta eliminar el mismo usuario por segunda vez.
    consulta = """
        UPDATE usuarios
        SET deleted_at = %s, updated_at = %s
        WHERE id = %s AND deleted_at IS NULL
    """
    try:
        cursor.execute(consulta, (ahora, ahora, usuario_id))
        conexion.commit()
        if cursor.rowcount == 0:
            return False, f"No existe ningún usuario activo con el ID {usuario_id}."
        return True, ""
    except Error as exc:
        conexion.rollback()
        return False, f"Error SQL al eliminar usuario: {exc}"
    finally:
        cursor.close()
        conexion.close()
