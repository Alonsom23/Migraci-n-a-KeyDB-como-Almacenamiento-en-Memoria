# Migración a KeyDB como Almacenamiento en Memoria

Este proyecto es una aplicación de línea de comandos para gestionar una biblioteca personal, modificada para usar **KeyDB** (compatible con Redis) como base de datos en memoria y el cliente **`redis-py`**. Los libros se almacenan como objetos JSON serializados.

## Características

* **Agregar Libro**: Añade nuevos libros con título, autor, género y estado de lectura.
* **Actualizar Libro**: Modifica cualquier detalle de un libro existente usando su ID único.
* **Eliminar Libro**: Borra un libro del almacenamiento.
* **Ver Listado**: Muestra todos los libros registrados en KeyDB.
* **Buscar Libros**: Permite búsquedas por título, autor o género.

## Requisitos

* **Python 3.x**
* **KeyDB Server**: Un servidor KeyDB funcionando (o un servidor Redis compatible).
* **Dependencias de Python**: Listadas en `requirements.txt`.

## Instalación y Configuración de KeyDB (Local)

1.  **Descarga KeyDB Server**:
    * Ve a la página de [releases de KeyDB en GitHub](https://github.com/EQ-Alpha/KeyDB/releases).
    * Descarga el archivo `.zip` para Windows (ej., `KeyDB_Windows_x64.zip`).
2.  **Descomprime el archivo ZIP** en una carpeta de tu elección, por ejemplo, `C:\KeyDB`.
3.  **Ejecutar KeyDB Server**:
    * Abre el **Símbolo del Sistema (CMD)** o **PowerShell**.
    * Navega a la carpeta donde descomprimiste KeyDB (ej., `cd C:\KeyDB`).
    * Ejecuta el servidor con su archivo de configuración:
        ```bash
        keydb.exe keydb.conf
        ```
        Deja esta ventana de terminal abierta mientras usas la aplicación. KeyDB escuchará por defecto en el puerto `6379`.

## Configuración del Proyecto Python

1.  **Clona este repositorio** (o descarga los archivos y colócalos en una carpeta `tar5`).
2.  **Abre la carpeta `tar5` en VS Code.**
3.  **Crea y activa un entorno virtual**:
    ```bash
    python -m venv venv
    .\venv\Scripts\Activate   # Para PowerShell en Windows
    # venv\Scripts\activate   # Para CMD en Windows
    ```
4.  **Instala las dependencias de Python**:
    ```bash
    pip install -r requirements.txt
    ```
    Esto instalará `redis` y `python-dotenv`.

5.  **Configura el archivo `.env`**:
    * Crea un archivo llamado `.env` en la raíz de la carpeta `tar5`.
    * Añade la siguiente configuración:
        ```env
        KEYDB_HOST=localhost
        KEYDB_PORT=6379
        # Si KeyDB tiene contraseña configurada, descomenta y ponla aquí:
        # KEYDB_PASSWORD=tu_contraseña_keydb
        ```
    * Asegúrate de que `KEYDB_HOST` y `KEYDB_PORT` coincidan con la configuración de tu servidor KeyDB.

## Cómo Ejecutar la Aplicación

1.  **Asegúrate de que tu servidor KeyDB esté corriendo** en una ventana de terminal separada.
2.  **Abre tu terminal** (PowerShell) y **navega a la carpeta `tar5`** del proyecto.
3.  **Activa tu entorno virtual** si aún no lo está.
4.  **Ejecuta la aplicación**:
    ```bash
    python .\app.py
    ```
    (Si `python` no funciona, prueba con `py .\app.py`).

El programa iniciará y te mostrará el menú interactivo de la biblioteca.

## Estructura de Datos de los Libros en KeyDB

Cada libro se almacena como un par clave-valor, donde:
* **Clave**: `libro:<ID_unico_UUID>` (ej., `libro:a1b2c3d4-e5f6-7890-1234-567890abcdef`).
* **Valor**: Un objeto JSON serializado que representa el libro, incluyendo el `id` dentro del propio JSON.

Ejemplo de valor JSON para un libro:

```json
{
    "id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
    "titulo": "Cien Años de Soledad",
    "autor": "Gabriel García Márquez",
    "genero": "Realismo Mágico",
    "leido": false
}