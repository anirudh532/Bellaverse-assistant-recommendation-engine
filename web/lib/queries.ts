"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { api } from "./api";
import type { Doctor } from "./types";

export const qk = {
  doctors: ["doctors"] as const,
  doctor: (id: string) => ["doctors", id] as const,
  specialties: ["specialties"] as const,
  posts: (specialtyId?: string) => ["posts", specialtyId ?? "all"] as const,
  post: (id: string) => ["posts", id] as const,
  comments: (postId: string, doctorId?: string) => ["comments", postId, doctorId ?? "anon"] as const,
  summary: (postId: string) => ["summary", postId] as const,
  articles: ["articles"] as const,
  article: (id: string) => ["articles", id] as const,
  clinicalCases: ["clinical-cases"] as const,
  clinicalCase: (id: string) => ["clinical-cases", id] as const,
  feed: (doctorId: string, topK: number) => ["feed", doctorId, topK] as const,
  feedStatus: (doctorId: string) => ["feed-status", doctorId] as const,
  postAnalytics: (postId: string) => ["analytics", postId] as const,
  moderationQueue: ["moderation-queue"] as const,
  seedStatus: ["seed-status"] as const,
  pipelines: ["pipelines"] as const,
};

// --- Doctors -----------------------------------------------------------

export function useDoctors() {
  return useQuery({ queryKey: qk.doctors, queryFn: api.listDoctors });
}

export function useDoctor(id: string | null) {
  return useQuery({
    queryKey: id ? qk.doctor(id) : ["doctors", "none"],
    queryFn: () => api.getDoctor(id as string),
    enabled: !!id,
  });
}

export function useSpecialties() {
  return useQuery({ queryKey: qk.specialties, queryFn: api.listSpecialties });
}

export function useUpdateProfile() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, body }: { id: string; body: Partial<Pick<Doctor, "interests" | "content_preferences" | "practice_type" | "specialty_id">> }) =>
      api.updateProfile(id, body),
    onSuccess: (doctor) => {
      queryClient.setQueryData(qk.doctor(doctor.id), doctor);
      // Preferences directly drive the recommendation scoring, so drop the
      // cached feed for this doctor - it'll refetch fresh, personalized to
      // the new interests, next time the "For You" page mounts.
      queryClient.invalidateQueries({ queryKey: ["feed", doctor.id] });
      toast.success("Preferences saved", {
        description: "Your For You feed has been refreshed to match.",
      });
    },
    onError: () => toast.error("Couldn't save preferences"),
  });
}

// --- Forum ---------------------------------------------------------------

export function usePosts(specialtyId?: string) {
  return useQuery({ queryKey: qk.posts(specialtyId), queryFn: () => api.listPosts(specialtyId) });
}

export function usePost(id: string) {
  return useQuery({ queryKey: qk.post(id), queryFn: () => api.getPost(id) });
}

export function useComments(postId: string, doctorId: string | null) {
  return useQuery({
    queryKey: qk.comments(postId, doctorId ?? undefined),
    queryFn: () => api.listComments(postId, doctorId ?? undefined),
  });
}

export function useSummary(postId: string) {
  return useQuery({ queryKey: qk.summary(postId), queryFn: () => api.getSummary(postId) });
}

export function useCreatePost() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: api.createPost,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["posts"] });
      toast.success("Post published");
    },
    onError: () => toast.error("Couldn't publish post"),
  });
}

export function useAddComment(postId: string, doctorId: string | null) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: { author_id: string; body: string; parent_comment_id?: string | null }) =>
      api.addComment(postId, body),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: qk.comments(postId, doctorId ?? undefined) });
      queryClient.invalidateQueries({ queryKey: qk.post(postId) });
      toast.success("Comment posted");
    },
    onError: () => toast.error("Couldn't post comment"),
  });
}

export function useToggleCommentLike(postId: string, doctorId: string | null) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (commentId: string) => api.toggleCommentLike(commentId, doctorId as string),
    onMutate: async (commentId: string) => {
      const key = qk.comments(postId, doctorId ?? undefined);
      await queryClient.cancelQueries({ queryKey: key });
      const previous = queryClient.getQueryData<any[]>(key);
      queryClient.setQueryData<any[]>(key, (old) =>
        old?.map((c) =>
          c.id === commentId
            ? { ...c, liked_by_me: !c.liked_by_me, like_count: c.like_count + (c.liked_by_me ? -1 : 1) }
            : c
        )
      );
      return { previous, key };
    },
    onError: (_err, _commentId, context) => {
      if (context?.previous) queryClient.setQueryData(context.key, context.previous);
      toast.error("Couldn't update like");
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: qk.comments(postId, doctorId ?? undefined) });
    },
  });
}

