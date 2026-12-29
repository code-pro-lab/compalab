"""Script para sembrar la base de datos del #33 por consola."""

from app.core.database import create_db_and_tables
from app.core.seed import sembrar_datos_iniciales


def main() -> None:
    """Crea las tablas y siembra los datos de prueba si todavía no existen."""
    create_db_and_tables()
    sembrar_datos_iniciales()
    print("Datos iniciales listos:")
    print("  admin_rrhh / Admin1234!  (rol: admin)")
    print("  ana, luis, carla / Usuario1234!")
    print("  Compañeros 1 (Lucía), 2 (Tomás) y 3 (Nina, inactiva)")


if __name__ == "__main__":
    main()
