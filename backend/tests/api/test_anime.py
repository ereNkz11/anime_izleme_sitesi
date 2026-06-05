from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.anime import Anime
from app.models.genre import Genre
from app.models.season import Season
from app.models.user import User


def test_list_animes_returns_empty_paginated_response(client: TestClient) -> None:
    response = client.get("/api/v1/anime")

    assert response.status_code == 200
    assert response.json() == {
        "page": 1,
        "limit": 10,
        "total": 0,
        "total_pages": 0,
        "items": [],
    }


def test_member_cannot_create_anime(
    client: TestClient,
    create_user: Callable[..., User],
    auth_headers: Callable[[User, str | None], dict[str, str]],
) -> None:
    member = create_user(role_name="member")

    response = client.post(
        "/api/v1/anime",
        headers=auth_headers(member),
        json={
            "title": "Naruto",
            "genre_ids": [],
        },
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Bu işlem için yetkiniz bulunmuyor."


def test_admin_can_create_anime_and_default_season(
    client: TestClient,
    default_seasons: Callable[[int], list[Season]],
    create_genre: Callable[[str | None], Genre],
    create_user: Callable[..., User],
    auth_headers: Callable[[User, str | None], dict[str, str]],
) -> None:
    admin = create_user(role_name="admin")
    genre = create_genre("Action")

    response = client.post(
        "/api/v1/anime",
        headers=auth_headers(admin),
        json={
            "title": "Şingeki no Kyojin",
            "description": "Titan saldırılarına karşı verilen mücadele.",
            "release_year": 2013,
            "age_rating": "+13",
            "cover_image_url": "https://example.com/aot.jpg",
            "genre_ids": [genre.id],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Şingeki no Kyojin"
    assert body["slug"] == "singeki-no-kyojin"
    assert [item["name"] for item in body["genres"]] == ["Action"]

    seasons = default_seasons(body["id"])
    assert len(seasons) == 1
    assert seasons[0].season_number == 1
    assert seasons[0].title == "1. Sezon"


def test_repeated_titles_generate_unique_slug(
    client: TestClient,
    create_user: Callable[..., User],
    auth_headers: Callable[[User, str | None], dict[str, str]],
) -> None:
    admin = create_user(role_name="admin")

    first_response = client.post(
        "/api/v1/anime",
        headers=auth_headers(admin),
        json={"title": "Fullmetal Alchemist", "genre_ids": []},
    )
    second_response = client.post(
        "/api/v1/anime",
        headers=auth_headers(admin),
        json={"title": "Fullmetal Alchemist", "genre_ids": []},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201
    assert first_response.json()["slug"] == "fullmetal-alchemist"
    assert second_response.json()["slug"] == "fullmetal-alchemist-2"


def test_list_animes_supports_search_and_genre_filter(
    client: TestClient,
    create_anime: Callable[..., Anime],
    create_genre: Callable[[str | None], Genre],
) -> None:
    action = create_genre("Action")
    drama = create_genre("Drama")
    create_anime(title="Naruto", slug="naruto", genres=[action])
    create_anime(title="Your Lie in April", slug="your-lie-in-april", genres=[drama])

    search_response = client.get("/api/v1/anime", params={"search": "naru"})
    filter_response = client.get("/api/v1/anime", params={"genre_id": drama.id})

    assert search_response.status_code == 200
    assert search_response.json()["total"] == 1
    assert search_response.json()["items"][0]["slug"] == "naruto"

    assert filter_response.status_code == 200
    assert filter_response.json()["total"] == 1
    assert filter_response.json()["items"][0]["slug"] == "your-lie-in-april"


def test_get_anime_detail_returns_not_found_for_unknown_slug(client: TestClient) -> None:
    response = client.get("/api/v1/anime/not-found")

    assert response.status_code == 404
    assert response.json()["detail"] == "Anime bulunamadı."


def test_update_anime_changes_fields_and_genres(
    client: TestClient,
    db_session: Session,
    create_anime: Callable[..., Anime],
    create_genre: Callable[[str | None], Genre],
    create_user: Callable[..., User],
    auth_headers: Callable[[User, str | None], dict[str, str]],
) -> None:
    admin = create_user(role_name="admin")
    old_genre = create_genre("Adventure")
    new_genre = create_genre("Fantasy")
    anime = create_anime(title="One Piece", slug="one-piece", genres=[old_genre], created_by=admin.id)

    response = client.put(
        f"/api/v1/anime/{anime.id}",
        headers=auth_headers(admin),
        json={
            "title": "One Piece Remastered",
            "slug": "one piece remastered",
            "genre_ids": [new_genre.id],
            "release_year": 2025,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "One Piece Remastered"
    assert body["slug"] == "one-piece-remastered"
    assert body["release_year"] == 2025
    assert [item["name"] for item in body["genres"]] == ["Fantasy"]

    updated_anime = db_session.scalar(select(Anime).where(Anime.id == anime.id))
    assert updated_anime is not None
    assert updated_anime.title == "One Piece Remastered"


def test_delete_anime_removes_record(
    client: TestClient,
    db_session: Session,
    create_anime: Callable[..., Anime],
    create_user: Callable[..., User],
    auth_headers: Callable[[User, str | None], dict[str, str]],
) -> None:
    admin = create_user(role_name="admin")
    anime = create_anime(title="Death Note", slug="death-note", created_by=admin.id)

    response = client.delete(f"/api/v1/anime/{anime.id}", headers=auth_headers(admin))

    assert response.status_code == 200
    assert response.json()["message"] == "Anime başarıyla silindi."
    assert db_session.scalar(select(Anime).where(Anime.id == anime.id)) is None