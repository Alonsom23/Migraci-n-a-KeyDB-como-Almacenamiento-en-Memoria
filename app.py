import json
import uuid # Para generar IDs únicos para los libros
from database import get_redis_client, close_db_connection
from redis.exceptions import RedisError

# Prefijo para las claves de los libros en KeyDB
BOOK_KEY_PREFIX = "libro:"

# --- Funciones CRUD (Create, Read, Update, Delete) ---

def add_book(titulo: str, autor: str, genero: str = None, leido: bool = False):
    """Agrega un nuevo libro a KeyDB como un objeto JSON serializado."""
    r = get_redis_client()
    if r is None:
        return

    # Generar un ID único para el libro
    book_id = str(uuid.uuid4())
    key = f"{BOOK_KEY_PREFIX}{book_id}"

    # Crear el diccionario del libro
    book_data = {
        "id": book_id, # Incluir el ID también dentro del documento JSON
        "titulo": titulo,
        "autor": autor,
        "genero": genero,
        "leido": leido
    }

    try:
        # Serializar el diccionario a una cadena JSON
        book_json = json.dumps(book_data)
        # Almacenar la cadena JSON en KeyDB usando SET
        r.set(key, book_json)
        print(f"Libro '{titulo}' agregado correctamente con ID: {book_id}.")
    except RedisError as e:
        print(f"Error al agregar libro a KeyDB: {e}")

