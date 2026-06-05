import { apiRequest } from "@/services/api-client";
import type { UserList, UserListCreatePayload, UserListUpdatePayload } from "@/types/list";

export const listService = {
  async getMyLists(): Promise<UserList[]> {
    return apiRequest<UserList[]>("/lists/me", { method: "GET" });
  },

  async createList(payload: UserListCreatePayload): Promise<UserList> {
    return apiRequest<UserList>("/lists", {
      method: "POST",
      body: payload,
    });
  },

  async updateList(listId: number, payload: UserListUpdatePayload): Promise<UserList> {
    return apiRequest<UserList>(`/lists/${listId}`, {
      method: "PUT",
      body: payload,
    });
  },

  async deleteList(listId: number): Promise<{ message: string }> {
    return apiRequest<{ message: string }>(`/lists/${listId}`, {
      method: "DELETE",
    });
  },

  async addAnimeToList(listId: number, animeId: number): Promise<UserList> {
    return apiRequest<UserList>(`/lists/${listId}/items`, {
      method: "POST",
      body: { anime_id: animeId },
    });
  },

  async removeItemFromList(listId: number, itemId: number): Promise<UserList> {
    return apiRequest<UserList>(`/lists/${listId}/items/${itemId}`, {
      method: "DELETE",
    });
  },
};
