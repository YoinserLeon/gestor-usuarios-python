"""Punto de entrada del gestor de usuarios por terminal."""

import sys
import textwrap

from config.database import verificar_variables_entorno
from controllers.usuario_controller import (
    borrar_usuario,
    consultar_usuario,
    crear_nuevo_usuario,
    editar_usuario,
    ver_usuarios,
)


def menu() -> str:
    """Muestra el menú principal y devuelve la opción elegida por el usuario.

    Returns:
        str: Opción ingresada sin espacios externos.
    """
    mensaje = textwrap.dedent("""\
        ====================================
        Bienvenido al gestor de usuarios
        ====================================
        1. Crear un usuario
        2. Listar usuarios
        3. Consultar un usuario por ID
        4. Actualizar un usuario
        5. Eliminar un usuario
        6. Salir

        Elige una opción: """)
    return input(mensaje).strip()


def selector_vistas(opcion: str) -> None:
    """Ejecuta la acción del controlador correspondiente a la opción elegida.

    Args:
        opcion: Número de opción ingresado en el menú.
    """
    match opcion:
        case "1":
            crear_nuevo_usuario()
        case "2":
            ver_usuarios()
        case "3":
            consultar_usuario()
        case "4":
            editar_usuario()
        case "5":
            borrar_usuario()
        case "6":
            print("\nSaliendo del gestor de usuarios...")
        case _:
            print("\nOpción no válida. Intenta de nuevo.")


def main() -> None:
    """Valida la configuración de `.env` y ejecuta el ciclo principal."""
    faltantes = verificar_variables_entorno()
    if faltantes:
        print(
            "Error: faltan las siguientes variables requeridas en tu archivo .env: "
            + ", ".join(faltantes)
        )
        print("Copia .env.example a .env y completa tus datos de conexión a MySQL.")
        sys.exit(1)

    while True:
        opcion = menu()
        selector_vistas(opcion)
        if opcion == "6":
            break


if __name__ == "__main__":
    main()
