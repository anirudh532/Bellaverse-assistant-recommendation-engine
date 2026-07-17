"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Plus } from "lucide-react";
import { useDoctor } from "@/lib/doctor-context";
import { useCreatePost, useSpecialties } from "@/lib/queries";
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogTrigger,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";

export default function NewPostDialog() {
  const router = useRouter();
  const { doctorId } = useDoctor();
  const { data: specialties } = useSpecialties();
  const createPost = useCreatePost();

  const [open, setOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [body, setBody] = useState("");
  const [specialtyId, setSpecialtyId] = useState<string>("");

  const reset = () => {
    setTitle("");
    setBody("");
    setSpecialtyId("");
  };

  const handleSubmit = () => {
    if (!doctorId || !title.trim() || !body.trim()) return;
    createPost.mutate(
      { title: title.trim(), body: body.trim(), author_id: doctorId, specialty_id: specialtyId || undefined },
      {
        onSuccess: (post) => {
          setOpen(false);
          reset();
          router.push(`/forum/${post.id}`);
        },
      }
    );
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button disabled={!doctorId} size="sm">
          <Plus className="h-4 w-4" />
          New Post
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Start a discussion</DialogTitle>
          <DialogDescription>
            Topics/tags are auto-detected from your title + body, and the thread will be
            summarized by the Forum Assistant once it gets a few comments.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-3">
          <div>
            <Label htmlFor="post-title">Title</Label>
            <Input
              id="post-title"
              className="mt-1.5"
              maxLength={200}
              placeholder="e.g. Hyaluronidase dosing for vascular occlusion"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
          </div>
          <div>
            <Label htmlFor="post-body">Body</Label>
            <Textarea
              id="post-body"
              className="mt-1.5 min-h-[120px]"
              maxLength={2000}
              placeholder="Share the case, question, or protocol you want feedback on..."
              value={body}
              onChange={(e) => setBody(e.target.value)}
            />
          </div>
          <div>
            <Label htmlFor="post-specialty">Specialty (optional)</Label>
            <select
              id="post-specialty"
              className="mt-1.5 w-full h-9 rounded-lg border border-input bg-background px-3 text-sm"
              value={specialtyId}
              onChange={(e) => setSpecialtyId(e.target.value)}
            >
              <option value="">No specific specialty</option>
              {specialties?.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </div>
          <Button
            className="w-full"
            onClick={handleSubmit}
            disabled={!title.trim() || !body.trim() || createPost.isPending}
          >
            {createPost.isPending ? "Publishing..." : "Publish"}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
