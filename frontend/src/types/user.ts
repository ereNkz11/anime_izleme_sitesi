export type UserRoleName = "member" | "content_manager" | "admin";
export type AccountStatus = "active" | "inactive" | "banned";

export interface Role {
  id: number;
  name: UserRoleName;
}

export interface User {
  id: number;
  name: string;
  surname: string;
  email: string;
  avatar_url: string | null;
  account_status: AccountStatus;
  role: Role;
  created_at: string;
  updated_at: string;
}
