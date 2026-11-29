"""Crea ejecuciones_captura (historial de capturas automáticas y manuales).

Origina en: HU-RSS-011 (checklist de validación, punto 7: evidencia de la
ejecución automática de la captura).
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f9c3b1d7a2e6"
down_revision: Union[str, Sequence[str], None] = "e7f2a9c1d3b4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "ejecuciones_captura",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("origen", sa.String(20), nullable=False),
        sa.Column("fecha_inicio", sa.DateTime(), nullable=False),
        sa.Column("fecha_fin", sa.DateTime(), nullable=False),
        sa.Column("fuentes_consultadas", sa.Integer(), nullable=False),
        sa.Column("fuentes_con_error", sa.Integer(), nullable=False),
        sa.Column("noticias_nuevas", sa.Integer(), nullable=False),
    )
    op.create_index("ix_ejecuciones_captura_id", "ejecuciones_captura", ["id"])
    op.create_index("ix_ejecuciones_captura_fecha_inicio", "ejecuciones_captura", ["fecha_inicio"])


def downgrade() -> None:
    # Igual que e5a1c7d3f9b2 y b7d41e2a9c3f: borrar la tabla borra sus índices
    # (evita el error MySQL 1553 al borrar índices por separado).
    op.drop_table("ejecuciones_captura")
