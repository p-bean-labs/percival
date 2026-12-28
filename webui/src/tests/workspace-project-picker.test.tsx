import { useState } from "react";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ThreadComposer } from "@/components/thread/ThreadComposer";
import { WorkspaceProjectPicker } from "@/components/thread/WorkspaceControls";
import type { ProjectDiscoverySource } from "@/lib/project-discovery";
import type { WorkspaceScopePayload } from "@/lib/types";

const defaultScope: WorkspaceScopePayload = {
  project_path: "/home/nanobot/workspace",
  project_name: "workspace",
  access_mode: "full",
  restrict_to_workspace: false,
};

function listing(overrides: Record<string, unknown> = {}) {
  return {
    schema_version: 1,
    status: "ok",
    detail: null,
    root: "/home/nanobot/Work",
    projects: [
      { name: "alpha", path: "/home/nanobot/Work/alpha" },
      { name: "beta", path: "/home/nanobot/Work/beta" },
    ],
    total: 2,
    offset: 0,
    limit: 50,
    truncated: false,
    next_offset: null,
    ...overrides,
  };
}

function deferred<T>() {
  let resolve: (value: T) => void = () => {};
  const promise = new Promise<T>((done) => {
    resolve = done;
  });
  return { promise, resolve };
}

function Picker({
  discovery,
  initial = defaultScope,
}: {
  discovery?: ProjectDiscoverySource | null;
  initial?: WorkspaceScopePayload;
}) {
  const [scope, setScope] = useState(initial);
  return (
    <WorkspaceProjectPicker
      isHero
      scope={scope}
      defaultScope={defaultScope}
      controls={{ can_change_project: true, can_use_full_access: true }}
      projectDiscovery={discovery}
      onChange={setScope}
    />
  );
}

