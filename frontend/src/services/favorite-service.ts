import { apiRequest } from "@/services/api-client";
import type { Favorite } from "@/types/common";

/**
 * Favori işlemlerini backend API ile haberleştiren servis katmanı.
 * Kullanıcının favori animelerini yönetir.
 */
export const favoriteService = {
  /**
   * Giriş yapan kullanıcının favori listesini alır.
   *
   * @returns {Promise<Favorite[]>} Favori animeler listesi
   */
  async getMyFavorites(): Promise<Favorite[]> {
    return apiRequest<Favorite[]>("/favorites/me", {
      method: "GET",
    });
  },

  /**
   * Animeyi favori listesine ekler.
   *
   * @param {number} animeId - Eklenecek anime ID'si
   * @returns {Promise<Favorite>} Eklenen favori kaydı
   */
  async addFavorite(animeId: number): Promise<Favorite> {
    return apiRequest<Favorite>(`/favorites/${animeId}`, {
      method: "POST",
    });
  },

  /**
   * Animeyi favori listesinden çıkarır.
   *
   * @param {number} animeId - Çıkarılacak anime ID'si
   * @returns {Promise<{ message: string }>} Çıkarma onayı
   */
  async removeFavorite(animeId: number): Promise<{ message: string }> {
    return apiRequest<{ message: string }>(`/favorites/${animeId}`, {
      method: "DELETE",
    });
  },
};
