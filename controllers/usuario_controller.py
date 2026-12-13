"""Controlador principal del gestor de usuarios.

Coordina la vista de terminal con el modelo de MySQL y ejecuta las
validaciones de nombre, correo, contraseña, ID y hash seguro con bcrypt.
"""

import math
import re
import bcrypt

from models.usuario_model import (
    actualizar_usuario,
    crear_usuario,
    eliminar_usuario,
    existe_correo,
    listar_usuarios,
    obtener_usuario_por_id,
)
from views.usuario_view import (
    mostrar_tabla_usuarios,
    mostrar_usuario,
    solicitar_datos_actualizacion,
    solicitar_datos_creacion,
    solicitar_id_usuario,
    solicitar_navegacion_pagina,
)

# Expresión regular estándar para validar formato de correo electrónico.
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
LONGITUD_MINIMA_CONTRASENA = 12


def validar_nombre(nombre: str) -> tuple[bool, str]:
    """Valida que el nombre contenga al menos un carácter distinto de espacio.

    Args:
        nombre: Cadena ingresada por el usuario.

    Returns:
        tuple[bool, str]: Par `(es_valido, mensaje_error)`.
    """
    # strip() permite rechazar nombres formados únicamente por espacios.
    if not isinstance(nombre, str) or len(nombre.strip()) == 0:
        return False, "Nombre inválido: debe contener al menos un carácter distinto de un espacio."
    if len(nombre.strip()) > 100:
        return False, "Nombre inválido: no puede superar los 100 caracteres."
    return True, ""


def validar_correo(correo: str) -> tuple[bool, str]:
    """Valida que el correo electrónico tenga un formato válido.

    Args:
        correo: Correo electrónico ingresado.

    Returns:
        tuple[bool, str]: Par `(es_valido, mensaje_error)`.
    """
    correo_limpio = correo.strip() if isinstance(correo, str) else ""
    if not correo_limpio or not EMAIL_REGEX.match(correo_limpio):
        return False, "Correo inválido: ingresa un formato válido (ej. usuario@dominio.com)."
    if len(correo_limpio) > 255:
        return False, "Correo inválido: no puede superar los 255 caracteres."
    return True, ""


def validar_contrasena(contrasena: str) -> tuple[bool, str]:
    """Valida que la contraseña tenga al menos 12 caracteres.

    Args:
        contrasena: Contraseña en texto plano capturada sin eco en terminal.

    Returns:
        tuple[bool, str]: Par `(es_valido, mensaje_error)`.
    """
    if not isinstance(contrasena, str) or len(contrasena) < LONGITUD_MINIMA_CONTRASENA:
        return False, f"Contraseña inválida: debe tener al menos {LONGITUD_MINIMA_CONTRASENA} caracteres."
    return True, ""


def validar_id(valor: str) -> tuple[bool, int | None, str]:
    """Valida que el ID ingresado sea un número entero positivo.

    Args:
        valor: Texto ingresado en consola.

    Returns:
        tuple[bool, int | None, str]: Tupla `(es_valido, id_entero, mensaje_error)`.
    """
    try:
        usuario_id = int(valor.strip())
        if usuario_id <= 0:
            return False, None, "ID inválido: debe ser mayor a 0."
        return True, usuario_id, ""
    except (ValueError, AttributeError):
        return False, None, "ID inválido: ingresa un número entero válido."


def hashear_contrasena(contrasena: str) -> str:
    """Genera un hash seguro con sal individual usando bcrypt.

    Args:
        contrasena: Contraseña en texto plano ya validada.

    Returns:
        str: Hash en formato UTF-8 para guardar en MySQL.
    """
    sal = bcrypt.gensalt()
    return bcrypt.hashpw(contrasena.encode("utf-8"), sal).decode("utf-8")


def crear_nuevo_usuario() -> None:
    """Solicita, valida y registra un nuevo usuario en la base de datos."""
    nombre, correo, contrasena = solicitar_datos_creacion()

    # Se validan todos los campos antes de guardar para indicar con precisión
    # qué datos deben corregirse.
    errores: list[str] = []

    ok_nombre, msg_nombre = validar_nombre(nombre)
    if not ok_nombre:
        errores.append(msg_nombre)

    ok_correo, msg_correo = validar_correo(correo)
    if not ok_correo:
        errores.append(msg_correo)

    ok_pass, msg_pass = validar_contrasena(contrasena)
    if not ok_pass:
        errores.append(msg_pass)

    if errores:
        print("\nCorrige los siguientes errores:")
        for error in errores:
            print(f" - {error}")
        return

    correo_limpio = correo.strip()
    consulta_ok, ya_existe = existe_correo(correo_limpio)
    if not consulta_ok:
        return
    if ya_existe:
        print("\nCorreo inválido: el correo electrónico ya está registrado.")
        return

    password_hash = hashear_contrasena(contrasena)
    nuevo_id, error_sql = crear_usuario(nombre.strip(), correo_limpio, password_hash)
    if nuevo_id is None:
        print(f"\nError: {error_sql}")
        return

    print(f"\nUsuario creado correctamente con el ID {nuevo_id}.")


