from __future__ import annotations

from datetime import date

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, selectinload

from app.models.anime import Anime
from app.models.episode import Episode
from app.models.favorite import Favorite
from app.models.rating import Rating
from app.models.review import Review
from app.models.role import Role
from app.models.subscription import Subscription
from app.models.user import User
from app.models.watch_history import WatchHistory


class AdminRepository:
    """Admin modülüne ait veri erişim ve istatistik işlemlerini yönetir."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # Tüm kullanıcıları rol bilgisiyle birlikte listeler.
    def list_users(self) -> list[User]:
        statement = select(User).options(selectinload(User.role)).order_by(User.created_at.desc())
        return list(self.db.scalars(statement).all())

    # Kimliğe göre kullanıcıyı rol bilgisiyle birlikte döndürür.
    def get_user_by_id(self, user_id: int) -> User | None:
        statement = select(User).options(selectinload(User.role)).where(User.id == user_id)
        return self.db.scalar(statement)

    # İsim ile rol kaydını getirir.
    def get_role_by_name(self, role_name: str) -> Role | None:
        statement = select(Role).where(func.lower(Role.name) == role_name.strip().lower())
        return self.db.scalar(statement)

    # Kullanıcı kaydını günceller.
    def update_user(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return self.get_user_by_id(user.id) or user

    # Kullanıcı kaydını siler.
    def delete_user(self, user: User) -> None:
        self.db.delete(user)
        self.db.commit()

    # Tüm yorumları oluşturulma zamanına göre listeler.
    def list_comments(self) -> list[Review]:
        statement = select(Review).order_by(Review.created_at.desc())
        return list(self.db.scalars(statement).all())

    # Kimliğe göre yorum kaydını döndürür.
    def get_comment_by_id(self, comment_id: int) -> Review | None:
        statement = select(Review).where(Review.id == comment_id)
        return self.db.scalar(statement)

    # Yorum kaydını günceller.
    def update_comment(self, comment: Review) -> Review:
        self.db.add(comment)
        self.db.commit()
        self.db.refresh(comment)
        return comment

    # Tüm abonelikleri kullanıcı bilgisiyle birlikte listeler.
    def list_subscriptions(self) -> list[Subscription]:
        statement = (
            select(Subscription)
            .options(selectinload(Subscription.user))
            .order_by(Subscription.created_at.desc())
        )
        return list(self.db.scalars(statement).all())

    # Toplam kullanıcı sayısını döndürür.
    def count_users(self) -> int:
        statement = select(func.count(User.id))
        return int(self.db.scalar(statement) or 0)

    # Toplam anime sayısını döndürür.
    def count_animes(self) -> int:
        statement = select(func.count(Anime.id))
        return int(self.db.scalar(statement) or 0)

    # Toplam bölüm sayısını döndürür.
    def count_episodes(self) -> int:
        statement = select(func.count(Episode.id))
        return int(self.db.scalar(statement) or 0)

    # Toplam yorum sayısını döndürür.
    def count_comments(self) -> int:
        statement = select(func.count(Review.id))
        return int(self.db.scalar(statement) or 0)

    # Aktif premium kullanıcı sayısını döndürür.
    def count_premium_users(self, today: date) -> int:
        statement = (
            select(func.count(func.distinct(Subscription.user_id)))
            .where(Subscription.start_date <= today, Subscription.end_date >= today)
        )
        return int(self.db.scalar(statement) or 0)

    # En çok favorilenen anime kayıtlarını döndürür.
    def get_top_favorited_animes(self, limit: int = 5) -> list[tuple[int, str, str, int]]:
        statement = (
            select(
                Anime.id,
                Anime.title,
                Anime.slug,
                func.count(Favorite.id).label("favorite_count"),
            )
            .join(Favorite, Favorite.anime_id == Anime.id)
            .group_by(Anime.id, Anime.title, Anime.slug)
            .order_by(desc("favorite_count"), Anime.id.asc())
            .limit(limit)
        )
        return list(self.db.execute(statement).all())

    # En yüksek puanlı anime kayıtlarını döndürür.
    def get_top_rated_animes(self, limit: int = 5) -> list[tuple[int, str, str, float, int]]:
        statement = (
            select(
                Anime.id,
                Anime.title,
                Anime.slug,
                func.avg(Rating.rating_value).label("average_rating"),
                func.count(Rating.id).label("rating_count"),
            )
            .join(Rating, Rating.anime_id == Anime.id)
            .group_by(Anime.id, Anime.title, Anime.slug)
            .order_by(desc("average_rating"), desc("rating_count"), Anime.id.asc())
            .limit(limit)
        )
        return [
            (anime_id, title, slug, float(average_rating), int(rating_count))
            for anime_id, title, slug, average_rating, rating_count in self.db.execute(statement).all()
        ]

    # En çok yorum alan anime kayıtlarını döndürür.
    def get_top_reviewed_animes(self, limit: int = 5) -> list[tuple[int, str, str, int]]:
        statement = (
            select(
                Anime.id,
                Anime.title,
                Anime.slug,
                func.count(Review.id).label("review_count"),
            )
            .join(Review, Review.anime_id == Anime.id)
            .group_by(Anime.id, Anime.title, Anime.slug)
            .order_by(desc("review_count"), Anime.id.asc())
            .limit(limit)
        )
        return list(self.db.execute(statement).all())

    # Son N günde izleme geçmişinde aktif olan benzersiz kullanıcı sayısını döndürür.
    def count_active_watch_users_since(self, since_date: date) -> int:
        statement = select(func.count(func.distinct(WatchHistory.user_id))).where(
            func.date(WatchHistory.last_watched_at) >= since_date,
        )
        return int(self.db.scalar(statement) or 0)

    # Son N günde toplam izleme süresini dakika bazında döndürür.
    def sum_watch_minutes_since(self, since_date: date) -> int:
        statement = select(func.coalesce(func.sum(WatchHistory.watched_duration), 0)).where(
            func.date(WatchHistory.last_watched_at) >= since_date,
        )
        seconds = int(self.db.scalar(statement) or 0)
        return seconds // 60

    # Son N gün için günlük yeni kullanıcı sayılarını döndürür.
    def get_daily_new_users(self, since_date: date) -> list[tuple[date, int]]:
        statement = (
            select(
                func.date(User.created_at).label("metric_date"),
                func.count(User.id).label("metric_value"),
            )
            .where(func.date(User.created_at) >= since_date)
            .group_by(func.date(User.created_at))
            .order_by(func.date(User.created_at).asc())
        )
        return [(metric_date, int(metric_value)) for metric_date, metric_value in self.db.execute(statement).all()]

    # Son N gün için günlük toplam izleme dakikasını döndürür.
    def get_daily_watch_minutes(self, since_date: date) -> list[tuple[date, int]]:
        statement = (
            select(
                func.date(WatchHistory.last_watched_at).label("metric_date"),
                func.coalesce(func.sum(WatchHistory.watched_duration), 0).label("metric_value"),
            )
            .where(func.date(WatchHistory.last_watched_at) >= since_date)
            .group_by(func.date(WatchHistory.last_watched_at))
            .order_by(func.date(WatchHistory.last_watched_at).asc())
        )
        return [
            (metric_date, int(metric_value) // 60)
            for metric_date, metric_value in self.db.execute(statement).all()
        ]
