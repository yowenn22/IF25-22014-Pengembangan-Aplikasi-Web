from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

STATUS_ITEM = ("dimiliki", "sedang dibaca", "ingin dibeli")


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nama: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    items: Mapped[list["Item"]] = relationship("Item", back_populates="kategori")


class Item(Base):
    __tablename__ = "item"
    __table_args__ = (
        CheckConstraint("tahun_terbit BETWEEN 1500 AND 2100", name="item_tahun_terbit_cek"),
        CheckConstraint(
            "status IN ('dimiliki', 'sedang dibaca', 'ingin dibeli')",
            name="item_status_cek",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    judul: Mapped[str] = mapped_column(Text, nullable=False)
    kategori_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("kategori.id"), nullable=False
    )
    penulis: Mapped[str] = mapped_column(Text, nullable=False)
    tahun_terbit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False)

    kategori: Mapped[Kategori] = relationship("Kategori", back_populates="items")
