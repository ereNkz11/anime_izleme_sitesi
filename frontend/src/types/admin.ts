export type AdminRoleName = "member" | "content_manager" | "admin";
export type AdminAccountStatus = "active" | "inactive" | "banned";
export type AdminCommentStatus = "pending" | "approved" | "rejected";

export interface AdminUser {
  id: number;
  name: string;
  surname: string;
  email: string;
  role: AdminRoleName;
  account_status: AdminAccountStatus;
  created_at: string;
}

export interface AdminComment {
  id: number;
  user_id: number;
  anime_id: number;
  comment: string;
  review_status: AdminCommentStatus;
  created_at: string;
  updated_at: string;
}

export interface TopFavoritedAnime {
  anime_id: number;
  title: string;
  slug: string;
  favorite_count: number;
}

export interface TopRatedAnime {
  anime_id: number;
  title: string;
  slug: string;
  average_rating: number;
  rating_count: number;
}

export interface TopReviewedAnime {
  anime_id: number;
  title: string;
  slug: string;
  review_count: number;
}

export interface DailyMetricPoint {
  date: string;
  value: number;
}

export interface AdminDashboard {
  total_users: number;
  total_animes: number;
  total_episodes: number;
  total_comments: number;
  premium_users: number;
  active_users_last_7_days: number;
  watch_minutes_last_7_days: number;
  top_favorited_animes: TopFavoritedAnime[];
  top_rated_animes: TopRatedAnime[];
  top_reviewed_animes: TopReviewedAnime[];
  daily_new_users: DailyMetricPoint[];
  daily_watch_minutes: DailyMetricPoint[];
}

export interface AdminSubscription {
  id: number;
  user_id: number;
  user_email: string;
  plan_name: string;
  start_date: string;
  end_date: string;
  created_at: string;
}
