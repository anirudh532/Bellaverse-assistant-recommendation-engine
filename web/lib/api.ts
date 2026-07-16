import type {
  Doctor, Specialty, ForumPost, Comment, ForumSummary, RecommendationItem,
  ModerationFlag, PostAnalytics, SeedStatus,
} from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    cache: "no-store",
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API ${path} failed (${res.status}): ${text}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  // Doctors
  listDoctors: () => request<Doctor[]>("/doctors"),
  listSpecialties: () => request<Specialty[]>("/doctors/specialties"),
  getDoctor: (id: string) => request<Doctor>(`/doctors/${id}`),
  updateProfile: (id: string, body: Partial<Pick<Doctor, "interests" | "content_preferences" | "practice_type" | "specialty_id">>) =>
    request<Doctor>(`/doctors/${id}/profile`, { method: "PUT", body: JSON.stringify(body) }),

  // Forum
  listPosts: (specialtyId?: string) =>
    request<ForumPost[]>(`/forum/posts${specialtyId ? `?specialty_id=${specialtyId}` : ""}`),
  getPost: (id: string) => request<ForumPost>(`/forum/posts/${id}`),
  createPost: (body: { title: string; body: string; author_id: string; specialty_id?: string; tags?: string[] }) =>
    request<ForumPost>("/forum/posts", { method: "POST", body: JSON.stringify(body) }),
  listComments: (postId: string) => request<Comment[]>(`/forum/posts/${postId}/comments`),
  addComment: (postId: string, body: { author_id: string; body: string }) =>
    request<Comment>(`/forum/posts/${postId}/comments`, { method: "POST", body: JSON.stringify(body) }),
  getSummary: (postId: string) => request<ForumSummary>(`/forum/posts/${postId}/summary`),

  // Recommendations
  getFeed: (doctorId: string, topK = 10) =>
    request<RecommendationItem[]>(`/recommendations/${doctorId}?top_k=${topK}`),
  submitFeedback: (body: { doctor_id: string; content_type: string; content_id: string; feedback: string }) =>
    request<{ status: string }>("/recommendations/feedback", { method: "POST", body: JSON.stringify(body) }),

  // Admin
  getPostAnalytics: (postId: string) => request<PostAnalytics>(`/admin/analytics/posts/${postId}`),
  getModerationQueue: () => request<ModerationFlag[]>("/admin/moderation/queue"),
  resolveFlag: (flagId: string) => request<{ status: string }>(`/admin/moderation/${flagId}/resolve`, { method: "POST" }),

  // Seed
  runSeed: () => request<SeedStatus>("/seed/run", { method: "POST" }),
  getSeedStatus: () => request<SeedStatus>("/seed/status"),
};
