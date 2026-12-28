import { describe, expect, it } from "vitest";

import { groupSessions } from "@/lib/chat-groups";
import {
  appendProjectPage,
  beginDiscoveryQuery,
  continueDiscoveryQuery,
  discoveryResultApplies,
  parseWorkspaceProjectListing,
  projectDiscoverySource,
  scopeFromDiscoveredProject,
  scopeWithoutDiscovery,
  PROJECT_DISCOVERY_CAPABILITY,
  type WorkspaceProjectListing,
} from "@/lib/project-discovery";
import type { ChatSummary, WorkspaceScopePayload } from "@/lib/types";

const listing = (overrides: Partial<WorkspaceProjectListing> = {}): WorkspaceProjectListing => ({
  schema_version: 1,
  status: "ok",
  detail: null,
  root: "/home/nanobot/Work",
  projects: [{ name: "alpha", path: "/home/nanobot/Work/alpha" }],
  total: 1,
  offset: 0,
  limit: 50,
  truncated: false,
  next_offset: null,
  ...overrides,
});

const baseScope = (overrides: Partial<WorkspaceScopePayload> = {}): WorkspaceScopePayload => ({
  project_path: "/home/nanobot/workspace",
  project_name: "workspace",
  access_mode: "full",
  restrict_to_workspace: false,
  ...overrides,
});

describe("project discovery contract", () => {
  it("accepts a bounded listing and refuses names the selector must not invent", () => {
    expect(parseWorkspaceProjectListing(listing())).toEqual(listing());
    expect(parseWorkspaceProjectListing(listing({
      status: "missing",
      detail: "project root is not there",
      root: null,
      projects: [],
      total: 0,
    }))?.status).toBe("missing");
    expect(parseWorkspaceProjectListing(listing({ projects: [{ name: "../x", path: "/tmp/x" }] }))).toBeNull();
    expect(parseWorkspaceProjectListing(listing({ status: "inaccessible", projects: [] }))?.projects).toEqual([]);
    expect(parseWorkspaceProjectListing({ ...listing(), projects: [{ name: "alpha" }] })).toBeNull();
    expect(parseWorkspaceProjectListing(listing({ status: "ok", root: null, projects: [] }))?.root).toBeNull();
    expect(parseWorkspaceProjectListing(listing({ root: "  " }))).toBeNull();
  });

  it("does not merge a later page from a different root", () => {
    const first = listing({ truncated: true, next_offset: 1, total: 2 });
    const next = listing({
      projects: [{ name: "beta", path: "/home/nanobot/Work/beta" }],
      offset: 1,
      total: 2,
    });
    expect(appendProjectPage(first, next)?.projects.map((item) => item.name)).toEqual(["alpha", "beta"]);
    expect(appendProjectPage(first, listing({
      root: "/other",
      offset: 1,
      projects: [{ name: "beta", path: "/other/beta" }],
    }))).toBeNull();
  });

  it("drops a result that belongs to an older query, another host, or a finished session", () => {
    const first = beginDiscoveryQuery(null, { hostKey: "gateway-a", sessionKey: "session-1" });
    const reopened = beginDiscoveryQuery(first, { hostKey: "gateway-a", sessionKey: "session-1" });
    const switched = beginDiscoveryQuery(reopened, { hostKey: "gateway-b", sessionKey: "session-1" });
    const ended = beginDiscoveryQuery(switched, { hostKey: "gateway-b", sessionKey: "" });
    const page = continueDiscoveryQuery(reopened, { hostKey: "gateway-a", sessionKey: "session-1" });

    expect(discoveryResultApplies(first, reopened)).toBe(false);
    expect(discoveryResultApplies(reopened, reopened)).toBe(true);
    expect(discoveryResultApplies(reopened, switched)).toBe(false);
    expect(discoveryResultApplies(switched, ended)).toBe(false);
    expect(page && discoveryResultApplies(page, page)).toBe(true);
    expect(continueDiscoveryQuery(reopened, { hostKey: "gateway-b", sessionKey: "session-1" })).toBeNull();
  });

  it("keeps manual selection when the capability is absent", () => {
    expect(projectDiscoverySource({
      capabilities: ["webui.core.v1"],
      hostKey: "gateway-a",
      sessionKey: "session-1",
      load: async () => null,
    })).toBeNull();
    expect(projectDiscoverySource({
      capabilities: [PROJECT_DISCOVERY_CAPABILITY],
      hostKey: "gateway-a",
      sessionKey: "session-1",
      load: async () => null,
    })?.enabled).toBe(true);
  });

  it("puts a listed choice on the same project path the sidebar already groups", () => {
    const selected = scopeFromDiscoveredProject(
      baseScope({ discovery: { root: "/old", name: "old" } }),
      { name: "alpha", path: "/home/nanobot/Work/alpha" },
      "/home/nanobot/Work",
      false,
    );
    expect(selected).toEqual(expect.objectContaining({
      project_path: "/home/nanobot/Work/alpha",
      project_name: "alpha",
      access_mode: "restricted",
      restrict_to_workspace: true,
      discovery: { root: "/home/nanobot/Work", name: "alpha" },
    }));
    expect(scopeWithoutDiscovery(selected).discovery).toBeUndefined();

    const session = (path: string, name: string): ChatSummary => ({
      key: `websocket:${name}`,
      channel: "websocket",
      chatId: name,
      createdAt: "2026-12-28T00:00:00Z",
      updatedAt: "2026-12-28T00:00:00Z",
      preview: "",
      workspaceScope: { project_path: path, project_name: name, access_mode: "restricted" },
    });
    const groups = groupSessions(
      [
        session("/home/nanobot/Work/alpha", "alpha"),
        session("/srv/already-bound", "bound"),
      ],
      {
        pinned: "Pinned",
        all: "Chats",
        today: "Today",
        yesterday: "Yesterday",
        earlier: "Earlier",
        archived: "Archived",
        projects: "Projects",
        fallbackTitle: "Chat",
      },
      {
        pinnedKeys: [],
        archivedKeys: [],
        titleOverrides: {},
        projectNameOverrides: {},
        sessionOrder: [],
        showArchived: false,
        sort: "updated_desc",
        defaultWorkspacePath: "/home/nanobot/workspace",
      },
    );
    expect(groups.map((group) => group.projectPath)).toEqual([
      "/home/nanobot/Work/alpha",
      "/srv/already-bound",
    ]);
  });
});