describe("composer project discovery", () => {
  it("keeps the manual selector when the gateway does not announce discovery", async () => {
    const user = userEvent.setup();
    const load = vi.fn();
    render(<Picker />);

    await user.click(screen.getByRole("button", { name: "Choose project" }));

    expect(screen.getByRole("button", { name: /Default workspace/ })).toBeInTheDocument();
    expect(screen.getByLabelText("Paste path")).toBeInTheDocument();
    expect(screen.queryByText("Projects")).not.toBeInTheDocument();
    expect(load).not.toHaveBeenCalled();
  });

  it("lists projects when the selector opens and selects one immediately", async () => {
    const user = userEvent.setup();
    const load = vi.fn().mockResolvedValue(listing());
    render(<Picker discovery={{ enabled: true, hostKey: "gateway-a", sessionKey: "session-1", load }} />);

    expect(load).not.toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Choose project" }));
    expect(await screen.findByRole("button", { name: /alpha/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Default workspace/ })).toBeInTheDocument();
    expect(screen.getByText("The path and ~ are resolved on the gateway.")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /alpha/ }));

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Choose project" })).toHaveTextContent("alpha");
    await user.click(screen.getByRole("button", { name: "Choose project" }));
    expect(load).toHaveBeenCalledTimes(2);
  });

  it("moves between listed projects with the keyboard", async () => {
    const user = userEvent.setup();
    render(<Picker discovery={{
      enabled: true,
      hostKey: "gateway-a",
      sessionKey: "session-1",
      load: vi.fn().mockResolvedValue(listing()),
    }} />);
    await user.click(screen.getByRole("button", { name: "Choose project" }));
    const alpha = await screen.findByRole("button", { name: /alpha/ });
    alpha.focus();
    await user.keyboard("{ArrowDown}{Enter}");

    expect(screen.getByRole("button", { name: "Choose project" })).toHaveTextContent("beta");
  });

  it("distinguishes an empty root, an unavailable root, and a truncated list", async () => {
    const user = userEvent.setup();
    const { rerender } = render(<Picker discovery={{
      enabled: true,
      hostKey: "gateway-a",
      sessionKey: "session-1",
      load: vi.fn().mockResolvedValue(listing({ projects: [], total: 0 })),
    }} />);
    await user.click(screen.getByRole("button", { name: "Choose project" }));
    expect(await screen.findByText("No project folders in this root.")).toBeInTheDocument();
    await user.keyboard("{Escape}");

    rerender(<Picker discovery={{
      enabled: true,
      hostKey: "gateway-a",
      sessionKey: "session-1",
      load: vi.fn().mockResolvedValue(listing({
        status: "missing",
        detail: "project root is not there",
        root: null,
        projects: [],
        total: 0,
      })),
    }} />);
    await user.click(screen.getByRole("button", { name: "Choose project" }));
    expect(await screen.findByText("Project folders are unavailable.")).toBeInTheDocument();
    expect(screen.getByText("project root is not there")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /alpha/ })).not.toBeInTheDocument();
    await user.keyboard("{Escape}");

    rerender(<Picker discovery={{
      enabled: true,
      hostKey: "gateway-a",
      sessionKey: "session-1",
      load: vi.fn().mockResolvedValue(listing({ truncated: true, next_offset: 2, total: 3 })),
    }} />);
    await user.click(screen.getByRole("button", { name: "Choose project" }));
    expect(await screen.findByText("Only part of the project list is shown.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Show more projects" })).toBeInTheDocument();
  });

  it("discards a listing from an older query when the host or session changes", async () => {
    const user = userEvent.setup();
    const first = deferred<unknown>();
    const second = deferred<unknown>();
    const load = vi.fn()
      .mockReturnValueOnce(first.promise)
      .mockReturnValueOnce(second.promise);
    const { rerender } = render(<Picker discovery={{
      enabled: true,
      hostKey: "gateway-a",
      sessionKey: "session-1",
      load,
    }} />);
    await user.click(screen.getByRole("button", { name: "Choose project" }));
    expect(await screen.findByText("Loading projects")).toBeInTheDocument();

    rerender(<Picker discovery={{
      enabled: true,
      hostKey: "gateway-b",
      sessionKey: "session-1",
      load,
    }} />);
    first.resolve(listing({
      root: "/old",
      projects: [{ name: "stale", path: "/old/stale" }],
    }));
    expect(screen.queryByRole("button", { name: /stale/ })).not.toBeInTheDocument();

    second.resolve(listing({
      root: "/home/nanobot/Work",
      projects: [{ name: "fresh", path: "/home/nanobot/Work/fresh" }],
    }));
    expect(await screen.findByRole("button", { name: /fresh/ })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /stale/ })).not.toBeInTheDocument();
  });

  it("keeps the manual field free of a discovery marker", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(
      <WorkspaceProjectPicker
        isHero
        scope={{
          ...defaultScope,
          project_path: "/home/nanobot/Work/alpha",
          project_name: "alpha",
          discovery: { root: "/home/nanobot/Work", name: "alpha" },
        }}
        defaultScope={defaultScope}
        controls={{ can_change_project: true, can_use_full_access: true }}
        onChange={onChange}
      />,
    );
    await user.click(screen.getByRole("button", { name: "Choose project" }));
    fireEvent.change(screen.getByLabelText("Paste path"), {
      target: { value: "~/Work/manual" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Use Path" }));

    expect(onChange).toHaveBeenCalledWith(expect.objectContaining({
      project_path: "~/Work/manual",
      project_name: "manual",
    }));
    expect(onChange.mock.calls[0][0].discovery).toBeUndefined();
  });

  it("does not fetch a project list for the native folder picker", async () => {
    const load = vi.fn();
    const pickFolder = vi.fn().mockResolvedValue("/Users/test/native-project");
    Object.defineProperty(window, "nanobotHost", {
      configurable: true,
      value: { pickFolder },
    });
    render(
      <ThreadComposer
        onSend={vi.fn()}
        placeholder="Ask anything..."
        variant="hero"
        workspaceScope={defaultScope}
        workspaceDefaultScope={defaultScope}
        workspaceControls={{ can_change_project: true, can_use_full_access: true, can_pick_folder: true }}
        onWorkspaceScopeChange={vi.fn()}
        projectDiscovery={{ enabled: true, hostKey: "gateway-a", sessionKey: "session-1", load }}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: "Choose project" }));
    await waitFor(() => expect(pickFolder).toHaveBeenCalled());
    expect(load).not.toHaveBeenCalled();
    expect(screen.queryByText("Projects")).not.toBeInTheDocument();
  });
});
