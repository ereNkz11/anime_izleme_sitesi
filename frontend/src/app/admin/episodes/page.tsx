"use client";

import { useEffect, useState } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { adminService } from "@/services/admin-service";
import { animeService } from "@/services/anime-service";
import type { Anime, Episode, Season } from "@/types/anime";

export default function AdminEpisodesPage() {
  const [animes, setAnimes] = useState<Anime[]>([]);
  const [seasons, setSeasons] = useState<Season[]>([]);
  const [episodes, setEpisodes] = useState<Episode[]>([]);
  const [animeId, setAnimeId] = useState(0);
  const [seasonId, setSeasonId] = useState(0);
  const [episodeNumber, setEpisodeNumber] = useState(1);
  const [title, setTitle] = useState("");
  const [videoUrl, setVideoUrl] = useState("");
  const [durationSeconds, setDurationSeconds] = useState(0);
  const [isPremium, setIsPremium] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    const init = async () => {
      try {
        setLoading(true);
        setError(null);
        const animeResponse = await animeService.getAllAnime(1, 100);
        setAnimes(animeResponse.items);
        if (animeResponse.items.length > 0) {
          setAnimeId(animeResponse.items[0].id);
        }
      } catch (requestError) {
        setError(requestError instanceof Error ? requestError.message : "Anime verisi alınamadı.");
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

    const fetchSeasons = async () => {
      const seasonList = await animeService.getSeasonsByAnime(animeId);
      setSeasons(seasonList);
      const nextSeasonId = seasonList[0]?.id ?? 0;
      setSeasonId(nextSeasonId);
    };

    fetchSeasons().catch(() => {
      setSeasons([]);
      setSeasonId(0);
    });
  }, [animeId]);

  useEffect(() => {
    if (!seasonId) {
      setEpisodes([]);
      return;
    }

    animeService
      .getEpisodesBySeason(seasonId)
      .then((data) => setEpisodes(data))
      .catch(() => setEpisodes([]));
  }, [seasonId]);

  const handleCreateEpisode = async () => {
    if (!seasonId) {
      setMessage("Sezon seçimi zorunludur.");
      return;
    }
    if (episodeNumber < 1) {
      setMessage("Bölüm numarası 1 veya daha büyük olmalı.");
      return;
    }
    if (!title.trim()) {
      setMessage("Bölüm başlığı zorunludur.");
      return;
    }
    if (!videoUrl.trim()) {
      setMessage("Video URL zorunludur.");
      return;
    }
    if (durationSeconds < 0) {
      setMessage("Süre negatif olamaz.");
      return;
    }

    try {
      setMessage(null);
      await adminService.createEpisode({
        season_id: seasonId,
        episode_number: episodeNumber,
        title: title.trim(),
        video_url: videoUrl.trim(),
        is_premium: isPremium,
        duration_seconds: durationSeconds,
      });
      setTitle("");
      setVideoUrl("");
      setDurationSeconds(0);
      setIsPremium(false);
      setMessage("Bölüm eklendi.");
      const data = await animeService.getEpisodesBySeason(seasonId);
      setEpisodes(data);
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Bölüm eklenemedi.");
    }
  };

  if (loading) {
    return <LoadingState title="Bölüm yönetimi yükleniyor" />;
  }

  if (error) {
    return <ErrorState title="Bölüm yönetimi hatası" description={error} />;
  }

  return (
    <section className="space-y-6">
      <h1 className="text-3xl font-bold text-white">Bölüm Yönetimi</h1>
      {message ? <p className="text-sm text-violet-300">{message}</p> : null}

      <article className="card-surface space-y-3 p-5">
        <h2 className="text-lg font-semibold text-white">Yeni Bölüm Ekle</h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <select className="input-field" value={animeId} onChange={(event) => setAnimeId(Number(event.target.value))}>
            {animes.map((anime) => (
              <option key={anime.id} value={anime.id}>
                {anime.title}
              </option>
            ))}
          </select>

          <select className="input-field" value={seasonId} onChange={(event) => setSeasonId(Number(event.target.value))}>
            {seasons.length === 0 ? <option value={0}>Sezon yok</option> : null}
            {seasons.map((season) => (
              <option key={season.id} value={season.id}>
                Sezon {season.season_number} - {season.title}
              </option>
            ))}
          </select>

          <input type="number" min={1} className="input-field" value={episodeNumber} onChange={(event) => setEpisodeNumber(Number(event.target.value))} placeholder="Bölüm no" />
          <input className="input-field" value={title} onChange={(event) => setTitle(event.target.value)} placeholder="Bölüm başlığı *" />
          <input className="input-field" value={videoUrl} onChange={(event) => setVideoUrl(event.target.value)} placeholder="Video URL *" />
          <input type="number" min={0} className="input-field" value={durationSeconds} onChange={(event) => setDurationSeconds(Number(event.target.value))} placeholder="Süre (sn)" />
        </div>

        <label className="flex items-center gap-2 text-sm text-slate-300">
          <input type="checkbox" checked={isPremium} onChange={(event) => setIsPremium(event.target.checked)} className="h-4 w-4 rounded border-slate-600 bg-slate-900" />
          Premium bölüm
        </label>

        <button className="btn-primary" type="button" onClick={handleCreateEpisode}>
          Bölüm Ekle
        </button>
      </article>

      {episodes.length === 0 ? (
        <EmptyState title="Bölüm bulunamadı" description="Seçilen sezon için bölüm kaydı yok." />
      ) : (
        <div className="card-surface overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">No</th>
                <th className="px-4 py-3">Başlık</th>
                <th className="px-4 py-3">Süre</th>
                <th className="px-4 py-3">Premium</th>
              </tr>
            </thead>
            <tbody>
              {episodes.map((episode) => (
                <tr key={episode.id} className="border-b border-slate-800/70">
                  <td className="px-4 py-3 text-slate-200">{episode.id}</td>
                  <td className="px-4 py-3 text-slate-300">{episode.episode_number}</td>
                  <td className="px-4 py-3 text-slate-200">{episode.title}</td>
                  <td className="px-4 py-3 text-slate-300">{episode.duration_seconds}s</td>
                  <td className="px-4 py-3 text-slate-300">{episode.is_premium ? "Evet" : "Hayır"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
