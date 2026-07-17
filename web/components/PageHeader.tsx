import { ReactNode } from "react";
import { LucideIcon } from "lucide-react";
import PipelineInfoButton from "@/components/PipelineInfoButton";

/** Consistent page header used across the app - gradient title, optional
 * icon, a "how this works" flow-diagram button for demos, and a slot for
 * page-level actions (e.g. New Post). */
export default function PageHeader({
  title,
  description,
  icon: Icon,
  pipeline,
  actions,
}: {
  title: string;
  description?: string;
  icon?: LucideIcon;
  pipeline?: string;
  actions?: ReactNode;
}) {
  return (
    <div className="flex items-start justify-between gap-4">
      <div className="min-w-0">
        <div className="flex items-center gap-2.5">
          {Icon && (
            <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-primary/10 text-primary shrink-0">
              <Icon className="h-5 w-5" />
            </span>
          )}
          <h1 className="text-2xl font-semibold tracking-tight bg-gradient-to-br from-foreground to-foreground/70 bg-clip-text text-transparent">
            {title}
          </h1>
          {pipeline && <PipelineInfoButton pipeline={pipeline} />}
        </div>
        {description && <p className="text-sm text-muted-foreground mt-1.5 max-w-2xl">{description}</p>}
      </div>
      {actions && <div className="flex items-center gap-2 shrink-0">{actions}</div>}
    </div>
  );
}