def ver_usuarios(por_pagina: int = 10) -> None:
    """Lista usuarios activos de forma paginada permitiendo avanzar y retroceder.

    Args:
        por_pagina: Cantidad de registros mostrados por página (por defecto 10).
    """
    pagina = 1

    while True:
        usuarios, total, exito = listar_usuarios(pagina, por_pagina)
        if not exito:
            return

        if total == 0:
            print("\nNo hay usuarios activos registrados.")
            return

        # math.ceil redondea hacia arriba para incluir la última página parcial.
        total_paginas = max(1, math.ceil(total / por_pagina))
        mostrar_tabla_usuarios(usuarios, pagina, total_paginas, total)

        opcion = solicitar_navegacion_pagina(pagina, total_paginas)
        if opcion == "s" and pagina < total_paginas:
            pagina += 1
        elif opcion == "a" and pagina > 1:
            pagina -= 1
        elif opcion == "q":
            break
        else:
            print("Opción no válida o límite de páginas alcanzado.")


def consultar_usuario() -> None:
    """Consulta un usuario activo por su ID y muestra su información."""
    id_raw = solicitar_id_usuario("consultar")
    valido, usuario_id, msg_error = validar_id(id_raw)
    if not valido or usuario_id is None:
        print(f"\n{msg_error}")
        return

    usuario, exito = obtener_usuario_por_id(usuario_id)
    if not exito:
        return

    if not usuario:
        print(f"\nNo se encontró ningún usuario activo con el ID {usuario_id}.")
        return

    mostrar_usuario(usuario)


def editar_usuario() -> None:
    """Actualiza nombre, correo o contraseña de un usuario activo."""
    id_raw = solicitar_id_usuario("actualizar")
    valido, usuario_id, msg_error = validar_id(id_raw)
    if not valido or usuario_id is None:
        print(f"\n{msg_error}")
        return

    usuario_actual, exito = obtener_usuario_por_id(usuario_id)
    if not exito:
        return

    if not usuario_actual:
        print(f"\nNo se encontró ningún usuario activo con el ID {usuario_id}.")
        return

    nuevo_nombre, nuevo_correo, nueva_contrasena = solicitar_datos_actualizacion(
        usuario_actual
    )

    nombre_a_guardar: str | None = None
    correo_a_guardar: str | None = None
    hash_a_guardar: str | None = None
    errores: list[str] = []

    if nuevo_nombre != "":
        ok_nombre, msg_nombre = validar_nombre(nuevo_nombre)
        if not ok_nombre:
            errores.append(msg_nombre)
        else:
            nombre_a_guardar = nuevo_nombre.strip()

    if nuevo_correo != "":
        ok_correo, msg_correo = validar_correo(nuevo_correo)
        if not ok_correo:
            errores.append(msg_correo)
        else:
            correo_a_guardar = nuevo_correo.strip()

    if nueva_contrasena != "":
        ok_pass, msg_pass = validar_contrasena(nueva_contrasena)
        if not ok_pass:
            errores.append(msg_pass)
        else:
            # Cada cambio de contraseña genera un nuevo hash con sal individual.
            hash_a_guardar = hashear_contrasena(nueva_contrasena)

    if errores:
        print("\nCorrige los siguientes errores:")
        for error in errores:
            print(f" - {error}")
        return

    if nombre_a_guardar is None and correo_a_guardar is None and hash_a_guardar is None:
        print("\nNo se realizaron cambios.")
        return

    if correo_a_guardar is not None:
        consulta_ok, ya_existe = existe_correo(correo_a_guardar, excluir_id=usuario_id)
        if not consulta_ok:
            return
        if ya_existe:
            print("\nCorreo inválido: el correo electrónico ya está registrado.")
            return

    actualizado, error_sql = actualizar_usuario(
        usuario_id=usuario_id,
        nombre=nombre_a_guardar,
        correo=correo_a_guardar,
        password_hash=hash_a_guardar,
    )
    if actualizado:
        print(f"\nUsuario ID {usuario_id} actualizado correctamente.")
    else:
        print(f"\nError: {error_sql}")


def borrar_usuario() -> None:
    """Realiza el borrado lógico de un usuario activo por su ID."""
    id_raw = solicitar_id_usuario("eliminar")
    valido, usuario_id, msg_error = validar_id(id_raw)
    if not valido or usuario_id is None:
        print(f"\n{msg_error}")
        return

    eliminado, error_sql = eliminar_usuario(usuario_id)
    if eliminado:
        print(f"\nUsuario ID {usuario_id} eliminado lógicamente correctamente.")
    else:
        print(f"\n{error_sql}")
