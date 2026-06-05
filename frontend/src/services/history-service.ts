import { apiRequest } from "@/services/api-client";
import type { WatchHistoryItem } from "@/types/common";

/**
 * İzleme geçmişi güncelleme isteği payload'u
 */
export interface UpsertHistoryPayload {
  watched_duration: number;
  completed_flag: boolean;
}

/**
 * İzleme geçmişi işlemlerini backend API ile haberleştiren servis katmanı.
 * Kullanıcının bölüm izleme progresini kaydeder.
 */
export const historyService = {
  /**
   * Bölüm izleme progresini kaydeder veya günceller.
   *
   * @param {number} episodeId - Bölüm ID'si
   * @param {UpsertHistoryPayload} payload - İzleme süresi ve tamamlanma durumu
   * @returns {Promise<WatchHistoryItem>} Kaydedilen geçmiş
   */
  async sendEpisodeProgress(
    episodeId: number,
    payload: UpsertHistoryPayload,
  ): Promise<WatchHistoryItem> {
    return apiRequest<WatchHistoryItem>(`/history/episodes/${episodeId}`, {
      method: "POST",
      body: payload,
    });
  },

  /**
   * Giriş yapan kullanıcının izleme geçmişini alır.
   *
   * @returns {Promise<WatchHistoryItem[]>} İzleme geçmiş listesi
   */
  async getMyHistory(): Promise<WatchHistoryItem[]> {
    return apiRequest<WatchHistoryItem[]>("/history/me", {
      method: "GET",
    });
  },

  /**
   * Belirtilen bölüm için izleme geçmiş detayını alır.
   *
   * @param {number} episodeId - Bölüm ID'si
   * @returns {Promise<WatchHistoryItem>} Bölüm izleme geçmiş detayı
   */
  async getEpisodeHistory(episodeId: number): Promise<WatchHistoryItem> {
    return apiRequest<WatchHistoryItem>(`/history/episodes/${episodeId}`, {
      method: "GET",
    });
  },
};
