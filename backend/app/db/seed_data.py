from __future__ import annotations

from datetime import date
import os
import re
import unicodedata

import httpx

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.anime import Anime
from app.models.episode import Episode
from app.models.favorite import Favorite
from app.models.genre import Genre
from app.models.rating import Rating
from app.models.review import Review
from app.models.role import Role
from app.models.season import Season
from app.models.subscription import Subscription
from app.models.user import User
from app.models.watch_history import WatchHistory


def slugify(value: str) -> str:
    """Metni URL dostu slug formatına dönüştürür."""

    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    lowered = normalized.lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "-", lowered).strip("-")
    return slug or "anime"


def get_static_anime_seeds() -> list[dict[str, object]]:
    """Ağ bağımsız statik anime seed listesini döndürür."""

    return [
        {
            "title": "Shingeki no Kyojin",
            "slug": "shingeki-no-kyojin",
            "description": "İnsanlığın titanlara karşı verdiği hayatta kalma mücadelesi.",
            "release_year": 2013,
            "age_rating": "18+",
            "cover_image_url": "https://example.com/covers/aot.jpg",
            "genre_names": ["Action", "Fantasy", "Drama"],
        },
        {
            "title": "Your Name",
            "slug": "your-name",
            "description": "İki gencin zaman ve kader arasında kurduğu duygusal bağ.",
            "release_year": 2016,
            "age_rating": "13+",
            "cover_image_url": "https://example.com/covers/your-name.jpg",
            "genre_names": ["Romance", "Drama", "Fantasy"],
        },
        {
            "title": "Steins Gate",
            "slug": "steins-gate",
            "description": "Zaman yolculuğu deneylerinin beklenmedik sonuçları.",
            "release_year": 2011,
            "age_rating": "16+",
            "cover_image_url": "https://example.com/covers/steins-gate.jpg",
            "genre_names": ["Sci-Fi", "Thriller", "Mystery"],
        },
        {
            "title": "Demon Slayer",
            "slug": "demon-slayer",
            "description": "Ailesini kaybeden bir gencin iblislere karşı savaşı.",
            "release_year": 2019,
            "age_rating": "16+",
            "cover_image_url": "https://example.com/covers/demon-slayer.jpg",
            "genre_names": ["Action", "Adventure", "Fantasy"],
        },
        {
            "title": "Fullmetal Alchemist Brotherhood",
            "slug": "fullmetal-alchemist-brotherhood",
            "description": "İki kardeşin kaybettiklerini geri kazanma yolculuğu.",
            "release_year": 2009,
            "age_rating": "16+",
            "cover_image_url": "https://example.com/covers/fmab.jpg",
            "genre_names": ["Action", "Adventure", "Drama"],
        },
        {
            "title": "Kaguya-sama Love is War",
            "slug": "kaguya-sama-love-is-war",
            "description": "Aşkını itiraf ettirmeye çalışan iki gururlu öğrenci.",
            "release_year": 2019,
            "age_rating": "13+",
            "cover_image_url": "https://example.com/covers/kaguya.jpg",
            "genre_names": ["Romance", "Comedy", "Slice of Life"],
        },
        {
            "title": "Re Zero",
            "slug": "re-zero",
            "description": "Ölümle sıfırlanan zaman döngüsünde hayatta kalma savaşı.",
            "release_year": 2016,
            "age_rating": "16+",
            "cover_image_url": "https://example.com/covers/rezero.jpg",
            "genre_names": ["Fantasy", "Drama", "Mystery"],
        },
        {
            "title": "Jujutsu Kaisen",
            "slug": "jujutsu-kaisen",
            "description": "Lanetli ruhlara karşı verilen modern büyücü savaşı.",
            "release_year": 2020,
            "age_rating": "16+",
            "cover_image_url": "https://example.com/covers/jujutsu-kaisen.jpg",
            "genre_names": ["Action", "Fantasy", "Thriller"],
        },
        {
            "title": "Frieren Beyond Journeys End",
            "slug": "frieren-beyond-journeys-end",
            "description": "Kahramanlık sonrası başlayan duygusal keşif yolculuğu.",
            "release_year": 2023,
            "age_rating": "13+",
            "cover_image_url": "https://example.com/covers/frieren.jpg",
            "genre_names": ["Fantasy", "Adventure", "Drama"],
        },
        {
            "title": "Spy x Family",
            "slug": "spy-x-family",
            "description": "Birbirinden habersiz sırları olan sahte bir ailenin hikayesi.",
            "release_year": 2022,
            "age_rating": "13+",
            "cover_image_url": "https://example.com/covers/spy-family.jpg",
            "genre_names": ["Action", "Comedy", "Slice of Life"],
        },
    ]


