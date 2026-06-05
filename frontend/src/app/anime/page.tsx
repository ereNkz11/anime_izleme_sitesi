"use client";

import { useEffect, useMemo, useState } from "react";

import { AnimeCard } from "@/components/anime/anime-card";
import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { animeService } from "@/services/anime-service";
import type { Anime, Genre } from "@/types/anime";

export default function AnimeListPage() {
  const [animes, setAnimes] = useState<Anime[]>([]);
  const [genres, setGenres] = useState<Genre[]>([]);
  const [page, setPage] = useState(1);
  const [limit] = useState(12);
  const [totalPages, setTotalPages] = useState(0);
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [genreId, setGenreId] = useState<number | undefined>();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchGenres = async () => {
      try {
        const data = await animeService.getGenres();
        setGenres(data);
      } catch {
        setGenres([]);
      }
    };

    fetchGenres();
  }, []);

  useEffect(() => {
    const fetchAnimes = async () => {
      try {
        setLoading(true);
        setError(null);
        const response = await animeService.getAllAnime(page, limit, search || undefined, genreId);
        setAnimes(response.items);
        setTotalPages(response.total_pages);
      } catch (requestError) {
        setError(
          requestError instanceof Error
            ? requestError.message
            : "Anime listesi alınırken beklenmeyen bir hata oluştu.",
        );
      } finally {
        setLoading(false);
      }
    };

    fetchAnimes();
  }, [genreId, limit, page, search]);

  const pageLabel = useMemo(() => {
    if (totalPages === 0) {
      return "Sonuç yok";
    }
    return `${page} / ${totalPages}`;
  }, [page, totalPages]);

  return (
    <section className="space-y-8">
      <div className="space-y-2">
        <h1 className="text-3xl font-bold text-white sm:text-4xl">Anime Kütüphanesi</h1>
        <p className="text-sm text-slate-400 sm:text-base">
          Arama ve tür filtreleri ile tüm anime kataloğunu keşfet.
        </p>
      </div>

      <div className="grid gap-3 rounded-2xl border border-slate-800 bg-slate-900/70 p-4 sm:grid-cols-[1fr_auto_auto]">
        <input
          value={searchInput}
          onChange={(event) => setSearchInput(event.target.value)}
          placeholder="Anime adı ile ara..."
          className="input-field"
        />

        <select
          value={genreId ?? ""}
          onChange={(event) => {
            const value = event.target.value;
            setPage(1);
            setGenreId(value ? Number(value) : undefined);
          }}
          className="input-field"
        >
          <option value="">Tüm türler</option>
          {genres.map((genre) => (
            <option key={genre.id} value={genre.id}>
              {genre.name}
            </option>
          ))}
        </select>

        <button
          onClick={() => {
            setPage(1);
            setSearch(searchInput.trim());
          }}
          className="btn-primary"
          type="button"
        >
          Filtrele
        </button>
      </div>

      {loading ? <LoadingState /> : null}
      {error ? <ErrorState title="Liste yüklenemedi" description={error} /> : null}

      {!loading && !error && animes.length === 0 ? (
        <EmptyState
          title="Anime bulunamadı"
          description="Arama veya filtre ayarlarını değiştirerek tekrar deneyebilirsin."
        />
      ) : null}

      {!loading && !error && animes.length > 0 ? (
        <>
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {animes.map((anime) => (
              <AnimeCard key={anime.id} anime={anime} />
            ))}
          </div>

          <div className="flex items-center justify-between rounded-2xl border border-slate-800 bg-slate-900/70 px-4 py-3">
            <button
              onClick={() => setPage((prev) => Math.max(1, prev - 1))}
              disabled={page <= 1}
              className="btn-secondary disabled:cursor-not-allowed disabled:opacity-50"
              type="button"
            >
              Önceki
            </button>

            <span className="text-sm text-slate-300">Sayfa: {pageLabel}</span>

            <button
              onClick={() => setPage((prev) => (totalPages === 0 ? prev : Math.min(totalPages, prev + 1)))}
              disabled={totalPages === 0 || page >= totalPages}
              className="btn-secondary disabled:cursor-not-allowed disabled:opacity-50"
              type="button"
            >
              Sonraki
            </button>
          </div>
        </>
      ) : null}
    </section>
  );
}
