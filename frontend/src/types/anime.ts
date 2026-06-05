import type { ApiPaginationResponse } from "@/types/common";

export interface Genre {
  id: number;
  name: string;
}

export interface Anime {
  id: number;
  mal_id: number | null;
  title: string;
  slug: string;
  description: string | null;
  release_year: number | null;
  age_rating: string | null;
  cover_image_url: string | null;
  created_by: number | null;
  created_at: string;
  updated_at: string;
  genres: Genre[];
}

export type AnimeListResponse = ApiPaginationResponse<Anime>;

export interface Episode {
  id: number;
  season_id: number;
  episode_number: number;
  title: string;
  video_url: string;
  is_premium: boolean;
  duration_seconds: number;
  created_at: string;
}

export interface Season {
  id: number;
  anime_id: number;
  season_number: number;
  title: string;
}

export interface LatestEpisodeAnnouncement {
  episode_id: number;
  anime_id: number;
  anime_title: string;
  anime_slug: string;
  season_id: number;
  season_number: number;
  season_title: string;
  episode_number: number;
  episode_title: string;
  is_premium: boolean;
  created_at: string;
}