def get_book_by_id(book_id: str):
    """Obtiene un libro de KeyDB por su ID."""
    r = get_redis_client()
    if r is None:
        return None

    key = f"{BOOK_KEY_PREFIX}{book_id}"
    try:
        book_json = r.get(key) # Obtener la cadena JSON de KeyDB
        if book_json:
            return json.loads(book_json) # Deserializar a diccionario
        return None
    except RedisError as e:
        print(f"Error al obtener libro de KeyDB: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"Error al decodificar JSON para el libro {book_id}: {e}")
        return None

def list_books():
    """Muestra todos los libros registrados en KeyDB."""
    r = get_redis_client()
    if r is None:
        return

    try:
        # Usar SCAN para obtener todas las claves que coinciden con el prefijo
        # scan_iter es más eficiente para grandes conjuntos de datos
        book_keys = list(r.scan_iter(f"{BOOK_KEY_PREFIX}*"))

        if not book_keys:
            print("No hay libros registrados en la biblioteca.")
            return

        print("\n--- Libros en la Biblioteca ---")
        print(f"{'ID':<38} {'Título':<30} {'Autor':<25} {'Género':<20} {'Leído':<8}")
        print("-" * 125)

        found_books = []
        for key in book_keys:
            book_json = r.get(key)
            if book_json:
                try:
                    book = json.loads(book_json)
                    found_books.append(book)
                except json.JSONDecodeError:
                    print(f"Advertencia: No se pudo decodificar el JSON para la clave {key}.")
                    continue

        # Opcional: ordenar los libros por título para una mejor visualización
        found_books.sort(key=lambda x: x.get('titulo', '').lower())

        for book in found_books:
            leido_str = "Sí" if book.get("leido", False) else "No"
            genero_str = book.get("genero", "N/A")
            print(f"{book.get('id', 'N/A'):<38} {book.get('titulo', 'N/A'):<30} {book.get('autor', 'N/A'):<25} {genero_str:<20} {leido_str:<8}")

    except RedisError as e:
        print(f"Error al listar libros desde KeyDB: {e}")

def search_books(query: str):
    """Busca libros por título, autor o género en KeyDB."""
    r = get_redis_client()
    if r is None:
        return

    try:
        book_keys = r.scan_iter(f"{BOOK_KEY_PREFIX}*")
        found_books = []
        query_lower = query.lower() # Para búsqueda insensible a mayúsculas/minúsculas

        for key in book_keys:
            book_json = r.get(key)
            if book_json:
                try:
                    book = json.loads(book_json)
                    # Comprobar si la consulta coincide con título, autor o género
                    if (query_lower in book.get('titulo', '').lower() or
                        query_lower in book.get('autor', '').lower() or
                        (book.get('genero') and query_lower in book['genero'].lower())):
                        found_books.append(book)
                except json.JSONDecodeError:
                    continue # Ignorar documentos corruptos

        if not found_books:
            print(f"No se encontraron libros que coincidan con '{query}'.")
            return

        # Opcional: ordenar los resultados de búsqueda
        found_books.sort(key=lambda x: x.get('titulo', '').lower())

        print(f"\n--- Resultados de búsqueda para '{query}' ---")
        print(f"{'ID':<38} {'Título':<30} {'Autor':<25} {'Género':<20} {'Leído':<8}")
        print("-" * 125)
        for book in found_books:
            leido_str = "Sí" if book.get("leido", False) else "No"
            genero_str = book.get("genero", "N/A")
            print(f"{book.get('id', 'N/A'):<38} {book.get('titulo', 'N/A'):<30} {book.get('autor', 'N/A'):<25} {genero_str:<20} {leido_str:<8}")

    except RedisError as e:
        print(f"Error al buscar libros en KeyDB: {e}")


def update_book(book_id: str, updates: dict):
    """
    Actualiza la información de un libro existente en KeyDB por su ID.
    'updates' es un diccionario con los campos a modificar.
    """
    r = get_redis_client()
    if r is None:
        return False

    key = f"{BOOK_KEY_PREFIX}{book_id}"

    try:
        book_json = r.get(key)
        if not book_json:
            print(f"No se encontró ningún libro con el ID {book_id}.")
            return False

        book_data = json.loads(book_json) # Deserializar
        updated = False
        for field, value in updates.items():
            if field in book_data and book_data[field] != value:
                book_data[field] = value
                updated = True
            elif field not in book_data: # Permite añadir nuevos campos si no existen
                book_data[field] = value
                updated = True

        if updated:
            r.set(key, json.dumps(book_data)) # Serializar y guardar de nuevo
            print(f"Libro con ID {book_id} actualizado correctamente.")
            return True
        else:
            print("No se proporcionaron nuevos valores para actualizar.")
            return False
    except RedisError as e:
        print(f"Error al actualizar libro en KeyDB: {e}")
        return False
    except json.JSONDecodeError as e:
        print(f"Error al decodificar JSON para el libro {book_id}: {e}")
        return False

def delete_book(book_id: str):
    """Elimina un libro de KeyDB por su ID."""
    r = get_redis_client()
    if r is None:
        return False

    key = f"{BOOK_KEY_PREFIX}{book_id}"
    try:
        # DEL devuelve el número de claves eliminadas (0 si no existe, 1 si la elimina)
        result = r.delete(key)
        if result > 0:
            print(f"Libro con ID {book_id} eliminado correctamente.")
            return True
        else:
            print(f"No se encontró ningún libro con el ID {book_id} para eliminar.")
            return False
    except RedisError as e:
        print(f"Error al eliminar libro de KeyDB: {e}")
        return False

# --- Menú Interactivo de la Aplicación ---
def main_menu():
    """Muestra el menú principal y maneja la interacción del usuario."""
    # Intenta obtener el cliente de Redis al inicio para verificar la conexión
    if get_redis_client() is None:
        print("No se pudo establecer conexión con KeyDB. Saliendo.")
        return

    while True:
        print("\n--- Menú de Biblioteca Personal (KeyDB + redis-py) ---")
        print("1. Agregar nuevo libro")
        print("2. Listar todos los libros")
        print("3. Buscar libros por título, autor o género")
        print("4. Actualizar información de un libro")
        print("5. Eliminar libro")
        print("6. Salir")

        choice = input("Selecciona una opción: ").strip()

        if choice == '1':
            print("\n--- Agregar Nuevo Libro ---")
            titulo = input("Título: ").strip()
            autor = input("Autor: ").strip()
            genero = input("Género (opcional): ").strip()
            leido_input = input("¿Leído? (sí/no): ").strip().lower()
            leido = True if leido_input == 'sí' else False

            if not titulo or not autor:
                print("Error: El título y el autor son obligatorios.")
            else:
                add_book(titulo, autor, genero if genero else None, leido)

        elif choice == '2':
            list_books()

        elif choice == '3':
            print("\n--- Buscar Libros ---")
            query = input("Buscar por título, autor o género: ").strip()
            if not query:
                print("La consulta de búsqueda no puede estar vacía.")
            else:
                search_books(query)

        elif choice == '4':
            print("\n--- Actualizar Libro ---")
            book_id = input("Introduce el ID del libro a actualizar: ").strip()
            if not book_id:
                print("Error: El ID no puede estar vacío.")
                continue

            updates = {}
            print("Deja en blanco los campos que no quieras actualizar.")

            new_titulo = input("Nuevo título (dejar en blanco para no cambiar): ").strip()
            if new_titulo:
                updates["titulo"] = new_titulo

            new_autor = input("Nuevo autor (dejar en blanco para no cambiar): ").strip()
            if new_autor:
                updates["autor"] = new_autor

            new_genero = input("Nuevo género (dejar en blanco para no cambiar): ").strip()
            if new_genero:
                updates["genero"] = new_genero

            new_leido_input = input("¿Nuevo estado (leído: sí/no, dejar en blanco para no cambiar)?: ").strip().lower()
            if new_leido_input == 'sí':
                updates["leido"] = True
            elif new_leido_input == 'no':
                updates["leido"] = False

            if updates:
                update_book(book_id, updates)
            else:
                print("No se proporcionaron nuevos valores para actualizar.")

        elif choice == '5':
            print("\n--- Eliminar Libro ---")
            book_id = input("Introduce el ID del libro a eliminar: ").strip()
            if not book_id:
                print("Error: El ID no puede estar vacío.")
            else:
                delete_book(book_id)

        elif choice == '6':
            print("Saliendo de la aplicación. ¡Hasta pronto!")
            close_db_connection() # Cierra la conexión al salir
            break

        else:
            print("Opción no válida. Por favor, intenta de nuevo.")

if __name__ == "__main__":
    main_menu()