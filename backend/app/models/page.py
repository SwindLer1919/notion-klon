from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, Float, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base, UTCDateTime, utcnow

if TYPE_CHECKING:
    from app.models.user import User


class Page(Base):
    __tablename__ = "pages"
    __table_args__ = (
        # Sidebar ağacı: "bu kullanıcının, şu üst sayfadaki alt sayfaları"
        Index("ix_pages_owner_parent", "owner_id", "parent_id"),
        # Çöp kutusu ve "çöpte olmayanlar" filtresi
        Index("ix_pages_owner_trashed", "owner_id", "trashed_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    # None ise kök (en üst seviye) sayfa. Üst sayfa kalıcı silinirse alt sayfa köke düşer.
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("pages.id", ondelete="SET NULL"), default=None
    )

    title: Mapped[str] = mapped_column(String(500), default="")
    icon: Mapped[str | None] = mapped_column(String(32), default=None)

    # BlockNote'un ürettiği blok dizisi olduğu gibi JSON olarak saklanır.
    content: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    # Arama için başlık + içeriğin küçük harfe çevrilmiş düz metni (backend üretir).
    search_text: Mapped[str] = mapped_column(Text, default="")

    # Kardeş sayfalar arasındaki sıra; araya eklemek için iki komşunun ortalaması alınır.
    position: Mapped[float] = mapped_column(Float, default=0.0)

    is_favorite: Mapped[bool] = mapped_column(Boolean, default=False)
    favorited_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)

    # Dolu ise sayfa çöpte. trash_root_id, sayfanın hangi silme işlemiyle
    # (hangi üst sayfa silinirken) çöpe gittiğini gösterir.
    trashed_at: Mapped[datetime | None] = mapped_column(UTCDateTime, default=None)
    trash_root_id: Mapped[int | None] = mapped_column(
        ForeignKey("pages.id", ondelete="SET NULL"), default=None
    )

    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow, onupdate=utcnow)

    owner: Mapped[User] = relationship(back_populates="pages")
    parent: Mapped[Page | None] = relationship(
        back_populates="children",
        remote_side=[id],
        foreign_keys=[parent_id],
    )
    children: Mapped[list[Page]] = relationship(
        back_populates="parent",
        foreign_keys=[parent_id],
        order_by="Page.position",
    )

    @property
    def is_trashed(self) -> bool:
        return self.trashed_at is not None

    def __repr__(self) -> str:
        return f"<Page id={self.id} title={self.title!r} parent_id={self.parent_id}>"
