"use client";

import { useEffect, useState, type Dispatch, type SetStateAction } from "react";

import { EmptyState, ErrorState, LoadingState } from "@/components/ui/state-messages";
import { adminService } from "@/services/admin-service";
import { animeService } from "@/services/anime-service";
import type { Anime, Genre } from "@/types/anime";

interface AnimeForm {
  mal_id: string;
  title: string;
  slug: string;
  description: string;
  release_year: string;
  age_rating: string;
  cover_image_url: string;
  season_number: string;
  season_title: string;
  genre_ids: number[];
}

const initialForm: AnimeForm = {
  mal_id: "",
  title: "",
  slug: "",
  description: "",
  release_year: "",
  age_rating: "",
  cover_image_url: "",
  season_number: "1",
  season_title: "1. Sezon",
  genre_ids: [],
};

export default function AdminAnimePage() {
  const [animes, setAnimes] = useState<Anime[]>([]);
  const [genres, setGenres] = useState<Genre[]>([]);
  const [createForm, setCreateForm] = useState<AnimeForm>(initialForm);
  const [editAnimeId, setEditAnimeId] = useState<number | null>(null);
  const [editForm, setEditForm] = useState<AnimeForm>(initialForm);
  const [newGenreName, setNewGenreName] = useState("");
  const [editGenreById, setEditGenreById] = useState<Record<number, string>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [animeResponse, genreList] = await Promise.all([
        animeService.getAllAnime(1, 100),
        animeService.getGenres(),
      ]);
      setAnimes(animeResponse.items);
      setGenres(genreList);
      setEditGenreById(Object.fromEntries(genreList.map((genre) => [genre.id, genre.name])));
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Anime verisi alınamadı.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const normalizePayload = (form: AnimeForm) => ({
    mal_id: form.mal_id ? Number(form.mal_id) : null,
    title: form.title.trim(),
    slug: form.slug.trim() || null,
    description: form.description.trim() || null,
    release_year: form.release_year ? Number(form.release_year) : null,
    age_rating: form.age_rating.trim() || null,
    cover_image_url: form.cover_image_url.trim() || null,
    genre_ids: form.genre_ids,
  });

  const validate = (form: AnimeForm): string | null => {
    if (!form.title.trim()) {
      return "Anime başlığı zorunludur.";
    }
    if (form.release_year && (Number(form.release_year) < 1900 || Number(form.release_year) > 2100)) {
      return "Yıl 1900 ile 2100 arasında olmalıdır.";
    }
    if (form.season_number && Number(form.season_number) < 1) {
      return "Sezon numarası 1 veya daha büyük olmalıdır.";
    }
    return null;
  };

  const handleCreate = async () => {
    const validationError = validate(createForm);
    if (validationError) {
      setMessage(validationError);
      return;
    }

    try {
      setMessage(null);
      const createdAnime = await adminService.createAnime(normalizePayload(createForm));

      const selectedSeasonNumber = Number(createForm.season_number || "1");
      const selectedSeasonTitle = createForm.season_title.trim() || `${selectedSeasonNumber}. Sezon`;

      if (selectedSeasonNumber !== 1 || selectedSeasonTitle !== "1. Sezon") {
        await adminService.createSeason({
          anime_id: createdAnime.id,
          season_number: selectedSeasonNumber,
          title: selectedSeasonTitle,
        });
      }

      setCreateForm(initialForm);
      setMessage("Anime eklendi.");
      await fetchData();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Anime eklenemedi.");
    }
  };

  const startEdit = (anime: Anime) => {
    setEditAnimeId(anime.id);
    setEditForm({
      mal_id: anime.mal_id ? String(anime.mal_id) : "",
      title: anime.title,
      slug: anime.slug,
      description: anime.description ?? "",
      release_year: anime.release_year ? String(anime.release_year) : "",
      age_rating: anime.age_rating ?? "",
      cover_image_url: anime.cover_image_url ?? "",
      season_number: "1",
      season_title: "1. Sezon",
      genre_ids: anime.genres.map((genre) => genre.id),
    });
  };

  const handleUpdate = async () => {
    if (!editAnimeId) {
      return;
    }

    const validationError = validate(editForm);
    if (validationError) {
      setMessage(validationError);
      return;
    }

    try {
      setMessage(null);
      await adminService.updateAnime(editAnimeId, normalizePayload(editForm));
      setEditAnimeId(null);
      setMessage("Anime güncellendi.");
      await fetchData();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Anime güncellenemedi.");
    }
  };

  const handleDelete = async (animeId: number) => {
    try {
      setMessage(null);
      await adminService.deleteAnime(animeId);
      setMessage("Anime silindi.");
      await fetchData();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Anime silinemedi.");
    }
  };

  const handleCreateGenre = async () => {
    const trimmed = newGenreName.trim();
    if (!trimmed) {
      setMessage("Tür adı zorunludur.");
      return;
    }

    try {
      setMessage(null);
      await adminService.createGenre({ name: trimmed });
      setNewGenreName("");
      setMessage("Tür eklendi.");
      await fetchData();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Tür eklenemedi.");
    }
  };

  const handleUpdateGenre = async (genreId: number) => {
    const name = (editGenreById[genreId] ?? "").trim();
    if (!name) {
      setMessage("Tür adı zorunludur.");
      return;
    }

    try {
      setMessage(null);
      await adminService.updateGenre(genreId, { name });
      setMessage("Tür güncellendi.");
      await fetchData();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Tür güncellenemedi.");
    }
  };

  const handleDeleteGenre = async (genreId: number) => {
    try {
      setMessage(null);
      await adminService.deleteGenre(genreId);
      setMessage("Tür silindi.");
      await fetchData();
    } catch (requestError) {
      setMessage(requestError instanceof Error ? requestError.message : "Tür silinemedi.");
    }
  };

  const toggleGenre = (
    formSetter: Dispatch<SetStateAction<AnimeForm>>,
    genreId: number,
  ) => {
    formSetter((prev) => ({
      ...prev,
      genre_ids: prev.genre_ids.includes(genreId)
        ? prev.genre_ids.filter((id) => id !== genreId)
        : [...prev.genre_ids, genreId],
    }));
  };

  if (loading) {
    return <LoadingState title="Anime yönetimi yükleniyor" />;
  }

  if (error) {
    return <ErrorState title="Anime yönetimi hatası" description={error} />;
  }

  return (
    <section className="space-y-6">
      <h1 className="text-3xl font-bold text-white">Anime Yönetimi</h1>
      {message ? <p className="text-sm text-violet-300">{message}</p> : null}

      <article className="card-surface space-y-3 p-5">
        <h2 className="text-lg font-semibold text-white">Yeni Anime Ekle</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          <input className="input-field" placeholder="Başlık *" value={createForm.title} onChange={(event) => setCreateForm((prev) => ({ ...prev, title: event.target.value }))} />
          <input className="input-field" placeholder="Slug (opsiyonel)" value={createForm.slug} onChange={(event) => setCreateForm((prev) => ({ ...prev, slug: event.target.value }))} />
          <input className="input-field" placeholder="MAL ID" value={createForm.mal_id} onChange={(event) => setCreateForm((prev) => ({ ...prev, mal_id: event.target.value }))} />
          <input className="input-field" placeholder="Yayın yılı" value={createForm.release_year} onChange={(event) => setCreateForm((prev) => ({ ...prev, release_year: event.target.value }))} />
          <input className="input-field" placeholder="Yaş derecesi" value={createForm.age_rating} onChange={(event) => setCreateForm((prev) => ({ ...prev, age_rating: event.target.value }))} />
          <input className="input-field" placeholder="Kapak görsel URL" value={createForm.cover_image_url} onChange={(event) => setCreateForm((prev) => ({ ...prev, cover_image_url: event.target.value }))} />
          <input className="input-field" type="number" min={1} placeholder="Sezon no (varsayılan 1)" value={createForm.season_number} onChange={(event) => setCreateForm((prev) => ({ ...prev, season_number: event.target.value }))} />
          <input className="input-field" placeholder="Sezon adı (varsayılan 1. Sezon)" value={createForm.season_title} onChange={(event) => setCreateForm((prev) => ({ ...prev, season_title: event.target.value }))} />
        </div>
        <textarea className="input-field" rows={3} placeholder="Açıklama" value={createForm.description} onChange={(event) => setCreateForm((prev) => ({ ...prev, description: event.target.value }))} />
        <div className="flex flex-wrap gap-2">
          {genres.map((genre) => {
            const selected = createForm.genre_ids.includes(genre.id);
            return (
              <button
                key={genre.id}
                className={selected ? "btn-primary" : "btn-secondary"}
                type="button"
                onClick={() => toggleGenre(setCreateForm, genre.id)}
              >
                {genre.name}
              </button>
            );
          })}
        </div>
        <button className="btn-primary" type="button" onClick={handleCreate}>
          Anime Ekle
        </button>
      </article>

      <article className="card-surface space-y-3 p-5">
        <h2 className="text-lg font-semibold text-white">Tür Yönetimi</h2>
        <div className="flex flex-wrap gap-2">
          <input
            className="input-field max-w-sm"
            placeholder="Yeni tür adı"
            value={newGenreName}
            onChange={(event) => setNewGenreName(event.target.value)}
            maxLength={100}
          />
          <button className="btn-primary" type="button" onClick={handleCreateGenre}>
            Tür Ekle
          </button>
        </div>

        {genres.length === 0 ? (
          <p className="text-sm text-slate-400">Henüz tür kaydı yok.</p>
        ) : (
          <div className="space-y-2">
            {genres.map((genre) => (
              <div key={genre.id} className="grid gap-2 sm:grid-cols-[1fr_auto_auto]">
                <input
                  className="input-field"
                  value={editGenreById[genre.id] ?? ""}
                  onChange={(event) =>
                    setEditGenreById((prev) => ({
                      ...prev,
                      [genre.id]: event.target.value,
                    }))
                  }
                  maxLength={100}
                />
                <button className="btn-secondary" type="button" onClick={() => handleUpdateGenre(genre.id)}>
                  Güncelle
                </button>
                <button className="btn-secondary" type="button" onClick={() => handleDeleteGenre(genre.id)}>
                  Sil
                </button>
              </div>
            ))}
          </div>
        )}
      </article>

      {editAnimeId ? (
        <article className="card-surface space-y-3 p-5">
          <h2 className="text-lg font-semibold text-white">Anime Güncelle (ID: {editAnimeId})</h2>
          <div className="grid gap-3 sm:grid-cols-2">
            <input className="input-field" placeholder="Başlık *" value={editForm.title} onChange={(event) => setEditForm((prev) => ({ ...prev, title: event.target.value }))} />
            <input className="input-field" placeholder="Slug" value={editForm.slug} onChange={(event) => setEditForm((prev) => ({ ...prev, slug: event.target.value }))} />
            <input className="input-field" placeholder="MAL ID" value={editForm.mal_id} onChange={(event) => setEditForm((prev) => ({ ...prev, mal_id: event.target.value }))} />
            <input className="input-field" placeholder="Yayın yılı" value={editForm.release_year} onChange={(event) => setEditForm((prev) => ({ ...prev, release_year: event.target.value }))} />
            <input className="input-field" placeholder="Yaş derecesi" value={editForm.age_rating} onChange={(event) => setEditForm((prev) => ({ ...prev, age_rating: event.target.value }))} />
            <input className="input-field" placeholder="Kapak görsel URL" value={editForm.cover_image_url} onChange={(event) => setEditForm((prev) => ({ ...prev, cover_image_url: event.target.value }))} />
          </div>
          <textarea className="input-field" rows={3} placeholder="Açıklama" value={editForm.description} onChange={(event) => setEditForm((prev) => ({ ...prev, description: event.target.value }))} />
          <div className="flex flex-wrap gap-2">
            {genres.map((genre) => {
              const selected = editForm.genre_ids.includes(genre.id);
              return (
                <button
                  key={genre.id}
                  className={selected ? "btn-primary" : "btn-secondary"}
                  type="button"
                  onClick={() => toggleGenre(setEditForm, genre.id)}
                >
                  {genre.name}
                </button>
              );
            })}
          </div>
          <div className="flex gap-2">
            <button className="btn-primary" type="button" onClick={handleUpdate}>
              Güncelle
            </button>
            <button className="btn-secondary" type="button" onClick={() => setEditAnimeId(null)}>
              Vazgeç
            </button>
          </div>
        </article>
      ) : null}

      {animes.length === 0 ? (
        <EmptyState title="Anime yok" description="Henüz anime kaydı bulunmuyor." />
      ) : (
        <div className="card-surface overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Başlık</th>
                <th className="px-4 py-3">Yıl</th>
                <th className="px-4 py-3">Slug</th>
                <th className="px-4 py-3">İşlem</th>
              </tr>
            </thead>
            <tbody>
              {animes.map((anime) => (
                <tr key={anime.id} className="border-b border-slate-800/70">
                  <td className="px-4 py-3 text-slate-200">{anime.id}</td>
                  <td className="px-4 py-3 text-slate-200">{anime.title}</td>
                  <td className="px-4 py-3 text-slate-300">{anime.release_year ?? "-"}</td>
                  <td className="px-4 py-3 text-slate-300">{anime.slug}</td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2">
                      <button className="btn-secondary" type="button" onClick={() => startEdit(anime)}>
                        Düzenle
                      </button>
                      <button className="btn-secondary" type="button" onClick={() => handleDelete(anime.id)}>
                        Sil
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
