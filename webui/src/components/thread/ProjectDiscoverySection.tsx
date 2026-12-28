import { useEffect, useRef, useState, type KeyboardEvent } from "react";
import { Check, Folder } from "lucide-react";
import { useTranslation } from "react-i18next";

import {
  floatingItemClassName,
  floatingItemFocusClassName,
} from "@/components/ui/floating-surface";
import {
  appendProjectPage,
  beginDiscoveryQuery,
  continueDiscoveryQuery,
  discoveryResultApplies,
  parseWorkspaceProjectListing,
  type DiscoveryQuery,
  type WorkspaceProjectListing,
} from "@/lib/project-discovery";
import { cn } from "@/lib/utils";
import { sameWorkspacePath, shortWorkspacePath } from "@/lib/workspace";

type DiscoveryView = {
  query: DiscoveryQuery;
  phase: "loading" | "failed" | "ready";
  listing: WorkspaceProjectListing | null;
  loadingMore: boolean;
  pageError: boolean;
};

export function ProjectDiscoverySection({
  open,
  disabled,
  hostKey,
  sessionKey,
  load,
  selectedPath,
  onSelect,
}: {
  open: boolean;
  disabled?: boolean;
  hostKey: string;
  sessionKey: string;
  load: (query: { offset: number; signal: AbortSignal }) => Promise<unknown>;
  selectedPath?: string | null;
  onSelect: (project: { name: string; path: string }, root: string) => void;
}) {
  const { t } = useTranslation();
  const loadRef = useRef(load);
  loadRef.current = load;
  const activeQuery = useRef<DiscoveryQuery | null>(null);
  const listingRef = useRef<WorkspaceProjectListing | null>(null);
  const requestController = useRef<AbortController | null>(null);
  const [view, setView] = useState<DiscoveryView | null>(null);

  useEffect(() => {
    if (!open) {
      requestController.current?.abort();
      requestController.current = null;
      activeQuery.current = null;
      listingRef.current = null;
      setView(null);
      return;
    }
    const query = beginDiscoveryQuery(activeQuery.current, { hostKey, sessionKey });
    activeQuery.current = query;
    listingRef.current = null;
    setView({ query, phase: "loading", listing: null, loadingMore: false, pageError: false });
    requestController.current?.abort();
    const controller = new AbortController();
    requestController.current = controller;
    void loadRef.current({ offset: 0, signal: controller.signal })
      .then((payload) => {
        if (!discoveryResultApplies(query, activeQuery.current)) return;
        const listing = parseWorkspaceProjectListing(payload);
        listingRef.current = listing;
        setView({
          query,
          phase: listing ? "ready" : "failed",
          listing,
          loadingMore: false,
          pageError: false,
        });
      })
      .catch(() => {
        if (controller.signal.aborted || !discoveryResultApplies(query, activeQuery.current)) return;
        listingRef.current = null;
        setView({ query, phase: "failed", listing: null, loadingMore: false, pageError: false });
      });
    return () => {
      controller.abort();
      requestController.current?.abort();
    };
  }, [hostKey, open, sessionKey]);

  const visible = view && view.query.hostKey === hostKey && view.query.sessionKey === sessionKey
    ? view
    : null;
  const rawListing = visible?.listing ?? null;
  const listing = rawListing?.status === "ok" ? rawListing : null;
  const projects = listing?.projects ?? [];
  const unavailable = rawListing !== null && rawListing.status !== "ok";
  const empty = listing?.status === "ok" && projects.length === 0 && !listing.truncated;
  const truncated = listing?.status === "ok" && listing.truncated;
  const canLoadMore = Boolean(
    listing?.status === "ok" && listing.next_offset !== null && !visible?.loadingMore && !disabled,
  );

  const loadMore = () => {
    const current = listingRef.current;
    const nextOffset = current?.next_offset;
    if (!open || current?.status !== "ok" || nextOffset === null || nextOffset === undefined) return;
    const query = continueDiscoveryQuery(activeQuery.current, { hostKey, sessionKey });
    if (!query) return;
    activeQuery.current = query;
    setView((currentView) => (
      currentView ? { ...currentView, query, loadingMore: true, pageError: false } : currentView
    ));
    requestController.current?.abort();
    const controller = new AbortController();
    requestController.current = controller;
    void loadRef.current({ offset: nextOffset, signal: controller.signal })
      .then((payload) => {
        if (!discoveryResultApplies(query, activeQuery.current)) return;
        const page = parseWorkspaceProjectListing(payload);
        const merged = page ? appendProjectPage(current, page) : null;
        if (!merged) {
          setView({ query, phase: "ready", listing: current, loadingMore: false, pageError: true });
          return;
        }
        listingRef.current = merged;
        setView({ query, phase: "ready", listing: merged, loadingMore: false, pageError: false });
      })
      .catch(() => {
        if (controller.signal.aborted || !discoveryResultApplies(query, activeQuery.current)) return;
        setView({ query, phase: "ready", listing: current, loadingMore: false, pageError: true });
      });
  };

  const onListKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;
    const buttons = Array.from(
      event.currentTarget.querySelectorAll<HTMLButtonElement>("[data-discovered-project]"),
    );
    const index = buttons.indexOf(document.activeElement as HTMLButtonElement);
    if (index < 0) return;
    event.preventDefault();
    const next = event.key === "ArrowDown"
      ? Math.min(buttons.length - 1, index + 1)
      : Math.max(0, index - 1);
    buttons[next]?.focus();
  };

  const status = !visible || visible.phase === "loading"
    ? "loading"
    : visible.phase === "failed" || unavailable
      ? "unavailable"
      : empty
        ? "empty"
        : truncated
          ? "truncated"
          : "ok";

  return (
    <div
      className="px-1.5 py-1"
      data-project-discovery=""
      data-project-discovery-status={status}
      onKeyDown={onListKeyDown}
    >
      <p className="px-1.5 pb-1 text-[11px] font-semibold uppercase tracking-wide text-muted-foreground">
        {t("workspace.dialog.projects")}
      </p>
      {status === "loading" ? (
        <p role="status" className="px-1.5 py-2 text-[12px] text-muted-foreground">
          {t("workspace.dialog.projectsLoading")}
        </p>
      ) : null}
      {status === "unavailable" ? (
        <p role="alert" className="px-1.5 py-2 text-[12px] text-muted-foreground">
          {visible?.phase === "failed"
            ? t("workspace.dialog.projectsLoadFailed")
            : t("workspace.dialog.projectsUnavailable")}
          {visible?.listing && visible.listing.status !== "ok" && visible.listing.detail ? (
            <span className="mt-0.5 block truncate text-[11.5px]">{visible.listing.detail}</span>
          ) : null}
        </p>
      ) : null}
      {visible?.pageError ? (
        <p role="alert" className="px-1.5 py-1 text-[12px] text-muted-foreground">
          {t("workspace.dialog.projectsLoadFailed")}
        </p>
      ) : null}
      {empty ? (
        <p role="status" className="px-1.5 py-2 text-[12px] text-muted-foreground">
          {t("workspace.dialog.projectsEmpty")}
        </p>
      ) : null}
      {projects.length > 0 ? (
        <div role="group" aria-label={t("workspace.dialog.projects")} className="max-h-48 overflow-y-auto">
          {projects.map((project) => {
            const selected = sameWorkspacePath(selectedPath, project.path);
            return (
              <button
                key={project.name}
                type="button"
                data-discovered-project=""
                disabled={disabled}
                aria-pressed={selected}
                onClick={() => {
                  if (listing?.root) onSelect(project, listing.root);
                }}
                className={cn(
                  floatingItemClassName,
                  floatingItemFocusClassName,
                  "flex min-h-[44px] w-full cursor-default gap-3 px-1.5 py-1.5 focus:bg-muted/55",
                )}
              >
                <span className="grid h-8 w-8 shrink-0 place-items-center rounded-control bg-muted text-foreground/80">
                  <Folder className="h-4 w-4" />
                </span>
                <span className="min-w-0 flex-1 text-left">
                  <span className="block truncate text-[13px] font-semibold text-foreground">
                    {project.name}
                  </span>
                  <span className="block truncate text-[11.5px] text-muted-foreground">
                    {shortWorkspacePath(project.path)}
                  </span>
                </span>
                {selected ? <Check className="h-4 w-4 text-foreground/80" /> : null}
              </button>
            );
          })}
        </div>
      ) : null}
      {truncated ? (
        <p role="status" className="px-1.5 pt-1 text-[11.5px] text-muted-foreground">
          {t("workspace.dialog.projectsTruncated")}
        </p>
      ) : null}
      {canLoadMore ? (
        <button
          type="button"
          onClick={loadMore}
          className="mt-1 w-full rounded-full px-2 py-1.5 text-left text-[12px] font-medium text-foreground/80 hover:bg-muted/55"
        >
          {t("workspace.dialog.projectsLoadMore")}
        </button>
      ) : null}
    </div>
  );
}
