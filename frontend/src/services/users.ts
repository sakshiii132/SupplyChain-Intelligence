import { api } from "./api";
import type { UserRole } from "./auth";

export interface AdminUser {
  id: number;
  email: string;
  role: UserRole;
  requested_role: UserRole;
  approval_status: "pending" | "approved" | "rejected";
  is_active: boolean;
  is_super_admin: boolean;
  created_at: string;
}

export interface UserUpdate {
  role?: UserRole;
  is_active?: boolean;
}

export interface ApprovalDecision {
  action: "approve" | "reject";
}

export async function getUsers(): Promise<AdminUser[]> {
  const response = await api.get<AdminUser[]>("/users/");
  return response.data;
}

export async function getPendingUsers(): Promise<AdminUser[]> {
  const response = await api.get<AdminUser[]>("/users/pending");
  return response.data;
}

export async function decideUserApproval(
  userId: number,
  action: ApprovalDecision["action"]
): Promise<AdminUser> {
  const response = await api.post<AdminUser>(
    `/users/${userId}/approval`,
    { action }
  );
  return response.data;
}

export async function updateUser(
  userId: number,
  updates: UserUpdate
): Promise<AdminUser> {
  const response = await api.patch<AdminUser>(
    `/users/${userId}`,
    updates
  );
  return response.data;
}
