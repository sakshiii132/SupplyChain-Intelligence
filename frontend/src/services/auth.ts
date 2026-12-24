import { api } from "./api";

export type UserRole = "admin" | "analyst";

export interface AuthUser {
  id: number;
  email: string;
  role: UserRole;
  requested_role: UserRole;
  approval_status: "pending" | "approved" | "rejected";
  is_active: boolean;
  is_super_admin: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: AuthUser;
}

export async function login(email: string, password: string) {
  const formData = new URLSearchParams();
  formData.append("username", email);
  formData.append("password", password);

  const response = await api.post<AuthResponse>(
    "/auth/login",
    formData,
    {
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
    }
  );

  localStorage.setItem("access_token", response.data.access_token);
  localStorage.setItem("user", JSON.stringify(response.data.user));

  return response.data;
}

export async function register(
  email: string,
  password: string,
  requestedRole: UserRole
) {
  const response = await api.post<AuthUser>("/auth/register", {
    email,
    password,
    requested_role: requestedRole,
  });

  return response.data;
}

export function logout() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("user");
}
