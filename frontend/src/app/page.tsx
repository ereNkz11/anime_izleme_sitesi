"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { LoginModal } from "@/components/auth/login-modal";
import { HomeAnimeGrid } from "@/components/home/home-anime-grid";
import { HomeHero } from "@/components/home/home-hero";
import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { authService } from "@/services/auth-service";
import { animeService } from "@/services/anime-service";
import type { Anime } from "@/types/anime";
import type { Genre } from "@/types/anime";
import type { LatestEpisodeAnnouncement } from "@/types/anime";
import type { User } from "@/types/user";

export default function HomePage() {
  const [animes, setAnimes] = useState<Anime[]>([]);
  const [genres, setGenres] = useState<Genre[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isLoginOpen, setIsLoginOpen] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [latestEpisodes, setLatestEpisodes] = useState<LatestEpisodeAnnouncement[]>([]);

  useEffect(() => {
    const fetchFeatured = async () => {
      try {
        setLoading(true);
        setError(null);
        const [response, genreList] = await Promise.all([
          animeService.getAllAnime(1, 20),
          animeService.getGenres(),
        ]);
        setAnimes(response.items);
        setGenres(genreList);
        const latest = await animeService.getLatestEpisodes(10);
        setLatestEpisodes(latest);
      } catch (requestError) {
        setError(
          requestError instanceof Error
            ? requestError.message
            : "Ana sayfa verileri alınırken beklenmeyen bir hata oluştu.",
        );
      } finally {
        setLoading(false);
      }
    };

    setIsAuthenticated(authService.isAuthenticated());
    if (authService.isAuthenticated()) {
      authService.getCurrentUser().then(setCurrentUser).catch(() => setCurrentUser(null));
    }
    fetchFeatured();
  }, []);

  const featuredItems = animes.slice(0, 3);

  return (
    <>
      <section className="space-y-8">
        <HomeHero
          items={featuredItems}
          onOpenLogin={() => setIsLoginOpen(true)}
          isAuthenticated={isAuthenticated}
        />

        <div className="space-y-4" data-aos="fade-up">
          <h2 className="text-xl font-semibold text-white sm:text-2xl">Kategoriler</h2>
          <div className="flex gap-3 overflow-x-auto pb-2">
            <Link href="/anime" className="btn-primary whitespace-nowrap text-xs sm:text-sm">
              Tüm Animeler
            </Link>
            {genres.slice(0, 10).map((genre) => (
              <Link
                key={genre.id}
                href={`/search?genre=${genre.id}`}
                className="btn-secondary whitespace-nowrap text-xs sm:text-sm"
              >
                {genre.name}
              </Link>
            ))}
          </div>
        </div>

        {latestEpisodes.length > 0 ? (
          <div className="space-y-4">
            <h2 className="text-2xl font-semibold text-white">Yeni Eklenen Bölümler</h2>
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
              {latestEpisodes.map((entry) => (
                <Link
                  key={entry.episode_id}
                  href={`/watch/${entry.episode_id}`}
                  className="group card-surface block p-4 transition hover:-translate-y-0.5 hover:border-violet-500/60"
                >
                  <div className="mb-2 flex items-center justify-between">
                    <span className="rounded-full border border-violet-500/40 bg-violet-500/10 px-2.5 py-1 text-[11px] font-medium text-violet-200">
                      Yeni Bölüm
                    </span>
                    <span className={`rounded-full px-2.5 py-1 text-[11px] font-medium ${entry.is_premium ? "bg-amber-500/15 text-amber-200" : "bg-emerald-500/15 text-emerald-200"}`}>
                      {entry.is_premium ? "Premium" : "Ücretsiz"}
                    </span>
                  </div>
                  <p className="text-sm font-semibold text-white group-hover:text-violet-200">{entry.anime_title}</p>
                  <p className="mt-1 text-xs text-slate-300">
                    {entry.season_number}. sezon • {entry.episode_number}. bölüm • {entry.episode_title}
                  </p>
                  <p className="mt-2 text-[11px] text-slate-500">
                    {new Date(entry.created_at).toLocaleDateString("tr-TR")}
                  </p>
                </Link>
              ))}
            </div>
          </div>
        ) : null}

        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-semibold text-white">Önerilen İçerikler</h2>
            <Link href="/anime" className="text-sm font-medium text-violet-300 transition hover:text-violet-200">
              Tümünü Gör
            </Link>
          </div>

          {loading ? <LoadingState /> : null}
          {error ? <ErrorState title="Ana sayfa yüklenemedi" description={error} /> : null}

          {!loading && !error && animes.length === 0 ? (
            <EmptyState
              title="Önerilen anime bulunamadı"
              description="Kısa süre sonra yeniden deneyebilirsin."
            />
          ) : null}

          {!loading && !error && animes.length > 0 ? <HomeAnimeGrid animes={animes} /> : null}
        </div>

        {currentUser?.role.name === "admin" ? (
          <div>
            <Link href="/admin" className="btn-primary">Admin panele git</Link>
          </div>
        ) : null}
      </section>

      <LoginModal
        isOpen={isLoginOpen}
        onClose={() => setIsLoginOpen(false)}
        onSuccess={() => setIsAuthenticated(true)}
      />
    </>
  );
}
