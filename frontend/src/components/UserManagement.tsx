import { useCallback, useEffect, useState } from "react";
import { getUsers, getPendingUsers, decideUserApproval, updateUser } from "../services/users";
import type { AdminUser } from "../services/users";
import { getApiErrorMessage } from "../services/errors";
import { RefreshCw, ShieldCheck, Users, UserCheck, UserX } from "lucide-react";

interface UserManagementProps {
  currentUserId?: number;
  isSuperAdmin?: boolean;
}

function UserManagement({
  currentUserId,
  isSuperAdmin = false,
}: UserManagementProps) {
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [pendingUsers, setPendingUsers] = useState<AdminUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [pendingLoading, setPendingLoading] = useState(isSuperAdmin);
  const [approvalUpdatingId, setApprovalUpdatingId] = useState<number | null>(null);
  const [updatingId, setUpdatingId] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadUsers = useCallback(async () => {
    try {
      const data = await getUsers();
      setUsers(data);
    } catch (error: unknown) {
      setError(
        getApiErrorMessage(
          error,
          "Unable to load users. Please try again.",
        ),
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;

    getUsers()
      .then((data) => {
        if (active) setUsers(data);
      })
      .catch((error: unknown) => {
        if (active) {
          setError(
            getApiErrorMessage(
              error,
              "Unable to load users. Please try again.",
            ),
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const loadPendingUsers = useCallback(async () => {
    if (!isSuperAdmin) return;

    try {
      const data = await getPendingUsers();
      setPendingUsers(data);
    } catch (error: unknown) {
      setError(
        getApiErrorMessage(
          error,
          "Unable to load pending registrations.",
        ),
      );
    } finally {
      setPendingLoading(false);
    }
  }, [isSuperAdmin]);

  useEffect(() => {
    if (!isSuperAdmin) {
      return;
    }

    let active = true;

    getPendingUsers()
      .then((data) => {
        if (active) setPendingUsers(data);
      })
      .catch((error: unknown) => {
        if (active) {
          setError(
            getApiErrorMessage(
              error,
              "Unable to load pending registrations.",
            ),
          );
        }
      })
      .finally(() => {
        if (active) setPendingLoading(false);
      });

    return () => {
      active = false;
    };
  }, [isSuperAdmin]);

  async function handleApproval(
    userId: number,
    action: "approve" | "reject"
  ) {
    setApprovalUpdatingId(userId);
    setError("");
    setMessage("");

    try {
      const updatedUser = await decideUserApproval(userId, action);
      setPendingUsers((current) =>
        current.filter((user) => user.id !== userId)
      );
      setUsers((current) => {
        const existing = current.find((user) => user.id === userId);
        if (existing) {
          return current.map((user) =>
            user.id === userId ? updatedUser : user
          );
        }
        return action === "approve" ? [...current, updatedUser] : current;
      });
      setMessage(
        action === "approve"
          ? `${updatedUser.email} has been approved.`
          : `${updatedUser.email} has been rejected.`
      );
    } catch (error: unknown) {
      setError(
        getApiErrorMessage(
          error,
          "Unable to process this registration.",
        ),
      );
    } finally {
      setApprovalUpdatingId(null);
    }
  }

  async function handleUpdate(userId: number, updates: { role?: "admin" | "analyst"; is_active?: boolean }) {
    setUpdatingId(userId);
    setError("");
    setMessage("");

    try {
      const updatedUser = await updateUser(userId, updates);
      setUsers((current) =>
        current.map((user) => user.id === userId ? updatedUser : user)
      );
      setMessage(`Updated ${updatedUser.email} successfully.`);
    } catch (error: unknown) {
      setError(
        getApiErrorMessage(error, "Unable to update this user."),
      );
    } finally {
      setUpdatingId(null);
    }
  }

  const activeCount = users.filter((user) => user.is_active).length;
  const adminCount = users.filter((user) => user.role === "admin").length;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">User Management</h2>
          <p className="mt-1 text-sm text-slate-400">
            Manage platform users, roles and account access.
          </p>
        </div>
        <button
          onClick={() => {
            setLoading(true);
            setError("");
            void loadUsers();
          }}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg border border-white/10 px-4 py-2 text-sm text-slate-300 hover:bg-white/5 disabled:opacity-50"
        >
          <RefreshCw size={15} className={loading ? "animate-spin" : ""} />
          Refresh
        </button>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-white/[0.08] bg-[#111b2d] p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-slate-400">Total users</span>
            <Users className="text-blue-400" size={20} />
          </div>
          <p className="mt-3 text-3xl font-bold text-white">{users.length}</p>
        </div>
        <div className="rounded-xl border border-white/[0.08] bg-[#111b2d] p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-slate-400">Active accounts</span>
            <UserCheck className="text-emerald-400" size={20} />
          </div>
          <p className="mt-3 text-3xl font-bold text-white">{activeCount}</p>
        </div>
        <div className="rounded-xl border border-white/[0.08] bg-[#111b2d] p-5">
          <div className="flex items-center justify-between">
            <span className="text-sm text-slate-400">Administrators</span>
            <ShieldCheck className="text-violet-400" size={20} />
          </div>
          <p className="mt-3 text-3xl font-bold text-white">{adminCount}</p>
        </div>
      </div>

      {error && (
        <div role="alert" className="rounded-lg border border-rose-400/20 bg-rose-400/10 p-3 text-sm text-rose-300">
          {error}
        </div>
      )}
      {message && (
        <div role="status" className="rounded-lg border border-emerald-400/20 bg-emerald-400/10 p-3 text-sm text-emerald-300">
          {message}
        </div>
      )}

      {isSuperAdmin && (
        <div className="overflow-hidden rounded-xl border border-cyan-400/20 bg-[#111b2d]">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.07] px-5 py-4">
            <div>
              <h3 className="font-semibold text-white">Pending registrations</h3>
              <p className="mt-1 text-xs text-slate-500">
                Review requested roles before granting workspace access.
              </p>
            </div>
            <button
              onClick={() => {
                setPendingLoading(true);
                void loadPendingUsers();
              }}
              disabled={pendingLoading}
              className="rounded-lg border border-white/10 px-3 py-2 text-xs text-slate-300 hover:bg-white/5 disabled:opacity-50"
            >
              {pendingLoading ? "Refreshing..." : "Refresh requests"}
            </button>
          </div>

          {pendingLoading ? (
            <div className="p-8 text-center text-sm text-slate-400">
              Loading pending registrations...
            </div>
          ) : pendingUsers.length === 0 ? (
            <div className="p-8 text-center text-sm text-slate-400">
              No registrations are waiting for approval.
            </div>
          ) : (
            <div className="divide-y divide-white/[0.06]">
              {pendingUsers.map((user) => (
                <div
                  key={user.id}
                  className="flex flex-wrap items-center justify-between gap-4 px-5 py-4"
                >
                  <div>
                    <p className="font-medium text-white">{user.email}</p>
                    <p className="mt-1 text-xs text-slate-400">
                      Requested role:{" "}
                      <span className="capitalize text-cyan-300">
                        {user.requested_role}
                      </span>
                      {" ? "}Registered{" "}
                      {new Date(user.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      disabled={approvalUpdatingId === user.id}
                      onClick={() => void handleApproval(user.id, "approve")}
                      className="rounded-lg bg-emerald-400/10 px-3 py-2 text-xs font-medium text-emerald-300 hover:bg-emerald-400/20 disabled:opacity-50"
                    >
                      {approvalUpdatingId === user.id ? "Processing..." : "Approve"}
                    </button>
                    <button
                      disabled={approvalUpdatingId === user.id}
                      onClick={() => void handleApproval(user.id, "reject")}
                      className="rounded-lg bg-rose-400/10 px-3 py-2 text-xs font-medium text-rose-300 hover:bg-rose-400/20 disabled:opacity-50"
                    >
                      Reject
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      <div className="overflow-hidden rounded-xl border border-white/[0.08] bg-[#111b2d]">
        <div className="border-b border-white/[0.07] px-5 py-4">
          <h3 className="font-semibold text-white">Platform accounts</h3>
          <p className="mt-1 text-xs text-slate-500">
            Only administrators can change roles and account access.
          </p>
        </div>

        {loading ? (
          <div className="p-10 text-center text-sm text-slate-400">
            Loading users...
          </div>
        ) : users.length === 0 ? (
          <div className="p-10 text-center text-sm text-slate-400">
            No users found.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] text-left text-sm">
              <thead className="bg-white/[0.03] text-xs uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-5 py-4 font-medium">User</th>
                  <th className="px-5 py-4 font-medium">Role</th>
                  <th className="px-5 py-4 font-medium">Status</th>
                  <th className="px-5 py-4 font-medium">Created</th>
                  <th className="px-5 py-4 text-right font-medium">Access</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[0.06]">
                {users.map((user) => {
                  const isSelf = user.id === currentUserId;

                  return (
                    <tr key={user.id} className="hover:bg-white/[0.02]">
                      <td className="px-5 py-4">
                        <p className="font-medium text-white">{user.email}</p>
                        <p className="mt-1 text-xs text-slate-500">User ID: {user.id}</p>
                      </td>
                      <td className="px-5 py-4">
                        <select
                          aria-label={`Role for ${user.email}`}
                          value={user.role}
                          disabled={updatingId === user.id}
                          onChange={(event) =>
                            void handleUpdate(user.id, {
                              role: event.target.value as "admin" | "analyst",
                            })
                          }
                          className="rounded-lg border border-white/10 bg-[#17243a] px-3 py-2 text-xs text-slate-200 outline-none focus:border-blue-400"
                        >
                          <option value="admin">Admin</option>
                          <option value="analyst">Analyst</option>
                        </select>
                      </td>
                      <td className="px-5 py-4">
                        <span className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs ${
                          user.is_active
                            ? "bg-emerald-400/10 text-emerald-300"
                            : "bg-rose-400/10 text-rose-300"
                        }`}>
                          <span className={`h-1.5 w-1.5 rounded-full ${
                            user.is_active ? "bg-emerald-400" : "bg-rose-400"
                          }`} />
                          {user.is_active ? "Active" : "Inactive"}
                        </span>
                      </td>
                      <td className="px-5 py-4 text-xs text-slate-400">
                        {new Date(user.created_at).toLocaleDateString()}
                      </td>
                      <td className="px-5 py-4 text-right">
                        <button
                          disabled={isSelf || updatingId === user.id}
                          onClick={() =>
                            void handleUpdate(user.id, {
                              is_active: !user.is_active,
                            })
                          }
                          title={isSelf ? "You cannot deactivate your own account" : ""}
                          className={`inline-flex items-center gap-2 rounded-lg px-3 py-2 text-xs font-medium disabled:cursor-not-allowed disabled:opacity-40 ${
                            user.is_active
                              ? "bg-rose-400/10 text-rose-300 hover:bg-rose-400/20"
                              : "bg-emerald-400/10 text-emerald-300 hover:bg-emerald-400/20"
                          }`}
                        >
                          {user.is_active ? <UserX size={14} /> : <UserCheck size={14} />}
                          {user.is_active ? "Deactivate" : "Activate"}
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default UserManagement;