// --- Content (articles / clinical cases / view tracking) -------------------

export function useArticles() {
  return useQuery({ queryKey: qk.articles, queryFn: api.listArticles });
}

export function useArticle(id: string) {
  return useQuery({ queryKey: qk.article(id), queryFn: () => api.getArticle(id) });
}

export function useClinicalCases() {
  return useQuery({ queryKey: qk.clinicalCases, queryFn: api.listClinicalCases });
}

export function useClinicalCase(id: string) {
  return useQuery({ queryKey: qk.clinicalCase(id), queryFn: () => api.getClinicalCase(id) });
}

/** Fire-and-forget view tracking - silently no-ops without a signed-in
 * doctor and never surfaces an error toast (this is a background signal,
 * not a user-facing action). Feeds real usage into admin analytics + the
 * next ML ranker training run instead of only ever reflecting seed data. */
export function useRecordView() {
  return useMutation({
    mutationFn: api.recordInteraction,
    onError: () => {
      // best-effort only
    },
  });
}

// --- Recommendations -------------------------------------------------------

export function useFeed(doctorId: string | null, topK = 10) {
  return useQuery({
    queryKey: doctorId ? qk.feed(doctorId, topK) : ["feed", "none", topK],
    queryFn: () => api.getFeed(doctorId as string, topK),
    enabled: !!doctorId,
  });
}

/** Polls the feed's pre-compute status. While the background worker is
 * rebuilding the feed (status stale/pending after an action) this refetches
 * every ~1.2s and, once ready, invalidates the feed so the page shows the
 * freshly personalized results. */
export function useFeedStatus(doctorId: string | null) {
  const queryClient = useQueryClient();
  return useQuery({
    queryKey: doctorId ? qk.feedStatus(doctorId) : ["feed-status", "none"],
    queryFn: async () => {
      const status = await api.getFeedStatus(doctorId as string);
      if (status.status === "ready") {
        // feed finished recomputing - refresh the actual feed data
        queryClient.invalidateQueries({ queryKey: ["feed", doctorId] });
      }
      return status;
    },
    enabled: !!doctorId,
    refetchInterval: (query) => {
      const s = query.state.data?.status;
      return s === "stale" || s === "pending" ? 1200 : false;
    },
  });
}

export function useSubmitFeedback(doctorId?: string | null) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: api.submitFeedback,
    onSuccess: () => {
      // feedback emits a background recompute - start watching status so the
      // feed refreshes itself once the worker finishes.
      if (doctorId) queryClient.invalidateQueries({ queryKey: qk.feedStatus(doctorId) });
      toast.success("Thanks - your feed is updating");
    },
    onError: () => toast.error("Couldn't record feedback"),
  });
}

// --- Admin -----------------------------------------------------------------

export function usePostAnalytics(postId: string | null) {
  return useQuery({
    queryKey: postId ? qk.postAnalytics(postId) : ["analytics", "none"],
    queryFn: () => api.getPostAnalytics(postId as string),
    enabled: !!postId,
  });
}

export function useModerationQueue() {
  return useQuery({ queryKey: qk.moderationQueue, queryFn: api.getModerationQueue });
}

export function useResolveFlag() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: api.resolveFlag,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: qk.moderationQueue });
      toast.success("Marked reviewed");
    },
  });
}

// --- Seed --------------------------------------------------------------------

export function useSeedStatus(pollWhileRunning: boolean) {
  return useQuery({
    queryKey: qk.seedStatus,
    queryFn: api.getSeedStatus,
    refetchInterval: pollWhileRunning ? 1200 : false,
  });
}

export function useRunSeed() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: api.runSeed,
    onSuccess: (status) => {
      queryClient.setQueryData(qk.seedStatus, status);
    },
    onError: () => toast.error("Couldn't start seeding"),
  });
}

// --- Pipelines (behind-the-scenes diagrams, served from backend) -----------

export function usePipelines() {
  return useQuery({
    queryKey: qk.pipelines,
    queryFn: api.listPipelines,
    staleTime: 5 * 60 * 1000, // diagrams rarely change - cache aggressively
  });
}

export function usePipeline(key: string) {
  const { data, ...rest } = usePipelines();
  return { data: data?.find((p) => p.key === key), ...rest };
}
