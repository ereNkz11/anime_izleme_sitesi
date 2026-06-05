export interface ApiErrorResponse {
  detail?: string;
  message?: string;
}

export interface ApiPaginationResponse<T> {
  page: number;
  limit: number;
  total: number;
  total_pages: number;
  items: T[];
}

export interface Favorite {
  id: number;
  user_id: number;
  anime_id: number;
  created_at: string;
}

export interface Review {
  id: number;
  user_id: number;
  reviewer_name: string;
  reviewer_avatar_url: string | null;
  anime_id: number;
  comment: string;
  review_status: "pending" | "approved" | "rejected";
  created_at: string;
  updated_at: string;
}

export interface Rating {
  id: number;
  user_id: number;
  anime_id: number;
  rating_value: number;
  created_at: string;
}

export interface RatingSummary {
  anime_id: number;
  average_rating: number;
  total_ratings: number;
  my_rating: number | null;
}

export interface WatchHistoryItem {
  id: number;
  user_id: number;
  episode_id: number;
  watched_duration: number;
  completed_flag: boolean;
  last_watched_at: string;
}

export interface Subscription {
  id: number;
  user_id: number;
  plan_name: string;
  start_date: string;
  end_date: string;
  created_at: string;
}

export interface SubscriptionMe {
  has_active_subscription: boolean;
  subscription: Subscription | null;
}
