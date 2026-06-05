import { apiRequest } from "@/services/api-client";
import type { Anime, Episode, Season } from "@/types/anime";
import type {
  AdminAccountStatus,
  AdminComment,
  AdminCommentStatus,
  AdminDashboard,
  AdminRoleName,
  AdminSubscription,
  AdminUser,
} from "@/types/admin";

export interface AdminAnimePayload {
  mal_id?: number | null;
  title: string;
  slug?: string | null;
  description?: string | null;
  release_year?: number | null;
  age_rating?: string | null;
  cover_image_url?: string | null;
  genre_ids: number[];
}

export interface AdminAnimeUpdatePayload {
  mal_id?: number | null;
  title?: string;
  slug?: string | null;
  description?: string | null;
  release_year?: number | null;
  age_rating?: string | null;
  cover_image_url?: string | null;
  genre_ids?: number[];
}

export interface AdminSeasonPayload {
  anime_id: number;
  season_number: number;
  title: string;
}

export interface AdminEpisodePayload {
  season_id: number;
  episode_number: number;
  title: string;
  video_url: string;
  is_premium: boolean;
  duration_seconds: number;
}

export interface AdminGenrePayload {
  name: string;
}

export const adminService = {
  async getDashboard(): Promise<AdminDashboard> {
    return apiRequest<AdminDashboard>("/admin/dashboard", { method: "GET" });
  },

  async getUsers(): Promise<AdminUser[]> {
    return apiRequest<AdminUser[]>("/admin/users", { method: "GET" });
  },

  async updateUserRole(userId: number, roleName: AdminRoleName): Promise<AdminUser> {
    return apiRequest<AdminUser>(`/admin/users/${userId}/role`, {
      method: "PUT",
      body: { role_name: roleName },
    });
  },

  async updateUserStatus(userId: number, accountStatus: AdminAccountStatus): Promise<AdminUser> {
    return apiRequest<AdminUser>(`/admin/users/${userId}/status`, {
      method: "PUT",
      body: { account_status: accountStatus },
    });
  },

  async deleteUser(userId: number): Promise<{ message: string }> {
    return apiRequest<{ message: string }>(`/admin/users/${userId}`, {
      method: "DELETE",
    });
  },

  async getComments(): Promise<AdminComment[]> {
    return apiRequest<AdminComment[]>("/admin/comments", { method: "GET" });
  },

  async updateCommentStatus(commentId: number, reviewStatus: AdminCommentStatus): Promise<AdminComment> {
    return apiRequest<AdminComment>(`/admin/comments/${commentId}/status`, {
      method: "PUT",
      body: { review_status: reviewStatus },
    });
  },

  async getSubscriptions(): Promise<AdminSubscription[]> {
    return apiRequest<AdminSubscription[]>("/admin/subscriptions", { method: "GET" });
  },

  async createAnime(payload: AdminAnimePayload): Promise<Anime> {
    return apiRequest<Anime>("/anime", { method: "POST", body: payload });
  },

  async updateAnime(animeId: number, payload: AdminAnimeUpdatePayload): Promise<Anime> {
    return apiRequest<Anime>(`/anime/${animeId}`, { method: "PUT", body: payload });
  },

  async deleteAnime(animeId: number): Promise<{ message: string }> {
    return apiRequest<{ message: string }>(`/anime/${animeId}`, { method: "DELETE" });
  },

  async createSeason(payload: AdminSeasonPayload): Promise<Season> {
    return apiRequest<Season>("/seasons", { method: "POST", body: payload });
  },

  async createEpisode(payload: AdminEpisodePayload): Promise<Episode> {
    return apiRequest<Episode>("/episodes", { method: "POST", body: payload });
  },

  async createGenre(payload: AdminGenrePayload): Promise<Genre> {
    return apiRequest<Genre>("/genres", { method: "POST", body: payload });
  },

  async updateGenre(genreId: number, payload: AdminGenrePayload): Promise<Genre> {
    return apiRequest<Genre>(`/genres/${genreId}`, { method: "PUT", body: payload });
  },

  async deleteGenre(genreId: number): Promise<{ message: string }> {
    return apiRequest<{ message: string }>(`/genres/${genreId}`, { method: "DELETE" });
  },
};