def get_jikan_anime_seeds(limit: int, available_genres: set[str]) -> list[dict[str, object]]:
    """Jikan API üzerinden anime seed listesini üretir."""

    url = "https://api.jikan.moe/v4/top/anime"
    params = {"limit": limit}
    with httpx.Client(timeout=15.0) as client:
        response = client.get(url, params=params)
        response.raise_for_status()
        payload = response.json()

    anime_rows = payload.get("data", [])
    seeds: list[dict[str, object]] = []
    used_slugs: set[str] = set()

    for row in anime_rows:
        title = (row.get("title") or "").strip()
        if not title:
            continue

        year = row.get("year")
        synopsis = (row.get("synopsis") or "").strip() or "Açıklama bulunmuyor."
        image_url = (
            row.get("images", {})
            .get("jpg", {})
            .get("large_image_url")
            or row.get("images", {}).get("jpg", {}).get("image_url")
        )

        row_genres = row.get("genres", [])
        mapped_genres = [item.get("name", "") for item in row_genres if item.get("name") in available_genres]
        if not mapped_genres:
            mapped_genres = ["Action"] if "Action" in available_genres else [next(iter(available_genres))]

        rating = (row.get("rating") or "").upper()
        age_rating = "13+"
        if "R - 17+" in rating or "RX" in rating:
            age_rating = "18+"
        elif "PG-13" in rating:
            age_rating = "13+"
        elif "PG" in rating:
            age_rating = "7+"

        base_slug = slugify(title)
        slug = base_slug
        suffix = 2
        while slug in used_slugs:
            slug = f"{base_slug}-{suffix}"
            suffix += 1
        used_slugs.add(slug)

        seeds.append(
            {
                "title": title,
                "slug": slug,
                "description": synopsis,
                "release_year": year,
                "age_rating": age_rating,
                "cover_image_url": image_url,
                "genre_names": mapped_genres,
            }
        )

    return seeds


def resolve_anime_seeds(genres: dict[str, Genre]) -> list[dict[str, object]]:
    """Konfigürasyona göre Jikan veya statik seed listesini döndürür."""

    use_jikan = os.getenv("SEED_USE_JIKAN", "1") in {"1", "true", "TRUE", "yes", "YES"}
    jikan_limit = int(os.getenv("SEED_JIKAN_LIMIT", "12"))

    if not use_jikan:
        print("SEED_USE_JIKAN kapalı, statik seed kullanılacak.")
        return get_static_anime_seeds()

    try:
        seeds = get_jikan_anime_seeds(jikan_limit, set(genres.keys()))
        if seeds:
            print(f"Jikan seed aktif: {len(seeds)} anime alındı.")
            return seeds
        print("Jikan yanıtı boş döndü, statik seed kullanılacak.")
        return get_static_anime_seeds()
    except Exception as exc:
        print(f"Jikan seed hatası ({exc}), statik seed kullanılacak.")
        return get_static_anime_seeds()


# Başlangıç rollerini idempotent şekilde oluşturur.
def seed_roles(db: Session) -> dict[str, Role]:
    role_names = ["member", "content_manager", "admin"]
    roles: dict[str, Role] = {}

    for role_name in role_names:
        role = db.scalar(select(Role).where(Role.name == role_name))
        if role is None:
            role = Role(name=role_name)
            db.add(role)
            db.commit()
            db.refresh(role)
        roles[role_name] = role

    return roles


