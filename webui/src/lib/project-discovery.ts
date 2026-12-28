import type { WorkspaceScopePayload } from "@/lib/types";
import { sameWorkspacePath } from "@/lib/workspace";

/** Optional gateway capability. Absence keeps manual selection and the default scope. */
export const PROJECT_DISCOVERY_CAPABILITY = "webui.workspaces.discovery.v1";

export interface DiscoveredProject {
  name: string;
  path: string;
}

export interface WorkspaceProjectListing {
  schema_version: 1;
  status: "ok" | "disabled" | "missing" | "invalid" | "inaccessible";
  detail: string | null;
  root: string | null;
  projects: DiscoveredProject[];
  total: number;
  offset: number;
  limit: number;
  truncated: boolean;
  next_offset: number | null;
}

export interface ProjectDiscoverySource {
  enabled: boolean;
  /** Identity of the gateway this document is talking to. A change discards listed names. */
  hostKey: string;
  /** Authenticated session identity. Ending or replacing the session discards listed names. */
  sessionKey: string;
  load: (query: { offset: number; signal: AbortSignal }) => Promise<unknown>;
}

export interface DiscoveryQuery {
  generation: number;
  request: number;
  hostKey: string;
  sessionKey: string;
}

const PROJECT_STATUSES = new Set<WorkspaceProjectListing["status"]>([
  "ok",
  "disabled",
  "missing",
  "invalid",
  "inaccessible",
]);

function isListingStatus(value: string): value is WorkspaceProjectListing["status"] {
  return PROJECT_STATUSES.has(value as WorkspaceProjectListing["status"]);
}

function readProjects(value: unknown): DiscoveredProject[] | null {
  if (!Array.isArray(value)) return null;
  const projects: DiscoveredProject[] = [];
  for (const item of value) {
    if (!item || typeof item !== "object") return null;
    const row = item as Record<string, unknown>;
    if (typeof row.name !== "string" || !row.name || typeof row.path !== "string" || !row.path) {
      return null;
    }
    if (row.name === "." || row.name === ".." || /[/\\\0]/.test(row.name)) return null;
    projects.push({ name: row.name, path: row.path });
  }
  return projects;
}

function readCount(value: unknown, minimum: number): number | null {
  if (typeof value !== "number" || !Number.isInteger(value) || value < minimum) return null;
  return value;
}

/**
 * Accept only the listing contract the selector renders.
 * A malformed payload is refused so the UI cannot invent names or paths.
 */
export function parseWorkspaceProjectListing(value: unknown): WorkspaceProjectListing | null {
  if (!value || typeof value !== "object") return null;
  const data = value as Record<string, unknown>;
  if (data.schema_version !== 1 || typeof data.status !== "string" || !isListingStatus(data.status)) {
    return null;
  }
  if (data.detail !== null && typeof data.detail !== "string") return null;
  if (data.root !== null && typeof data.root !== "string") return null;
  const projects = readProjects(data.projects);
  const total = readCount(data.total, 0);
  const offset = readCount(data.offset, 0);
  const limit = readCount(data.limit, 1);
  if (!projects || total === null || offset === null || limit === null || typeof data.truncated !== "boolean") {
    return null;
  }
  if (
    data.next_offset !== null
    && (typeof data.next_offset !== "number" || !Number.isInteger(data.next_offset) || data.next_offset < 0)
  ) {
    return null;
  }
  if (data.status !== "ok" && projects.length > 0) return null;
  if (data.status === "ok" && projects.length > 0 && !data.root?.trim()) return null;
  return {
    schema_version: 1,
    status: data.status,
    detail: data.detail,
    root: data.root,
    projects: data.status === "ok" ? projects : [],
    total,
    offset,
    limit,
    truncated: data.truncated,
    next_offset: data.next_offset,
  };
}

/** Append a later page from the same root. A changed root is not merged. */
export function appendProjectPage(
  current: WorkspaceProjectListing,
  page: WorkspaceProjectListing,
): WorkspaceProjectListing | null {
  if (current.status !== "ok" || page.status !== "ok") return null;
  if (!current.root || page.root !== current.root || page.offset !== current.next_offset) return null;
  const seen = new Set(current.projects.map((item) => item.name));
  const projects = [...current.projects];
  for (const item of page.projects) {
    if (seen.has(item.name)) continue;
    seen.add(item.name);
    projects.push(item);
  }
  return {
    ...page,
    projects,
    offset: current.offset,
  };
}

export function beginDiscoveryQuery(
  previous: DiscoveryQuery | null,
  identity: { hostKey: string; sessionKey: string },
): DiscoveryQuery {
  return {
    generation: (previous?.generation ?? 0) + 1,
    request: (previous?.request ?? 0) + 1,
    hostKey: identity.hostKey,
    sessionKey: identity.sessionKey,
  };
}

export function continueDiscoveryQuery(
  active: DiscoveryQuery | null,
  identity: { hostKey: string; sessionKey: string },
): DiscoveryQuery | null {
  if (!active || active.hostKey !== identity.hostKey || active.sessionKey !== identity.sessionKey) {
    return null;
  }
  return { ...active, request: active.request + 1 };
}

/** A response applies only to the latest request for the same host and session. */
export function discoveryResultApplies(
  query: DiscoveryQuery,
  active: DiscoveryQuery | null,
): boolean {
  return active !== null
    && active.generation === query.generation
    && active.request === query.request
    && active.hostKey === query.hostKey
    && active.sessionKey === query.sessionKey;
}

export function projectDiscoverySource(input: {
  capabilities: readonly string[];
  hostKey: string;
  sessionKey: string;
  load: ProjectDiscoverySource["load"];
}): ProjectDiscoverySource | null {
  if (!input.capabilities.includes(PROJECT_DISCOVERY_CAPABILITY)) return null;
  return {
    enabled: true,
    hostKey: input.hostKey,
    sessionKey: input.sessionKey,
    load: input.load,
  };
}

export function scopeWithoutDiscovery(scope: WorkspaceScopePayload): WorkspaceScopePayload {
  if (!scope.discovery) return scope;
  const rest = { ...scope };
  delete rest.discovery;
  return rest;
}

/**
 * A listed choice keeps the gateway path the sidebar already groups on, and
 * adds the discovery marker so the gateway revalidates that child.
 */
export function scopeFromDiscoveredProject(
  base: WorkspaceScopePayload,
  project: DiscoveredProject,
  root: string,
  canUseFullAccess: boolean,
): WorkspaceScopePayload {
  const accessMode = !canUseFullAccess && !sameWorkspacePath(project.path, base.project_path)
    ? "restricted"
    : base.access_mode;
  return {
    ...scopeWithoutDiscovery(base),
    project_path: project.path,
    project_name: project.name,
    access_mode: accessMode,
    restrict_to_workspace: accessMode === "restricted",
    discovery: { root, name: project.name },
  };
}
