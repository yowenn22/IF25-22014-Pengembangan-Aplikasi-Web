"""buat tabel matkul

Revision ID: 127d45472a91
Revises:
Create Date: 2026-12-09 14:14:23.497361

Dibuat dengan `alembic revision --autogenerate -m "buat tabel matkul"`,
lalu disesuaikan manual (lihat catatan di upgrade()).
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '127d45472a91'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema.

    Hasil autogenerate ASLI hanya berisi:
        op.drop_table('krs')
        op.drop_table('mahasiswa')
    dan TIDAK ada create_table('matkul'), karena tabel matkul sudah
    dibuat oleh schema.sql di Bagian 1 dan isinya sama dengan model.

    Dua perintah drop itu DIHAPUS supaya data Bagian 1 tidak hilang:
    model di app/models.py hanya memetakan tabel matkul, jadi
    autogenerate salah mengira tabel mahasiswa dan krs "sudah dihapus".
    Upgrade ini hanya mencatat versi migrasi di tabel alembic_version.
    """
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
