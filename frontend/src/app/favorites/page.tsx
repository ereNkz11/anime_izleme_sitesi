"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { AnimeCard } from "@/components/anime/anime-card";
import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { animeService } from "@/services/anime-service";
import { authService } from "@/services/auth-service";
import { favoriteService } from "@/services/favorite-service";
import type { Anime } from "@/types/anime";
import type { Favorite } from "@/types/common";

export default function FavoritesPage() {
  const [favorites, setFavorites] = useState<Favorite[]>([]);
  const [animes, setAnimes] = useState<Anime[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const isAuthenticated = authService.isAuthenticated();

  useEffect(() => {
    const fetchFavorites = async () => {
      if (!isAuthenticated) {
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError(null);

        const [favoriteItems, animeResponse] = await Promise.all([
          favoriteService.getMyFavorites(),
          animeService.getAllAnime(1, 100),
        ]);

        const favoriteAnimeIds = new Set(favoriteItems.map((item) => item.anime_id));
        const favoriteAnimes = animeResponse.items.filter((anime) => favoriteAnimeIds.has(anime.id));

        setFavorites(favoriteItems);
        setAnimes(favoriteAnimes);
      } catch (requestError) {
        setError(
          requestError instanceof Error
            ? requestError.message
            : "Favoriler yüklenirken beklenmeyen bir hata oluştu.",
        );
      } finally {
        setLoading(false);
      }
    };

    fetchFavorites();
  }, [isAuthenticated]);

  const subtitle = useMemo(() => {
    if (!isAuthenticated) {
      return "Favorilerini görmek için giriş yap.";
    }
    return `${favorites.length} favori anime bulundu.`;
  }, [favorites.length, isAuthenticated]);

  return (
    <section className="space-y-6">
      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-white">Favorilerim</h1>
        <p className="text-sm text-slate-400">{subtitle}</p>
      </div>

      {!isAuthenticated ? (
        <EmptyState
          title="Oturum açık değil"
          description="Favori listene erişmek için giriş yapman gerekiyor."
          action={
            <Link href="/login" className="btn-primary inline-flex">
              Giriş Yap
            </Link>
          }
        />
      ) : null}

      {loading ? <LoadingState /> : null}
      {error ? <ErrorState title="Favoriler alınamadı" description={error} /> : null}

      {!loading && !error && isAuthenticated && animes.length === 0 ? (
        <EmptyState
          title="Favori anime bulunmuyor"
          description="Anime detay sayfalarından favorilere anime ekleyebilirsin."
        />
      ) : null}

      {!loading && !error && animes.length > 0 ? (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {animes.map((anime) => (
            <AnimeCard key={anime.id} anime={anime} />
          ))}
        </div>
      ) : null}
    </section>
  );
}
