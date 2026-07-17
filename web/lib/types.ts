export interface Specialty {
  id: string;
  name: string;
  description: string;
}

export interface Doctor {
  id: string;
  name: string;
  email: string;
  practice_type: string;
  registration_no: string;
  years_experience: number;
  specialty_id: string | null;
  interests: string[];
  content_preferences: string[];
  authority_score: number;
  avatar_seed: string;
}

export interface ForumPost {
  id: string;
  title: string;
  body: string;
  author_id: string;
  author_name: string | null;
  specialty_id: string | null;
  tags: string[];
  quality_score: number;
  toxicity_score: number;
  moderation_status: string;
  comment_count: number;
  created_at: string;
  updated_at: string;
}

export interface Comment {
  id: string;
  post_id: string;
  author_id: string;
  author_name: string | null;
  author_avatar_seed: string | null;
  parent_comment_id: string | null;
  body: string;
  toxicity_score: number;
  moderation_status: string;
  like_count: number;
  liked_by_me: boolean;
  created_at: string;
}

/** Client-side nested tree built from the flat Comment[] the API returns. */
export interface CommentNode extends Comment {
  children: CommentNode[];
}

export interface DifferingViewpoint {
  viewpoint: string;
  supporters: number;
}

export interface ForumSummary {
  post_id: string;
  summary_text: string;
  key_takeaways: string[];
  consensus: string;
  differing_viewpoints: DifferingViewpoint[];
  comment_count_at_generation: number;
  is_llm_generated: boolean;
  model_used: string;
  generated_at: string;
  stale: boolean;
}

export interface RecommendationItem {
  content_type: "forum_post" | "article" | "clinical_case";
  content_id: string;
  title: string;
  snippet: string;
  tags: string[];
  final_score: number;
  rank: number;
  explanation: string;
  score_breakdown: Record<string, number>;
}

export interface Article {
  id: string;
  title: string;
  body: string;
  specialty_id: string | null;
  tags: string[];
  source: string;
  quality_score: number;
  published_at: string;
}

export interface ClinicalCase {
  id: string;
  title: string;
  description: string;
  outcome_summary: string;
  specialty_id: string | null;
  tags: string[];
  quality_score: number;
  published_at: string;
}

export interface ModerationFlag {
  id: string;
  content_type: string;
  content_id: string;
  reason: string;
  toxicity_score: number;
  status: string;
  created_at: string;
}

export interface PostAnalytics {
  post_id: string;
  view_count: number;
  like_count: number;
  save_count: number;
  comment_count: number;
  recommended_count: number;
  avg_recommendation_score: number;
}

export interface SeedStatus {
  running: boolean;
  step: string;
  percent: number;
  detail: string;
  done: boolean;
  error: string | null;
}

export interface Pipeline {
  key: string;
  title: string;
  blurb: string;
  code: string;
}

export interface FeedStatus {
  status: "empty" | "pending" | "stale" | "ready";
  reason: string;
  generated_at: string | null;
}
