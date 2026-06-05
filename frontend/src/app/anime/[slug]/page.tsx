"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { ErrorState, LoadingState } from "@/components/ui/state-messages";
import { animeService } from "@/services/anime-service";
import { authService } from "@/services/auth-service";
import { favoriteService } from "@/services/favorite-service";
import { resolveCoverImage } from "@/services/media-utils";
import { ratingService } from "@/services/rating-service";
import { reviewService } from "@/services/review-service";
import type { Anime, Episode, Season } from "@/types/anime";
import type { RatingSummary, Review } from "@/types/common";

interface SeasonWithEpisodes {
  season: Season;
  episodes: Episode[];
}

export default function AnimeDetailPage() {
  const params = useParams<{ slug: string }>();
  const slug = params?.slug;

  const [anime, setAnime] = useState<Anime | null>(null);
  const [seasonData, setSeasonData] = useState<SeasonWithEpisodes[]>([]);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [ratingSummary, setRatingSummary] = useState<RatingSummary | null>(null);
  const [isFavorite, setIsFavorite] = useState(false);
  const [reviewInput, setReviewInput] = useState("");
  const [ratingInput, setRatingInput] = useState<number>(5);
  const [hoveredRating, setHoveredRating] = useState<number>(0);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [selectedSeasonId, setSelectedSeasonId] = useState<number>(0);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const isAuthenticated = authService.isAuthenticated();

  const fetchDetail = async () => {
    if (!slug) {
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const animeData = await animeService.getAnimeBySlug(slug);
      setAnime(animeData);

      const [seasons, reviewData] = await Promise.all([
        animeService.getSeasonsByAnime(animeData.id),
        reviewService.getReviewsByAnime(animeData.id),
      ]);

      const episodesBySeason = await Promise.all(
        seasons.map(async (season) => {
          const episodes = await animeService.getEpisodesBySeason(season.id);
          return { season, episodes };
        }),
      );

      setSeasonData(episodesBySeason);
      setSelectedSeasonId(episodesBySeason[0]?.season.id ?? 0);
      setReviews(reviewData);

      if (isAuthenticated) {
        const [summary, myFavorites] = await Promise.all([
          ratingService.getAnimeRating(animeData.id),
          favoriteService.getMyFavorites(),
        ]);
        setRatingSummary(summary);
        if (summary.my_rating) {
          setRatingInput(summary.my_rating);
        }
        setIsFavorite(myFavorites.some((item) => item.anime_id === animeData.id));
      } else {
        setRatingSummary(null);
        setIsFavorite(false);
      }
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Anime detayları yüklenirken beklenmeyen bir hata oluştu.",
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDetail();
  }, [slug]);

  const hasEpisodes = useMemo(
    () => seasonData.some((seasonItem) => seasonItem.episodes.length > 0),
    [seasonData],
  );
  const visibleSeasonData = useMemo(
    () => seasonData.find((item) => item.season.id === selectedSeasonId) ?? null,
    [seasonData, selectedSeasonId],
  );

  const submitReview = async () => {
    if (!anime || !reviewInput.trim()) {
      return;
    }

    try {
      setActionLoading(true);
      setMessage(null);
      await reviewService.addReview(anime.id, { comment: reviewInput.trim() });
      setReviewInput("");
      setMessage("Yorum gönderildi. Onaylandıktan sonra listede görünecek.");
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Yorum gönderilemedi.");
    } finally {
      setActionLoading(false);
    }
  };

  const submitRating = async () => {
    if (!anime) {
      return;
    }

    if (!isAuthenticated) {
      setMessage("Puan vermek için giriş yapmalısın.");
      return;
    }

    try {
      setActionLoading(true);
      setMessage(null);
      await ratingService.rateAnime(anime.id, { rating_value: ratingInput });
      const summary = await ratingService.getAnimeRating(anime.id);
      setRatingSummary(summary);
      setMessage("Puanın kaydedildi.");
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Puanlama başarısız.");
    } finally {
      setActionLoading(false);
    }
  };

  const toggleFavorite = async () => {
    if (!anime) {
      return;
    }

    try {
      setActionLoading(true);
      setMessage(null);
      if (isFavorite) {
        await favoriteService.removeFavorite(anime.id);
        setIsFavorite(false);
        setMessage("Favorilerden kaldırıldı.");
      } else {
        await favoriteService.addFavorite(anime.id);
        setIsFavorite(true);
        setMessage("Favorilere eklendi.");
      }
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Favori işlemi başarısız.");
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return <LoadingState />;
  }

  if (error) {
    return <ErrorState title="Anime detayı yüklenemedi" description={error} />;
  }

  if (!anime) {
    return <ErrorState title="Anime bulunamadı" description="Geçersiz bağlantı olabilir." />;
  }

  return (
    <section className="space-y-8">
      <div className="card-surface grid gap-6 p-5 sm:p-7 lg:grid-cols-[220px_1fr]">
        <div className="aspect-[3/4] overflow-hidden rounded-xl border border-slate-800 bg-slate-950">
          <img src={resolveCoverImage(anime.cover_image_url)} alt={anime.title} className="h-full w-full object-cover" />
        </div>

        <div className="space-y-4">
          <h1 className="text-3xl font-bold text-white">{anime.title}</h1>
          <p className="text-sm leading-7 text-slate-300">{anime.description || "Açıklama bulunmuyor."}</p>
          <div className="flex flex-wrap gap-2 text-xs text-slate-300">
            {anime.genres.map((genre) => (
              <span key={genre.id} className="rounded-full border border-slate-700 px-3 py-1">
                {genre.name}
              </span>
            ))}
          </div>

          <div className="flex flex-wrap items-center gap-2 text-sm text-slate-300">
            <span>Puan: {ratingSummary?.average_rating?.toFixed(1) ?? "-"}</span>
            <span>•</span>
            <span>Oy: {ratingSummary?.total_ratings ?? 0}</span>
            <span>•</span>
            <span>Yıl: {anime.release_year ?? "-"}</span>
            <span>•</span>
            <span>Yaş sınırı: {anime.age_rating ?? "-"}</span>
          </div>

          {isAuthenticated ? (
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={toggleFavorite}
                disabled={actionLoading}
                className="btn-secondary disabled:opacity-50"
              >
                {isFavorite ? "Favoriden Kaldır" : "Favorilere Ekle"}
              </button>
            </div>
          ) : (
            <p className="text-sm text-slate-400">
              Favori, puan ve yorum için <Link href="/login" className="text-violet-300">giriş yap</Link>.
            </p>
          )}
        </div>
      </div>

      {message ? <p className="text-sm text-violet-300">{message}</p> : null}

      <div className="card-surface grid gap-4 p-5 sm:grid-cols-2 sm:p-6">
        <div className="space-y-3">
          <h2 className="text-lg font-semibold text-white">Puan Ver</h2>
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-1" role="radiogroup" aria-label="10 üzerinden yıldız puanı">
              {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((score) => {
                const isActive = (hoveredRating || ratingInput) >= score;
                return (
                  <button
                    key={score}
                    type="button"
                    role="radio"
                    aria-checked={ratingInput === score}
                    aria-label={`${score} yıldız`}
                    onMouseEnter={() => setHoveredRating(score)}
                    onMouseLeave={() => setHoveredRating(0)}
                    onFocus={() => setHoveredRating(score)}
                    onBlur={() => setHoveredRating(0)}
                    onClick={() => setRatingInput(score)}
                    className={`text-2xl leading-none transition ${isActive ? "text-yellow-400" : "text-slate-500"}`}
                  >
                    ★
                  </button>
                );
              })}
            </div>
            <p className="text-sm text-slate-300">Seçili puan: {ratingInput}/10</p>
          </div>
          {isAuthenticated ? (
            <button type="button" onClick={submitRating} disabled={actionLoading} className="btn-primary">
              Puanı Kaydet
            </button>
          ) : (
            <p className="text-sm text-slate-400">
              Puanı kaydetmek için <Link href="/login" className="text-violet-300">giriş yap</Link>.
            </p>
          )}
        </div>

        <div className="space-y-3">
          <h2 className="text-lg font-semibold text-white">Yorum Yaz</h2>
          <textarea
            value={reviewInput}
            onChange={(event) => setReviewInput(event.target.value)}
            rows={4}
            className="input-field"
            placeholder="Anime hakkındaki görüşünü yaz..."
            disabled={!isAuthenticated}
          />
          {isAuthenticated ? (
            <button type="button" onClick={submitReview} disabled={actionLoading} className="btn-primary">
              Yorumu Gönder
            </button>
          ) : (
            <p className="text-sm text-slate-400">
              Yorum göndermek için <Link href="/login" className="text-violet-300">giriş yap</Link>.
            </p>
          )}
        </div>
      </div>

      <div className="space-y-4">
        <h2 className="text-2xl font-semibold text-white">Bölümler</h2>
        {!hasEpisodes ? (
          <p className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-sm text-slate-400">
            Bu anime için henüz bölüm bulunmuyor.
          </p>
        ) : (
          <div className="space-y-4">
            <div className="card-surface p-4">
              <label className="block space-y-2 text-sm text-slate-300">
                Sezon seç
                <select
                  value={selectedSeasonId}
                  onChange={(event) => setSelectedSeasonId(Number(event.target.value))}
                  className="input-field"
                >
                  {seasonData.map((item) => (
                    <option key={item.season.id} value={item.season.id}>
                      Sezon {item.season.season_number} - {item.season.title}
                    </option>
                  ))}
                </select>
              </label>
            </div>
            {visibleSeasonData ? (
              <article key={visibleSeasonData.season.id} className="card-surface p-4">
                <h3 className="text-lg font-semibold text-white">
                  Sezon {visibleSeasonData.season.season_number} - {visibleSeasonData.season.title}
                </h3>
                <div className="mt-3 grid gap-2">
                  {visibleSeasonData.episodes.map((episode) => (
                    <Link
                      key={episode.id}
                      href={`/watch/${episode.id}`}
                      className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-950/70 px-4 py-3 text-sm transition hover:border-violet-500/60"
                    >
                      <span>
                        Bölüm {episode.episode_number}: {episode.title}
                      </span>
                      <span className="text-xs text-slate-400">
                        {episode.is_premium ? "Premium" : "Ücretsiz"}
                      </span>
                    </Link>
                  ))}
                </div>
              </article>
            ) : null}
          </div>
        )}
      </div>

      <div className="space-y-3">
        <h2 className="text-2xl font-semibold text-white">Onaylı Yorumlar</h2>
        {reviews.length === 0 ? (
          <p className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-sm text-slate-400">
            Henüz onaylı yorum yok.
          </p>
        ) : (
          <div className="space-y-3">
            {reviews.map((review) => (
              <article key={review.id} className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
                <div className="mb-2 flex items-center gap-2">
                  <img
                    src={review.reviewer_avatar_url || "/images/placeholders/anime-cover.jpg"}
                    alt={review.reviewer_name}
                    className="h-7 w-7 rounded-full object-cover"
                  />
                  <p className="text-xs text-slate-300">{review.reviewer_name}</p>
                </div>
                <p className="text-sm leading-7 text-slate-200">{review.comment}</p>
                <p className="mt-2 text-xs text-slate-500">
                  {new Date(review.created_at).toLocaleDateString("tr-TR")}
                </p>
              </article>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
