import { apiRequest } from "@/services/api-client";
import type { Anime, AnimeListResponse, Episode, Genre, LatestEpisodeAnnouncement, Season } from "@/types/anime";

/**
 * Anime oluşturma isteği payload'u
 */
export interface CreateAnimePayload {
  mal_id?: number | null;
  title: string;
  slug?: string | null;
  description?: string | null;
  release_year?: number | null;
  age_rating?: string | null;
  cover_image_url?: string | null;
  genre_ids: number[];
}

/**
 * Anime güncelleme isteği payload'u
 */
export interface UpdateAnimePayload {
  mal_id?: number | null;
  title?: string;
  slug?: string | null;
  description?: string | null;
  release_year?: number | null;
  age_rating?: string | null;
  cover_image_url?: string | null;
  genre_ids?: number[];
}

/**
 * Anime verilerini backend API'den alan servis katmanı.
 * Anime listeleme, arama, detay alma ve yönetim işlevlerini sağlar.
 */
export const animeService = {
  /**
   * Sayfalanmış anime listesini alır (arama ve tür filtresiyle).
   *
   * @param {number} page - Sayfa numarası (varsayılan: 1)
   * @param {number} limit - Sayfa başına öğe sayısı (varsayılan: 10)
   * @param {string} search - Arama sorgusu (opsiyonel)
   * @param {number} genre_id - Tür ID'si (opsiyonel)
   * @returns {Promise<AnimeListResponse>} Sayfalı anime listesi
   */
  async getAllAnime(
    page = 1,
    limit = 10,
    search?: string,
    genre_id?: number,
  ): Promise<AnimeListResponse> {
    const query = new URLSearchParams();
    query.set("page", String(page));
    query.set("limit", String(limit));

    if (search) {
      query.set("search", search);
    }

    if (genre_id) {
      query.set("genre_id", String(genre_id));
    }

    const queryString = query.toString();
    return apiRequest<AnimeListResponse>(`/anime${queryString ? `?${queryString}` : ""}`, {
      method: "GET",
      auth: false,
    });
  },

  /**
   * Slug'a göre anime detaylarını alır.
   *
   * @param {string} slug - Anime slug'u
   * @returns {Promise<Anime>} Anime detay bilgisi
   */
  async getAnimeBySlug(slug: string): Promise<Anime> {
    return apiRequest<Anime>(`/anime/${slug}`, {
      method: "GET",
      auth: false,
    });
  },

  /**
   * Tüm türlerin listesini alır.
   *
   * @returns {Promise<Genre[]>} Türler listesi
   */
  async getGenres(): Promise<Genre[]> {
    return apiRequest<Genre[]>("/genres", {
      method: "GET",
      auth: false,
    });
  },

  /**
   * Belirtilen animeye bağlı sezonları alır.
   *
   * @param {number} animeId - Anime ID'si
   * @returns {Promise<Season[]>} Sezon listesi
   */
  async getSeasonsByAnime(animeId: number): Promise<Season[]> {
    return apiRequest<Season[]>(`/anime/${animeId}/seasons`, {
      method: "GET",
      auth: false,
    });
  },

  /**
   * Belirtilen sezona bağlı bölümleri alır.
   *
   * @param {number} seasonId - Sezon ID'si
   * @returns {Promise<Episode[]>} Bölüm listesi
   */
  async getEpisodesBySeason(seasonId: number): Promise<Episode[]> {
    return apiRequest<Episode[]>(`/seasons/${seasonId}/episodes`, {
      method: "GET",
      auth: false,
    });
  },

  /**
   * ID'ye göre bölüm detaylarını alır.
   *
   * @param {number} episodeId - Bölüm ID'si
   * @returns {Promise<Episode>} Bölüm detay bilgisi
   */
  async getEpisodeById(episodeId: number): Promise<Episode> {
    return apiRequest<Episode>(`/episodes/${episodeId}`, {
      method: "GET",
      auth: false,
    });
  },

  /**
   * En son eklenen bölümleri alır.
   *
   * @param {number} limit - Alınacak bölüm sayısı (varsayılan: 10)
   * @returns {Promise<LatestEpisodeAnnouncement[]>} En son bölüm listesi
   */
  async getLatestEpisodes(limit = 10): Promise<LatestEpisodeAnnouncement[]> {
    const query = new URLSearchParams();
    query.set("limit", String(limit));
    return apiRequest<LatestEpisodeAnnouncement[]>(`/episodes/latest?${query.toString()}`, {
      method: "GET",
      auth: false,
    });
  },

  /**
   * Yeni anime kaydı oluşturur (admin/content_manager için).
   *
   * @param {CreateAnimePayload} payload - Anime oluşturma bilgisi
   * @returns {Promise<Anime>} Oluşturulan anime
   */
  async createAnime(payload: CreateAnimePayload): Promise<Anime> {
    return apiRequest<Anime>("/anime", {
      method: "POST",
      body: payload,
    });
  },

  /**
   * Anime kaydını günceller (admin/content_manager için).
   *
   * @param {number} animeId - Güncellenecek anime ID'si
   * @param {UpdateAnimePayload} payload - Güncelleme bilgisi
   * @returns {Promise<Anime>} Güncellenmiş anime
   */
  async updateAnime(animeId: number, payload: UpdateAnimePayload): Promise<Anime> {
    return apiRequest<Anime>(`/anime/${animeId}`, {
      method: "PUT",
      body: payload,
    });
  },

  /**
   * Anime kaydını siler (admin/content_manager için).
   *
   * @param {number} animeId - Silinecek anime ID'si
   * @returns {Promise<{ message: string }>} Silme onayı
   */
  async deleteAnime(animeId: number): Promise<{ message: string }> {
    return apiRequest<{ message: string }>(`/anime/${animeId}`, {
      method: "DELETE",
    });
  },
};
