import { apiRequest } from "@/services/api-client";
import type { Rating, RatingSummary } from "@/types/common";

/**
 * Anime puanlama isteği payload'u
 */
export interface RateAnimePayload {
  rating_value: number;
}

/**
 * Puan işlemlerini backend API ile haberleştiren servis katmanı.
 * Kullanıcıların animeleri puanlandırmasını sağlar.
 */
export const ratingService = {
  /**
   * Animeyi puanlandırır veya mevcut puanı günceller.
   *
   * @param {number} animeId - Puanlandırılacak anime ID'si
   * @param {RateAnimePayload} payload - Puan değeri
   * @returns {Promise<Rating>} Puanlama kaydı
   */
  async rateAnime(animeId: number, payload: RateAnimePayload): Promise<Rating> {
    return apiRequest<Rating>(`/ratings/${animeId}`, {
      method: "POST",
      body: payload,
    });
  },

  /**
   * Animeye ait puanlama özeti bilgisini alır.
   *
   * @param {number} animeId - Anime ID'si
   * @returns {Promise<RatingSummary>} Puanlama özeti
   */
  async getAnimeRating(animeId: number): Promise<RatingSummary> {
    return apiRequest<RatingSummary>(`/ratings/anime/${animeId}`, {
      method: "GET",
    });
  },
};