# Başlangıç kullanıcılarını idempotent şekilde oluşturur ve rollere bağlar.
def seed_users(db: Session, roles: dict[str, Role]) -> dict[str, User]:
    user_seeds = [
        {
            "email": "admin@animeplatform.local",
            "name": "Sistem",
            "surname": "Yonetici",
            "password": "Admin123!",
            "role": "admin",
            "account_status": "active",
        },
        {
            "email": "editor@animeplatform.local",
            "name": "Icerik",
            "surname": "Yoneticisi",
            "password": "Editor123!",
            "role": "content_manager",
            "account_status": "active",
        },
        {
            "email": "member@animeplatform.local",
            "name": "Normal",
            "surname": "Kullanici",
            "password": "Member123!",
            "role": "member",
            "account_status": "active",
        },
    ]

    users: dict[str, User] = {}

    for item in user_seeds:
        user = db.scalar(select(User).where(User.email == item["email"]))
        if user is None:
            user = User(
                name=item["name"],
                surname=item["surname"],
                email=item["email"],
                password_hash=get_password_hash(item["password"]),
                role_id=roles[item["role"]].id,
                account_status=item["account_status"],
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        users[item["email"]] = user

    return users


# Başlangıç tür verilerini idempotent şekilde oluşturur.
def seed_genres(db: Session) -> dict[str, Genre]:
    genre_names = [
        "Action",
        "Romance",
        "Fantasy",
        "Sci-Fi",
        "Drama",
        "Comedy",
        "Adventure",
        "Mystery",
        "Slice of Life",
        "Thriller",
    ]

    genres: dict[str, Genre] = {}

    for genre_name in genre_names:
        genre = db.scalar(select(Genre).where(Genre.name == genre_name))
        if genre is None:
            genre = Genre(name=genre_name)
            db.add(genre)
            db.commit()
            db.refresh(genre)
        genres[genre_name] = genre

    return genres


# Anime kayıtlarını idempotent şekilde oluşturur ve tür ilişkilerini bağlar.
def seed_animes(db: Session, users: dict[str, User], genres: dict[str, Genre]) -> dict[str, Anime]:
    anime_seeds = resolve_anime_seeds(genres)

    creator_order = [
        users["admin@animeplatform.local"],
        users["editor@animeplatform.local"],
    ]

    animes: dict[str, Anime] = {}

    for index, item in enumerate(anime_seeds):
        anime = db.scalar(select(Anime).where(Anime.slug == item["slug"]))
        if anime is None:
            anime = Anime(
                title=item["title"],
                slug=item["slug"],
                description=item["description"],
                release_year=item["release_year"],
                age_rating=item["age_rating"],
                cover_image_url=item["cover_image_url"],
                created_by=creator_order[index % len(creator_order)].id,
            )
            db.add(anime)
            db.commit()
            db.refresh(anime)

        anime_genres = [genres[name] for name in item["genre_names"]]
        anime.genres = anime_genres
        db.add(anime)
        db.commit()
        db.refresh(anime)

        animes[item["slug"]] = anime

    return animes


# Her anime için en az bir sezon ve her sezon için en az üç bölüm ekler.
def seed_seasons_and_episodes(db: Session, animes: dict[str, Anime]) -> dict[tuple[str, int], Episode]:
    episode_map: dict[tuple[str, int], Episode] = {}

    for anime_slug, anime in animes.items():
        season = db.scalar(
            select(Season).where(
                Season.anime_id == anime.id,
                Season.season_number == 1,
            )
        )

        if season is None:
            season = Season(
                anime_id=anime.id,
                season_number=1,
                title=f"{anime.title} - Sezon 1",
            )
            db.add(season)
            db.commit()
            db.refresh(season)

        # Halka açık, ücretsiz ve gerçekten oynatılabilen test MP4 URL'leri.
        # W3C ve W3Schools CDN'lerinden alınmıştır (CC0 / public domain).
        _sample_videos = [
            "https://media.w3.org/2010/05/sintel/trailer.mp4",
            "https://www.w3schools.com/html/mov_bbb.mp4",
            "https://media.w3.org/2010/05/bunny/trailer.mp4",
        ]

        for episode_number in [1, 2, 3]:
            episode = db.scalar(
                select(Episode).where(
                    Episode.season_id == season.id,
                    Episode.episode_number == episode_number,
                )
            )

            if episode is None:
                is_premium = episode_number == 3 and anime.id % 2 == 0
                video_idx = (list(animes.keys()).index(anime_slug) * 3 + (episode_number - 1)) % len(_sample_videos)
                episode = Episode(
                    season_id=season.id,
                    episode_number=episode_number,
                    title=f"Bölüm {episode_number}",
                    video_url=_sample_videos[video_idx],
                    is_premium=is_premium,
                    duration_seconds=1440,
                )
                db.add(episode)
                db.commit()
                db.refresh(episode)

            episode_map[(anime_slug, episode_number)] = episode

    return episode_map


# Örnek favori, yorum, puan, izleme geçmişi ve abonelik verilerini idempotent şekilde ekler.
def seed_interactions(
    db: Session,
    users: dict[str, User],
    animes: dict[str, Anime],
    episode_map: dict[tuple[str, int], Episode],
) -> None:
    available_slugs = list(animes.keys())
    if not available_slugs:
        return

    def pick_slug(index: int) -> str:
        return available_slugs[index % len(available_slugs)]

    favorite_seeds = [
        ("member@animeplatform.local", pick_slug(0)),
        ("member@animeplatform.local", pick_slug(1)),
        ("editor@animeplatform.local", pick_slug(2)),
        ("admin@animeplatform.local", pick_slug(3)),
    ]

    for user_email, anime_slug in favorite_seeds:
        user = users[user_email]
        anime = animes[anime_slug]
        favorite = db.scalar(
            select(Favorite).where(Favorite.user_id == user.id, Favorite.anime_id == anime.id)
        )
        if favorite is None:
            db.add(Favorite(user_id=user.id, anime_id=anime.id))
            db.commit()

    review_seeds = [
        {
            "user_email": "member@animeplatform.local",
            "anime_slug": pick_slug(0),
            "comment": "Animasyon kalitesi gerçekten etkileyici.",
            "review_status": "approved",
        },
        {
            "user_email": "editor@animeplatform.local",
            "anime_slug": pick_slug(1),
            "comment": "Hikaye akışı ilk bölümlerden sonra çok güçleniyor.",
            "review_status": "approved",
        },
        {
            "user_email": "admin@animeplatform.local",
            "anime_slug": pick_slug(2),
            "comment": "Karakter gelişimi çok başarılı işlenmiş.",
            "review_status": "pending",
        },
    ]

    for item in review_seeds:
        user = users[item["user_email"]]
        anime = animes[item["anime_slug"]]
        review = db.scalar(
            select(Review).where(Review.user_id == user.id, Review.anime_id == anime.id)
        )
        if review is None:
            review = Review(
                user_id=user.id,
                anime_id=anime.id,
                comment=item["comment"],
                review_status=item["review_status"],
            )
            db.add(review)
        else:
            review.comment = item["comment"]
            review.review_status = item["review_status"]
            db.add(review)
        db.commit()

    rating_seeds = [
        ("member@animeplatform.local", pick_slug(0), 9),
        ("member@animeplatform.local", pick_slug(1), 8),
        ("editor@animeplatform.local", pick_slug(2), 9),
        ("admin@animeplatform.local", pick_slug(3), 10),
        ("admin@animeplatform.local", pick_slug(4), 9),
    ]

    for user_email, anime_slug, rating_value in rating_seeds:
        user = users[user_email]
        anime = animes[anime_slug]
        rating = db.scalar(
            select(Rating).where(Rating.user_id == user.id, Rating.anime_id == anime.id)
        )
        if rating is None:
            rating = Rating(user_id=user.id, anime_id=anime.id, rating_value=rating_value)
            db.add(rating)
        else:
            rating.rating_value = rating_value
            db.add(rating)
        db.commit()

    watch_history_seeds = [
        ("member@animeplatform.local", pick_slug(0), 1, 900, False),
        ("member@animeplatform.local", pick_slug(0), 2, 1440, True),
        ("editor@animeplatform.local", pick_slug(1), 1, 700, False),
        ("admin@animeplatform.local", pick_slug(2), 1, 1440, True),
    ]

    for user_email, anime_slug, episode_number, watched_duration, completed_flag in watch_history_seeds:
        user = users[user_email]
        episode = episode_map.get((anime_slug, episode_number))
        if episode is None:
            continue
        history = db.scalar(
            select(WatchHistory).where(
                WatchHistory.user_id == user.id,
                WatchHistory.episode_id == episode.id,
            )
        )
        if history is None:
            history = WatchHistory(
                user_id=user.id,
                episode_id=episode.id,
                watched_duration=watched_duration,
                completed_flag=completed_flag,
            )
            db.add(history)
        else:
            history.watched_duration = watched_duration
            history.completed_flag = completed_flag
            db.add(history)
        db.commit()

    subscription_seeds = [
        ("member@animeplatform.local", "premium_monthly", date(2026, 1, 1), date(2030, 1, 1)),
        ("admin@animeplatform.local", "premium_monthly", date(2026, 1, 1), date(2030, 1, 1)),
    ]

    for user_email, plan_name, start_date, end_date in subscription_seeds:
        user = users[user_email]
        subscription = db.scalar(
            select(Subscription).where(
                Subscription.user_id == user.id,
                Subscription.plan_name == plan_name,
                Subscription.start_date == start_date,
                Subscription.end_date == end_date,
            )
        )
        if subscription is None:
            db.add(
                Subscription(
                    user_id=user.id,
                    plan_name=plan_name,
                    start_date=start_date,
                    end_date=end_date,
                )
            )
            db.commit()


# Seed sürecini tek giriş noktasından çalıştırır.
def run_seed() -> None:
    db = SessionLocal()
    try:
        roles = seed_roles(db)
        users = seed_users(db, roles)
        genres = seed_genres(db)
        animes = seed_animes(db, users, genres)
        episode_map = seed_seasons_and_episodes(db, animes)
        seed_interactions(db, users, animes, episode_map)
        print("Seed verileri başarıyla hazırlandı.")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
