"""Vista de consola para mostrar tablas, formularios y mensajes en terminal."""

from getpass import getpass


def mostrar_tabla_usuarios(
    usuarios: list[dict], pagina: int, total_paginas: int, total: int
) -> None:
    """Muestra una página de usuarios activos con su paginación.

    Args:
        usuarios: Lista de diccionarios con `id`, `nombre` y `correo`.
        pagina: Número de la página actual.
        total_paginas: Cantidad total de páginas.
        total: Total de usuarios activos en la base de datos.
    """
    print(f"\n--- Usuarios activos (Página {pagina} de {total_paginas} | Total: {total}) ---")
    if not usuarios:
        print("No hay usuarios activos registrados todavía.")
        return

    print(f"{'ID':<6} {'Nombre':<28} {'Correo':<35}")
    print("-" * 71)
    for usuario in usuarios:
        print(
            f"{str(usuario['id']):<6} "
            f"{str(usuario['nombre'])[:27]:<28} "
            f"{str(usuario['correo'])[:34]:<35}"
        )
    print("-" * 71)


def solicitar_navegacion_pagina(pagina: int, total_paginas: int) -> str:
    """Muestra las opciones de paginación válidas y lee la elección.

    Args:
        pagina: Página actual.
        total_paginas: Total de páginas disponibles.

    Returns:
        str: Opción ingresada en minúsculas.
    """
    opciones: list[str] = []
    if pagina > 1:
        opciones.append("[A] Anterior")
    if pagina < total_paginas:
        opciones.append("[S] Siguiente")
    opciones.append("[Q] Volver al menú")

    return input("\n" + " | ".join(opciones) + ": ").strip().lower()


def solicitar_datos_creacion() -> tuple[str, str, str]:
    """Solicita nombre, correo y contraseña oculta para crear un usuario.

    Returns:
        tuple[str, str, str]: Tupla `(nombre, correo, contrasena)`.
    """
    print("\n--- Crear usuario ---")
    nombre = input("Nombre: ")
    correo = input("Correo electrónico: ")
    contrasena = getpass("Contraseña (mínimo 12 caracteres): ")
    return nombre, correo, contrasena


def solicitar_id_usuario(accion: str) -> str:
    """Solicita el ID de un usuario para consultar, actualizar o eliminar.

    Args:
        accion: Nombre de la operación a mostrar al usuario.

    Returns:
        str: Valor ingresado en la terminal.
    """
    print(f"\n--- {accion.capitalize()} usuario ---")
    return input("Ingresa el ID del usuario: ").strip()


def mostrar_usuario(usuario: dict) -> None:
    """Imprime los datos públicos (`id`, `nombre`, `correo`) de un usuario.

    Args:
        usuario: Diccionario con los datos del usuario activo.
    """
    print("\nUsuario encontrado:")
    print(f"  ID:     {usuario['id']}")
    print(f"  Nombre: {usuario['nombre']}")
    print(f"  Correo: {usuario['correo']}")


def solicitar_datos_actualizacion(usuario_actual: dict) -> tuple[str, str, str]:
    """Solicita los nuevos valores opcionales para editar un usuario activo.

    Args:
        usuario_actual: Diccionario con `id`, `nombre` y `correo` actuales.

    Returns:
        tuple[str, str, str]: Tupla `(nuevo_nombre, nuevo_correo, nueva_contrasena)`.
    """
    print(
        f"\nEditando usuario ID {usuario_actual['id']} "
        f"({usuario_actual['nombre']} - {usuario_actual['correo']})"
    )
    print("Presiona Enter sin escribir nada si deseas conservar el valor actual.")
    nuevo_nombre = input(f"Nuevo nombre [{usuario_actual['nombre']}]: ")
    nuevo_correo = input(f"Nuevo correo [{usuario_actual['correo']}]: ")
    nueva_contrasena = getpass("Nueva contraseña (mín. 12 caracteres, Enter para conservar): ")
    return nuevo_nombre, nuevo_correo, nueva_contrasena
