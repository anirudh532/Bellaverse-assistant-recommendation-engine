import type { Comment, CommentNode } from "./types";

/** Builds a Reddit-style nested tree from the flat, oldest-first Comment[]
 * the API returns (each comment carries parent_comment_id). */
export function buildCommentTree(comments: Comment[]): CommentNode[] {
  const nodesById = new Map<string, CommentNode>();
  comments.forEach((c) => nodesById.set(c.id, { ...c, children: [] }));

  const roots: CommentNode[] = [];
  nodesById.forEach((node) => {
    if (node.parent_comment_id && nodesById.has(node.parent_comment_id)) {
      nodesById.get(node.parent_comment_id)!.children.push(node);
    } else {
      roots.push(node);
    }
  });
  return roots;
}

export function countAll(nodes: CommentNode[]): number {
  return nodes.reduce((sum, n) => sum + 1 + countAll(n.children), 0);
}
