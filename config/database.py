"""Módulo de configuración y conexión a MySQL mediante variables de entorno.

Carga las credenciales desde un archivo `.env`, valida que todas las
variables requeridas existan y proporciona la función `obtener_conexion()`.
"""

import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

# Variables obligatorias definidas en .env.example
VARIABLES_REQUERIDAS = ("HOST", "PORT", "USER", "PASSWORD", "DATABASE")


def verificar_variables_entorno() -> list[str]:
    """Verifica que las variables requeridas estén definidas en `.env`.

    Returns:
        list[str]: Lista con los nombres de las variables faltantes. Si está
            vacía, la configuración es válida.
    """
    faltantes: list[str] = []
    for variable in VARIABLES_REQUERIDAS:
        valor = os.getenv(variable)
        if valor is None or (variable != "PASSWORD" and valor.strip() == ""):
            faltantes.append(variable)
    return faltantes


def obtener_conexion():
    """Establece y devuelve una conexión activa a la base de datos MySQL.

    Returns:
        MySQLConnection | None: Objeto de conexión si tiene éxito, o None si
            falta alguna variable requerida o falla la conexión.
    """
    faltantes = verificar_variables_entorno()
    if faltantes:
        print(
            "Error de configuración: faltan variables en .env -> "
            + ", ".join(faltantes)
        )
        return None

    try:
        port = int(os.getenv("PORT", "3306"))
    except ValueError:
        print("Error de configuración: la variable PORT debe ser un número entero.")
        return None

    try:
        conexion = mysql.connector.connect(
            host=os.getenv("HOST"),
            port=port,
            user=os.getenv("USER"),
            password=os.getenv("PASSWORD"),
            database=os.getenv("DATABASE"),
        )
        if conexion.is_connected():
            return conexion
    except Error as exc:
        print("Error al conectar a MySQL:", exc)
    return None
