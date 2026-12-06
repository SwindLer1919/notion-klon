from datetime import UTC, datetime

import pytest
from sqlalchemy import delete, inspect, select
from sqlalchemy.exc import IntegrityError, StatementError

from app.models import Page, User


def test_tables_are_created(engine):
    tables = inspect(engine).get_table_names()

    assert {"users", "pages"} <= set(tables)


def test_user_email_is_normalized(make_user):
    user = make_user(email="  Ali.Veli@Ornek.COM ")

    assert user.email == "ali.veli@ornek.com"


def test_user_email_must_be_unique(db, make_user):
    make_user(email="ayse@ornek.com")

    with pytest.raises(IntegrityError):
        make_user(email="AYSE@ornek.com")
    db.rollback()


def test_page_defaults(db, make_user, make_page):
    page = make_page(make_user())
    db.expire_all()  # değerleri veritabanından yeniden okut

    assert page.title == ""
    assert page.icon is None
    assert page.parent_id is None
    assert page.content == []
    assert page.search_text == ""
    assert page.position == 0.0
    assert page.is_favorite is False
    assert page.trashed_at is None
    assert page.is_trashed is False


def test_timestamps_are_utc_aware(db, make_user, make_page):
    page = make_page(make_user())
    db.expire_all()

    assert page.created_at.tzinfo is UTC
    assert page.updated_at.tzinfo is UTC
    assert abs(datetime.now(UTC) - page.created_at).total_seconds() < 5


def test_naive_datetime_is_rejected(db, make_user, make_page):
    page = make_page(make_user())
    page.trashed_at = datetime(2026, 1, 1)  # saat dilimi yok

    with pytest.raises(StatementError, match="Saat dilimi"):
        db.commit()
    db.rollback()


def test_content_json_round_trip(db, make_user, make_page):
    blocks = [
        {"type": "heading", "props": {"level": 1}, "content": [{"type": "text", "text": "Başlık"}]},
        {"type": "checkListItem", "props": {"checked": True}, "content": [{"type": "text", "text": "Ödev"}]},
    ]
    page = make_page(make_user(), content=blocks)
    db.expire_all()

    assert page.content == blocks


def test_children_are_ordered_by_position(db, make_user, make_page):
    user = make_user()
    parent = make_page(user, "Ders Notları")
    make_page(user, "Hafta 2", parent=parent, position=2.0)
    make_page(user, "Hafta 1", parent=parent, position=1.0)
    make_page(user, "Hafta 1.5", parent=parent, position=1.5)
    db.expire_all()

    assert [child.title for child in parent.children] == ["Hafta 1", "Hafta 1.5", "Hafta 2"]
    assert parent.children[0].parent is parent


def test_foreign_keys_are_enforced(db):
    db.add(Page(owner_id=9999, title="Sahipsiz"))

    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_deleting_user_deletes_their_pages(db, make_user, make_page):
    user = make_user()
    other = make_user()
    make_page(user, "A")
    make_page(user, "B")
    make_page(other, "Başkasının sayfası")

    db.delete(user)
    db.commit()

    remaining = db.scalars(select(Page.title)).all()
    assert remaining == ["Başkasının sayfası"]


def test_deleting_parent_moves_child_to_root(db, make_user, make_page):
    user = make_user()
    parent = make_page(user, "Üst")
    child = make_page(user, "Alt", parent=parent)
    child_id = child.id

    # ORM'i atlayıp doğrudan SQL ile siliyoruz: kuralı veritabanının uyguladığını görmek için.
    db.execute(delete(Page).where(Page.id == parent.id))
    db.commit()
    db.expire_all()

    assert db.get(Page, child_id).parent_id is None


def test_user_pages_relationship(db, make_user, make_page):
    user = make_user()
    make_page(user, "Bir")
    make_page(user, "İki")
    db.expire_all()

    assert sorted(p.title for p in db.get(User, user.id).pages) == ["Bir", "İki"]
