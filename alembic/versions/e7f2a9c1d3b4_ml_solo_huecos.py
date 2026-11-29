"""Recalcula las noticias calculadas con ML con la regla de HU-SENT-002-v5.

Origina en: HU-SENT-002-v5 (decisión de la PO del 2026-11-29): el diccionario
decide cuando la noticia alcanza el mínimo de términos y el modelo de ML solo
completa las que no lo alcanzan.

No cambia el esquema: marca como pendientes (metodo_calculo = NULL) las
noticias calculadas con ML, conservando su valor_humor, para que el barrido
las recalcule con la regla nueva. Las que tienen términos suficientes vuelven
al diccionario; las demás las vuelve a calcular el modelo activo.
"""

from typing import Sequence, Union

from alembic import op


revision: str = "e7f2a9c1d3b4"
down_revision: Union[str, Sequence[str], None] = "c4d9e7a1b2f5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("UPDATE noticias SET metodo_calculo = NULL WHERE metodo_calculo = 'ml'")


def downgrade() -> None:
    # Sin cambios de esquema que revertir: el barrido recalcula con la regla vigente.
    pass
