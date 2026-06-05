"use client";

import { useEffect, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { adminService } from "@/services/admin-service";
import { animeService } from "@/services/anime-service";
import type { Anime, Season } from "@/types/anime";

export default function AdminSeasonsPage() {
  const [animes, setAnimes] = useState<Anime[]>([]);
  const [animeId, setAnimeId] = useState<number>(0);
  const [seasonNumber, setSeasonNumber] = useState(1);
  const [title, setTitle] = useState("");
  const [seasons, setSeasons] = useState<Season[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const fetchAnimes = async () => {
    const response = await animeService.getAllAnime(1, 100);
    setAnimes(response.items);
    if (response.items.length > 0 && animeId === 0) {
      setAnimeId(response.items[0].id);
    }
  };

  const fetchSeasons = async (selectedAnimeId: number) => {
    if (!selectedAnimeId) {
      setSeasons([]);
      return;
    }
    const data = await animeService.getSeasonsByAnime(selectedAnimeId);
    setSeasons(data);
  };

  useEffect(() => {
    const init = async () => {
      try {
        setLoading(true);
        setError(null);
        await fetchAnimes();
      } catch (requestError) {
        setError(requestError instanceof Error ? requestError.message : "Veriler alınamadı.");
      } finally {
        setLoading(false);
      }
    };
    init();
  }, []);

  useEffect(() => {
    if (!animeId) {
      return;
    }
    fetchSeasons(animeId).catch(() => setSeasons([]));
  }, [animeId]);

  const handleCreateSeason = async () => {
    if (!animeId) {
      setMessage("Anime seçimi zorunludur.");
      return;
    }
    if (seasonNumber < 1) {
      setMessage("Sezon numarası 1 veya daha büyük olmalı.");
      return;
    }
    if (!title.trim()) {
      setMessage("Sezon başlığı zorunludur.");
      return;
    }

    try {
      setMessage(null);
      await adminService.createSeason({ anime_id: animeId, season_number: seasonNumber, title: title.trim() });
      setTitle("");
      setMessage("Sezon eklendi.");
      await fetchSeasons(animeId);
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Sezon eklenemedi.");
    }
  };

  if (loading) {
    return <LoadingState title="Sezon yönetimi yükleniyor" />;
  }

  if (error) {
    return <ErrorState title="Sezon yönetimi hatası" description={error} />;
  }

  return (
    <section className="space-y-6">
      <h1 className="text-3xl font-bold text-white">Sezon Yönetimi</h1>
      {message ? <p className="text-sm text-violet-300">{message}</p> : null}

      <article className="card-surface space-y-3 p-5">
        <h2 className="text-lg font-semibold text-white">Yeni Sezon Ekle</h2>
        <div className="grid gap-3 sm:grid-cols-3">
          <select className="input-field" value={animeId} onChange={(event) => setAnimeId(Number(event.target.value))}>
            <option value={0}>Anime seç</option>
            {animes.map((anime) => (
              <option key={anime.id} value={anime.id}>
                {anime.title}
              </option>
            ))}
          </select>
          <input type="number" min={1} className="input-field" value={seasonNumber} onChange={(event) => setSeasonNumber(Number(event.target.value))} placeholder="Sezon no" />
          <input className="input-field" value={title} onChange={(event) => setTitle(event.target.value)} placeholder="Sezon başlığı *" />
        </div>
        <button className="btn-primary" type="button" onClick={handleCreateSeason}>
          Sezon Ekle
        </button>
      </article>

      {seasons.length === 0 ? (
        <EmptyState title="Sezon bulunamadı" description="Seçilen anime için henüz sezon yok." />
      ) : (
        <div className="card-surface overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Anime ID</th>
                <th className="px-4 py-3">Sezon</th>
                <th className="px-4 py-3">Başlık</th>
              </tr>
            </thead>
            <tbody>
              {seasons.map((season) => (
                <tr key={season.id} className="border-b border-slate-800/70">
                  <td className="px-4 py-3 text-slate-200">{season.id}</td>
                  <td className="px-4 py-3 text-slate-300">{season.anime_id}</td>
                  <td className="px-4 py-3 text-slate-300">{season.season_number}</td>
                  <td className="px-4 py-3 text-slate-200">{season.title}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
