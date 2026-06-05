export interface UserListAnimeSummary {
  id: number;
  title: string;
  slug: string;
  cover_image_url: string | null;
}

export interface UserListItem {
  id: number;
  list_id: number;
  anime_id: number;
  created_at: string;
  anime: UserListAnimeSummary;
}

export interface UserList {
  id: number;
  user_id: number;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
  items: UserListItem[];
}

export interface UserListCreatePayload {
  name: string;
  description?: string | null;
}

export interface UserListUpdatePayload {
  name?: string;
  description?: string | null;
}
