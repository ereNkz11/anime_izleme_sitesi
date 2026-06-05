import { apiRequest } from "@/services/api-client";
import type { Review } from "@/types/common";

/**
 * Yorum oluşturma isteği payload'u
 */
export interface CreateReviewPayload {
  comment: string;
}

/**
 * Yorum güncelleme isteği payload'u
 */
export interface UpdateReviewPayload {
  comment: string;
}

/**
 * Yorum işlemlerini backend API ile haberleştiren servis katmanı.
 * Kullanıcıların yorum oluşturması, güncellemesi ve silinmesini sağlar.
 */
export const reviewService = {
  /**
   * Anime için yorum oluşturur.
   *
   * @param {number} animeId - Anime ID'si
   * @param {CreateReviewPayload} payload - Yorum metni
   * @returns {Promise<Review>} Oluşturulan yorum
   */
  async addReview(animeId: number, payload: CreateReviewPayload): Promise<Review> {
    return apiRequest<Review>(`/reviews/${animeId}`, {
      method: "POST",
      body: payload,
    });
  },

  /**
   * Animeye ait tüm yorumları alır.
   *
   * @param {number} animeId - Anime ID'si
   * @returns {Promise<Review[]>} Yorum listesi
   */
  async getReviewsByAnime(animeId: number): Promise<Review[]> {
    return apiRequest<Review[]>(`/reviews/anime/${animeId}`, {
      method: "GET",
      auth: false,
    });
  },

  /**
   * Yorum kaydını günceller.
   *
   * @param {number} reviewId - Güncellenecek yorum ID'si
   * @param {UpdateReviewPayload} payload - Yeni yorum metni
   * @returns {Promise<Review>} Güncellenmiş yorum
   */
  async updateReview(reviewId: number, payload: UpdateReviewPayload): Promise<Review> {
    return apiRequest<Review>(`/reviews/${reviewId}`, {
      method: "PUT",
      body: payload,
    });
  },

  /**
   * Yorum kaydını siler.
   *
   * @param {number} reviewId - Silinecek yorum ID'si
   * @returns {Promise<{ message: string }>} Silme onayı
   */
  async deleteReview(reviewId: number): Promise<{ message: string }> {
    return apiRequest<{ message: string }>(`/reviews/${reviewId}`, {
      method: "DELETE",
    });
  },
};
