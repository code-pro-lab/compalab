"""Repositorio de tickets y registros de auditoría sobre SQLite."""

import sqlite3
from contextlib import closing


class RepositorioTickets:
    """Administra la tabla de auditoría donde se registran los tickets.

    Cada operación abre y cierra su propia conexión, de modo que la instancia
    puede compartirse entre hilos sin estado de conexión global.
    """

    def __init__(self, ruta_base_datos: str) -> None:
        self._ruta_base_datos = ruta_base_datos
        self._crear_tabla()

    def _conectar(self) -> sqlite3.Connection:
        """Abre una conexión configurada para devolver filas por nombre."""
        conexion = sqlite3.connect(self._ruta_base_datos)
        conexion.row_factory = sqlite3.Row
        return conexion

    def _crear_tabla(self) -> None:
        """Crea la tabla de auditoría si todavía no existe."""
        with closing(self._conectar()) as conexion, conexion:
            conexion.execute(
                """
                CREATE TABLE IF NOT EXISTS auditoria (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticket_id TEXT,
                    id_usuario TEXT,
                    evento TEXT
                )
                """
            )

    def crear_ticket(
        self, id_usuario: str, evento: str = "Ticket creado"
    ) -> str:
        """Registra un ticket y devuelve su identificador legible (por ejemplo T-001)."""
        with closing(self._conectar()) as conexion, conexion:
            cursor = conexion.execute(
                "INSERT INTO auditoria (id_usuario, evento) VALUES (?, ?)",
                (id_usuario, evento),
            )
            id_registro = cursor.lastrowid
            if id_registro is None:
                raise RuntimeError(
                    "SQLite no devolvió el identificador del registro insertado."
                )
            ticket_id = f"T-{id_registro:03d}"
            conexion.execute(
                "UPDATE auditoria SET ticket_id = ? WHERE id = ?",
                (ticket_id, id_registro),
            )
        return ticket_id

    def listar_registros(self) -> list[dict]:
        """Devuelve los registros de auditoría del más reciente al más antiguo."""
        with closing(self._conectar()) as conexion:
            filas = conexion.execute(
                """
                SELECT id, ticket_id, id_usuario, evento
                FROM auditoria
                ORDER BY id DESC
                """
            ).fetchall()
        return [dict(fila) for fila in filas]
