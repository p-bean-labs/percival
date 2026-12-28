# Percival

<p align="center">
  <img src="docs/brand/og.jpg" width="880" alt="Percival. A grey cat rests on a server inside an amber ring. The line reads: Your knowledge. Your AI. Your way.">
</p>

<p align="center">
  <strong>Your knowledge. Your AI. Your way.</strong><br>
  A personal, private AI agent from Positronic Bean Labs.
</p>

<p align="center">
  <a href="./docs/percival-governance.md"><img alt="Status: private development" src="https://img.shields.io/badge/status-private%20development-0B1324?style=flat-square"></a>
  &nbsp;
  <a href="#where-it-runs"><img alt="Platform: Linux" src="https://img.shields.io/badge/platform-Linux-1D4ED8?style=flat-square"></a>
  &nbsp;
  <a href="./LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-9A3412?style=flat-square"></a>
  &nbsp;
  <a href="./docs/percival-governance.md"><img alt="Public release: January 2027 forecast" src="https://img.shields.io/badge/public%20release-January%202027%20forecast-0B1324?style=flat-square"></a>
</p>

Percival is built to do more than answer a question. It keeps context you can return to, uses tools you authorize, and leaves the result for you to review.

Release **0.2.5** publishes a new installer for the same Linux image and the same Linux x86-64 terminal client as release 0.2.4. [Install](#install) is the way to put that release on a machine. This repository remains the development tree. The product page can still show a pre-launch notice until that notice is changed on its own.

<p align="center">
  <a href="#what-percival-does">What it does</a>
  &nbsp;·&nbsp;
  <a href="#interface">Interface</a>
  &nbsp;·&nbsp;
  <a href="#where-it-runs">Where it runs</a>
  &nbsp;·&nbsp;
  <a href="#install">Install</a>
  &nbsp;·&nbsp;
  <a href="#quick-start">Quick start</a>
  &nbsp;·&nbsp;
  <a href="#guides">Guides</a>
</p>

## What Percival does

An AI agent can talk with you and can also carry out steps of a task, inside limits you set. Percival is designed as a personal agent: it can retain information for later and use authorized tools to help finish work. You define the task. Percival coordinates it. You review the outcome before you continue.

**Percival Knowledge** is the memory. It organizes notes, sources, and reference material, shows connections among them, and retrieves context according to the version and the settings of the installation. It is not a perfect or unlimited memory.

**Positronic Apps** are the capabilities. They combine MCP servers and Workflow Skills. An MCP server gives Percival access to a tool or a source you authorize. A Workflow Skill describes the steps and the criteria for a task. A listing of servers, skills, or chat channels shows what the installation offers. It does not, by itself, prove that every entry is connected or that every skill succeeds.

<table>
  <tr>
    <td align="center" width="25%">
      <img src="docs/brand/use-research.png" width="132" alt="Illustration of papers under a magnifying glass."><br>
      <b>Research and study</b>
    </td>
    <td align="center" width="25%">
      <img src="docs/brand/use-analyze.png" width="132" alt="Illustration of a chart on a screen."><br>
      <b>Analyze and build</b>
    </td>
    <td align="center" width="25%">
      <img src="docs/brand/use-organize.png" width="132" alt="Illustration of a checklist on a calendar page."><br>
      <b>Organize work</b>
    </td>
    <td align="center" width="25%">
      <img src="docs/brand/use-documents.png" width="132" alt="Illustration of pages being assembled into a document."><br>
      <b>Prepare documents</b>
    </td>
  </tr>
</table>

These illustrations suggest kinds of individual work. The tools, the sources, and the results depend on the installation.

## Interface

A working installation can show a conversation where the agent reports steps and calls tools, MCP servers you install and authorize, skills you enable, chat channels you choose to connect, scheduled automations, and a knowledge graph.

These screens are from a working installation of this tree. A screen shows that installation's interface. It is not a public release, a security audit, or proof that every visible control is ready.

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/brand/ui-workbench.png" alt="Percival workbench. The prompt asks: What are we building today?"><br>
      <b>Workbench</b>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/brand/ui-mcp.png" alt="MCP containers page in one installation. Several servers, including weather and osm, are marked running and connected."><br>
      <b>MCP servers</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/brand/ui-channels.png" alt="Channels page listing chat integrations, including WebSocket, Email, Slack, and Telegram. Some entries require dependencies."><br>
      <b>Chat channels</b>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/brand/ui-graph.png" alt="Knowledge graph from one installation, with colored communities listed beside the canvas."><br>
      <b>Knowledge graph</b>
    </td>
  </tr>
</table>

## Where it runs

Percival runs in an environment you administer: your own computer, or a VPS you control. The browser workbench, the terminal, and connected chat apps share one gateway. That gateway can keep channels and scheduled work running after you close a local client.

The published image is `linux/amd64`. Linux x86-64 with Docker Engine 28 or newer is the platform exercised end to end for release 0.2.5. The same release ships a shell installer for macOS and a PowerShell installer for Windows. Those two scripts have not had a Docker Desktop session, so a Mac or a Windows machine can run the checks below and still meet a limit the Linux rehearsal did not see.

| Surface | How you open it |
|---|---|
| Browser workbench | `nanobot webui` |
| Terminal | `nanobot` |
| One request, then exit | `nanobot -m "Hello!"` |
| Long-running gateway | `nanobot gateway` or `nanobot gateway --background` |
| Chat apps | [Chat Apps](docs/use/chat-apps.md) |
| Python | [Python SDK](docs/extend/python-sdk.md) |
| Other programs | [OpenAI-compatible API](docs/extend/openai-api.md) |

## Privacy

Your installation holds the agent, its memory, its authorized tools, and its credentials. Choose where that data lives and which providers it may call.

Remote inference sends the request, and the data that request needs, to the provider you select. What that provider retains, who can access it, and how it is protected follow that provider's policies and your configuration. Local inference is available only when the installation is configured for it.

Keep secrets out of the repository. Prefer environment-variable references in config, and read [SECURITY.md](SECURITY.md) before you expose a gateway beyond your own machine.

## Open source

Percival is free to use, and it is intended to remain free of a license fee. The license is the MIT License in [LICENSE](LICENSE). You may study the code, adapt it to your own work, use it inside a company, or incorporate it into a commercial product, under the terms of that license.

A server, a model, or another external service can still cost money. Those charges come from the provider you choose, not from a Percival license.

The source repository is `p-bean-labs/percival`, and it is public. Tagging, publishing a package, and publishing an image each require their own approval. The rules are in [project governance](docs/percival-governance.md).

## Names in this checkout

The product is Percival. Several inherited names are still the names the software uses. They are not a second product, and they are not a published Percival package.

| Name | Current value |
|---|---|
| Product | Percival |
| Owner | Positronic Bean Labs, Bill Kopp (`bill.kopp.dev@gmail.com`) |
| Command you run | `nanobot` |
| Python import | `nanobot` |
| Package metadata in this checkout | `percival-ai` 0.2.3 in `pyproject.toml` |
| Publication | installer, image, and Linux terminal client for 0.2.5; `pip install percival-ai` is not that installer |
| State directory | `~/.percival` |
| Container state directory | `/home/nanobot/.percival` |

`percival-ai` 0.2.3 is the package metadata in this checkout. The published install is release 0.2.5. The image bytes are the same as release 0.2.4. On 2026-12-06 the operator set that package name and the default directory `~/.percival`. An existing `~/.nanobot` tree is not copied. Previous data stays there until an explicit operator migration. The upstream project [HKUDS/nanobot](https://github.com/HKUDS/nanobot) has its own releases, its own PyPI package `nanobot-ai`, and its own site at `nanobot.wiki`. Do not install that package as Percival. `pip install percival-ai` does not install this release. Copyright in the inherited work remains with Xubin Ren and the nanobot contributors. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Para diagnosticar a memória nativa e executar `kg bundle path`, `bundle init`
ou `kg doctor` no ambiente do gateway Docker, consulte o
[guia de KG](docs/kg-migration.md#comandos-no-gateway-docker). O provisionamento
automático de bundles descrito no Plano 14 pertence à candidata em desenvolvimento;
a release 0.2.5 abaixo ainda não o contém.

## Install

Release **0.2.5** is the published install. The tag [v0.2.5](https://github.com/p-bean-labs/positronic-apps/releases/tag/v0.2.5) points at commit `b17117c0c5285d95a67e44b3b2298b628fb5fd7748295d8789ed116db3f87958` in `p-bean-labs/positronic-apps`. The release reported `immutable: true`. Tag `v0.2.4` remains in place.

The agent image is not a new build. It is `docker.io/pbeanlabs/percival:0.2.5-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`, the same manifest as `v0.2.4` and `v0.2.3`, built from product revision `3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188`. Inside that image, `product_version` remains `0.2.3` and `nanobot --version` reports `v0.2.3`. The Linux x86-64 terminal client is the ELF published with `v0.2.4`, SHA-256 `2c384fbe7fa97b493305d8060c8012a6c18add53023ff23a25adee2746fb0172`, from client revision `5c7db6ab4a719d175371f3939b666668d23b28f0`.

The new bytes are the installer, packed from IaC revision `213c6c7da4609bedd1eb71d1a7d95b6866e0d72d`. It refuses to clear a recorded activation attempt when the running gateway does not bind, read-write, the projects directory named by the recipe. An update from `v0.2.4` keeps this image digest, so it is not an image swap. This publication did not change the Percival installation on this host.

The installer asks for an instance password in the terminal, pulls the pinned image, and starts the gateway on `127.0.0.1:18790` and the workbench on `http://127.0.0.1:8765`. State stays in `~/.percival` on the host. New projects go in `~/Work`, which the gateway sees at `/home/nanobot/Work`. The image already contains the agent. The installer does not install Docker, Python, the GitHub CLI, or a model provider. It stops when Python, Docker, Compose, or `gh` is missing, and it changes nothing until those checks pass.

An upgrade from `v0.2.2` to `v0.2.3` is a compatible image swap. Releases 0.2.4 and 0.2.5 use that same image digest, so neither step swaps the image. An upgrade prepares `~/Work` when that directory is absent and leaves an existing `Work` directory in place. On a machine that already has an installation, `--installation-id` must be the id already recorded, and the run is `--operation update`. The commands below use `percival`, which is the id for a first install.

The published Compose starts the gateway without an MCP Docker broker sidecar.
Installation can continue when the token file is absent. The installer's
`check-token` step validates the local file before state initialization and
refuses an invalid file while preserving it. A gateway-owned, readable token
with mode `0600` is accepted if its contents pass validation. To see whether
a broker is reachable after startup, open **MCP containers** in the WebUI. A
missing-token warning on older gateways is expected for this profile. See the
[WebUI guide](docs/use/webui.md#mcp-containers) for the saved configuration and
broker status shown in the panel.

Do this in two steps. First install the dependencies below. Then download the installer, check its SHA-256, and run it.

### Dependencies

Two lists. The first is what the installer checks before it downloads anything. The second is what a running installation needs before the agent can answer.

| Needed to install                                                | What it is for                                                                                                                                                                                                |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Python 3.11 or newer                                             | Runs the installer. On Linux and macOS the command is `python3`. On Windows the installer looks for `py -3.12`, then `py -3`, then `python`. Set `PERCIVAL_PYTHON` to choose another interpreter.             |
| GitHub CLI (`gh`)                                                | Must provide `gh attestation verify` with `--bundle` and `--signer-workflow`. The installer uses it to verify the bundle before pulling the image. Install it from [cli.github.com](https://cli.github.com/). |
| `curl` on Linux and macOS, or PowerShell on Windows              | Downloads the installer. PowerShell is already on Windows.                                                                                                                                                    |
| Docker Engine 28.0.0 or newer, with `docker compose` v2 or newer | Pulls and runs the published `linux/amd64` image. On Linux this is Docker Engine. On macOS and Windows this is Docker Desktop with a Linux container backend. See [Install Docker](#install-docker).          |
| Your own user                                                    | The account that will own `~/.percival` and `~/Work`. The daemon must accept `docker` from that user.                                                                                                         |

Docker images built from this source include `curl`, `tmux`, and `gh` for
the bundled weather, tmux, and GitHub skills. The installer runs attestation
verification with the host's `gh`.

| Needed to run the agent | What it is for |
| --- | --- |
| The Docker daemon, still running | The gateway is the container `percival-nanobot-gateway-1`. Closing the terminal does not stop it. Stopping the daemon does. |
| Loopback ports `18790` and `8765` | Health and the workbench. Both stay on `127.0.0.1`. |
| The instance password from the installer | Opens the workbench. |
| One supported provider, a company endpoint, or a local model, plus the credential that service requires | A reply calls that model. Local providers such as Ollama may not need a key. The choices are in [Providers and Models](docs/configure/providers.md). A provider can charge for use. Percival does not. |

The published image is `linux/amd64`. On Apple Silicon, Docker Desktop runs it by emulation.

### Install Docker

Docker is required for the published Percival installer. Set it up before running the installer.

#### Ubuntu 24.04 LTS (x86-64)

On a host where Docker is missing, install Docker Engine and Compose v2 from Ubuntu's repositories, then start Docker.

```bash
sudo apt update
sudo apt install docker.io docker-compose-v2
sudo systemctl enable --now docker
```

Both packages are in Ubuntu's `universe` repository. If APT cannot find them, enable it with `sudo add-apt-repository universe` and repeat the installation. Keep the Ubuntu updates and security repositories enabled so APT can select an Engine version that meets the minimum below. [Ubuntu 24.04 Docker packages](https://packages.ubuntu.com/search?keywords=docker&suite=noble)

The Ubuntu package build `2.40.3+ds1-0ubuntu1~24.04.1` omits `bind.create_host_path: false` from the JSON produced by `docker compose config`. The Percival 0.2.2 installer refused this output; 0.2.3 accepts the omission when the Compose recipe explicitly declares the value. The 0.2.3 fix was exercised with the Ubuntu Compose package on Ubuntu 24.04.5 LTS x86-64. Docker Compose v5.8.1 also retained the field in a local rendering check. See [Docker's Compose plugin installation guide](https://docs.docker.com/compose/install/linux/#install-the-plugin-manually).

#### Other Linux distributions (x86-64)

Set up Docker's package repository using the guide for [Debian](https://docs.docker.com/engine/install/debian/), [Fedora](https://docs.docker.com/engine/install/fedora/), or [your distribution](https://docs.docker.com/engine/install/). Install Docker Engine 28 or newer and a v2 release of the `docker-compose-plugin` package, then start Docker with `sudo systemctl enable --now docker` on systemd hosts.

On Linux, if Docker reports a socket permission error for the account that will run Percival, you can grant that account access on a host you administer.

```bash
sudo usermod -aG docker "$(id -un)"
```

Log out and back in before continuing. Membership in the `docker` group grants root-level privileges. [Docker Engine post-installation](https://docs.docker.com/engine/install/linux-postinstall/#manage-docker-as-a-non-root-user)

#### macOS (Apple Silicon)

1. Download the Apple Silicon `Docker.dmg` from [Docker Desktop for Mac](https://docs.docker.com/desktop/setup/install/mac-install/).
2. Open the disk image and drag Docker into Applications.
3. Launch Docker from Applications, finish the setup prompts, and wait for the engine to start.

#### Windows x64

1. If WSL is missing, open PowerShell as Administrator, run `wsl --install --no-distribution`, and restart when prompted. [Microsoft WSL commands](https://learn.microsoft.com/en-us/windows/wsl/basic-commands)
2. Download the x86-64 installer from [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/) and select the WSL 2 backend during setup.
3. Open Docker Desktop from the Start menu and wait for it to start. If it is in Windows container mode, select **Switch to Linux containers** from the Docker tray menu. Run the checks and the Percival installer from Windows PowerShell.

#### Verify Docker

Run these checks as the same user who will install Percival.

```text
docker version --format '{{.Server.Version}}'
docker compose version
docker info --format '{{.OSType}}'
```

The server must report Docker Engine 28.0.0 or newer. Check that Compose reports version 2 or newer and that the container OS is `linux`.

### 1. Install the host tools

| System | Put these on the machine | The installer also requires |
| --- | --- | --- |
| Linux x86-64 | `python3` 3.11 or newer, `gh`, and `curl` | Docker Engine 28.0.0 or newer, with `docker compose` v2 or newer, and a Linux container backend. Run as your own user. |
| macOS Apple Silicon | `python3` 3.11 or newer and `gh` | Docker Desktop, able to run `linux/amd64` images. `curl` is already there. |
| Windows x64 | `py -3` at Python 3.11 or newer, with 3.12 as the reference, and `gh` | Docker Desktop with Linux containers. PowerShell is already there. |

#### Linux

Keep the Docker daemon running while you set up the remaining tools.

Ubuntu and Debian:

```sh
sudo apt-get update
sudo apt-get install python3 curl
```

Ubuntu 24.04's `gh` 2.45.0 lacks the `attestation` command. Add the official GitHub CLI APT repository to install or upgrade `gh`. If the repository is already configured, run only the last two commands. [Official GitHub CLI APT instructions](https://github.com/cli/cli/blob/trunk/docs/install_linux.md#debian)

```sh
sudo install -d -m 0755 /etc/apt/keyrings
gh_keyring=$(mktemp) &&
  curl -fsSLo "$gh_keyring" https://cli.github.com/packages/githubcli-archive-keyring.gpg &&
  sudo install -m 0644 "$gh_keyring" /etc/apt/keyrings/githubcli-archive-keyring.gpg &&
  printf 'deb [arch=%s signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main\n' "$(dpkg --print-architecture)" |
  sudo tee /etc/apt/sources.list.d/github-cli.list >/dev/null
sudo apt update
sudo apt install gh
```

Fedora:

```sh
sudo dnf install python3 curl gh
```

Arch Linux. The GitHub CLI package name is `github-cli`.

```sh
sudo pacman -S --needed python curl github-cli
```

Then check:

```sh
python3 --version
command -v gh docker curl
gh attestation verify --help
docker version --format '{{.Server.Version}}'
docker compose version
```

`python3 --version` must report 3.11 or newer. `docker version` must report Engine 28.0.0 or newer, and `docker compose version` must report version 2 or newer. Set `PERCIVAL_PYTHON` when the `python3` on `PATH` is older than 3.11 and another interpreter is the one you want.

#### macOS Apple Silicon

```sh
brew install python gh
```

When `brew` is missing, install Homebrew from [brew.sh](https://brew.sh) and run the command again. Open a new terminal when the checks below do not see the new tools.

```sh
python3 --version
command -v gh docker
gh attestation verify --help
docker version --format '{{.Server.Version}}'
uname -m
```

`python3 --version` must report 3.11 or newer, and `uname -m` must report `arm64`. The published image is `linux/amd64`, so Docker Desktop runs it by emulation. This release has not been exercised on a Mac.

#### Windows x64

```powershell
winget install --id Python.Python.3.12 -e --accept-package-agreements --accept-source-agreements
winget install --id GitHub.cli -e --accept-package-agreements --accept-source-agreements
```

Close the terminal and open a new one so the new commands are on `PATH`. Keep the Python launcher enabled.

```powershell
py -3 --version
gh --version
gh attestation verify --help
docker version
docker compose version
```

`py -3 --version` must report 3.11 or newer. The Windows installer looks for `py -3.12`, then `py -3`, then `python`, unless `PERCIVAL_PYTHON` names an interpreter. This release has not been exercised on Windows. Local execution policy can block the script, and a browser download can carry a `Zone.Identifier` mark.

Before downloading the installer, confirm that `gh attestation verify --help` lists `--bundle` and `--signer-workflow`. If it reports `unknown command "attestation"`, update GitHub CLI from the source above for your platform. If the error persists, check `command -v gh` on Linux or macOS, or `Get-Command gh` in PowerShell, for an older executable earlier on `PATH`. Repeat the check and then rerun the installer with the same arguments. [GitHub CLI attestation reference](https://cli.github.com/manual/gh_attestation_verify)

### 2. Install Percival

Download the installer from the tag, check its SHA-256, and then run it. The same bytes are on the release for every system. Linux and macOS use the shell script. Windows uses the PowerShell script.

#### Linux x86-64

```sh
curl -fsSL --output install-percival.sh \
  https://github.com/p-bean-labs/positronic-apps/releases/download/v0.2.5/install-percival.sh &&
printf '%s  %s\n' cfea33ac3f2d1c2343df475a7ebff720769ed88977c580263eb88d37cf8177bf install-percival.sh | sha256sum -c - &&
bash ./install-percival.sh \
  --installation-id percival \
  --bundle-url "https://github.com/p-bean-labs/positronic-apps/releases/download/v0.2.5/percival-install-bundle.tar.gz" \
  --repository p-bean-labs/positronic-apps \
  --signer-workflow p-bean-labs/positronic-apps/.github/workflows/attest-bundle.yml \
  --version 0.2.5
```

#### macOS Apple Silicon

```sh
curl -fsSL --output install-percival.sh \
  https://github.com/p-bean-labs/positronic-apps/releases/download/v0.2.5/install-percival.sh &&
printf '%s  %s\n' cfea33ac3f2d1c2343df475a7ebff720769ed88977c580263eb88d37cf8177bf install-percival.sh | shasum -a 256 -c - &&
bash ./install-percival.sh \
  --installation-id percival \
  --bundle-url "https://github.com/p-bean-labs/positronic-apps/releases/download/v0.2.5/percival-install-bundle.tar.gz" \
  --repository p-bean-labs/positronic-apps \
  --signer-workflow p-bean-labs/positronic-apps/.github/workflows/attest-bundle.yml \
  --version 0.2.5
```

#### Windows x64

```powershell
Invoke-WebRequest -Uri https://github.com/p-bean-labs/positronic-apps/releases/download/v0.2.5/install-percival.ps1 -OutFile install-percival.ps1
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath .\install-percival.ps1).Hash
if ($hash -ne '3454D484F4D761A5486A8EE1349D2092F4B73EFB8E70D5A333F582E5CF8FE5DB') {
  throw 'SHA-256 mismatch'
} else {
  powershell -NoProfile -File .\install-percival.ps1 `
    --installation-id percival `
    --bundle-url "https://github.com/p-bean-labs/positronic-apps/releases/download/v0.2.5/percival-install-bundle.tar.gz" `
    --repository p-bean-labs/positronic-apps `
    --signer-workflow p-bean-labs/positronic-apps/.github/workflows/attest-bundle.yml `
    --version 0.2.5
}
```

The bundle in this release is `percival-install-bundle.tar.gz`, SHA-256 `87caf31620e4014762acb96ae6f41627d64baf3c6d1b641d7860107db7d936aa`. The installer checks that file, and its attestation sidecar `percival-install-bundle.tar.gz.attestation.jsonl` (SHA-256 `8167a387ab77b101842408d88db12bfbb4ad8aae2a8fa1f2423fd6d9e007197e`), before it pulls the image. The image is `docker.io/pbeanlabs/percival:0.2.5-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`. It includes the Linux x86-64 terminal client. macOS and Windows have not been exercised with this release. The image still contains `CVE-2026-60002`; this release does not fix or waive it.

### What has been exercised on 0.2.5

| System | Exercised | Still open |
| --- | --- | --- |
| Linux x86-64 | Public release assets and their SHA-256 values, anonymous inspect of `0.2.5-3b15a6f`, a clean-account install from the public `--bundle-url` on disposable Docker Engine 29.10.1, guided install, WebUI login and bootstrap, persistence after restart, non-interactive reexecution, update from the public `v0.2.4` assets on a second disposable Engine, and refusal of `recover` while that deployment was healthy. The image digest is unchanged, so this release does not swap the image and a mid-swap interruption was not reachable. | macOS, Windows, and a second physical machine. This publication did not update the Percival installation on this host. |

### What has been exercised on 0.2.4

| System | Exercised | Still open |
| --- | --- | --- |
| Linux x86-64 | Public release assets and their SHA-256 values, anonymous image inspect of `0.2.4-3b15a6f`, a clean-account install from the public `--bundle-url` on disposable Docker Engine 29.10.1, guided install, update and recovery of an install that already used this digest, and the published Linux terminal client. The image digest is the same as `v0.2.3`, so this release does not replace that image. On 2026-12-16 the public installer updated this host with `--installation-id host-percival` and `--operation update`: `result=activated`, credential reused, `Work` reused, health and workbench HTTP 200, and `~/.local/bin/percival` written by that run. The gateway container was recreated on the same digest. The MCP containers already running were left in place. | macOS, Windows, and a second physical machine. |

### What has been exercised on 0.2.3

| System | Exercised | Still open |
| --- | --- | --- |
| Linux x86-64 | Public image pull and bundle attestation, `--inspect`, guided install, WebUI login, project creation under `Work`, persistence after restart, installer reexecution, upgrade from `v0.2.2`, interrupted-swap recovery to `v0.2.2`, and completed upgrade to `v0.2.3`, on disposable Docker Engine 29.10.1 and Compose 5.8.1. The Ubuntu 24.04.5 package Compose 2.40.3 build was also exercised with the local candidate. The public 0.2.3 installer upgraded this host; health, WebUI HTTP response, state backup, and `Work` bind were checked. A locally built broker connected five MCP servers and passed a safe Weather call. | Notes MCP: its configured image is absent and an earlier restart transition remains unresolved. The local broker build is not a published broker artifact; this host test does not qualify Engine 29 for general broker support. |
| macOS Apple Silicon | The shell script's arguments, exit codes, and refusal paths on this Linux host. | A Mac, Docker Desktop, `linux/amd64` emulation, bind mounts, login, restart, and recovery. |
| Windows x64 | The script parsed by PowerShell 7.4.6 in a container, plus fixture tests. Ten execution tests stay skipped where `pwsh` is absent. | Windows 11, Windows PowerShell 5.1, execution policy, `Zone.Identifier`, drives, and Docker Desktop. |

### Diagnose an installer refusal

Check `docker version --format '{{.Server.Version}}'`, `docker compose version` and
`docker info --format '{{.OSType}}'` as the account running the installer.
It requires Docker Engine 28.0.0 or newer, a Linux container backend and
Compose v2 or newer with `config --format json`. The Engine minimum
protects the installer’s loopback port bindings. [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/)

Run `gh attestation verify --help` before installing. The installer uses
`--repo`, `--signer-workflow`, `--source-ref`, `--bundle`,
`--custom-trusted-root` and `--format json` to verify the bundle offline.
GitHub CLI 2.106.0 passed this verification on Ubuntu 24.04.5 LTS x86-64.
[GitHub CLI attestation verification](https://cli.github.com/manual/gh_attestation_verify)

- **Compose validation.** Release 0.2.2 refuses the Compose JSON produced by
  Ubuntu's `docker-compose-v2` package `2.40.3+ds1-0ubuntu1~24.04.1` because
  it omits the explicit `create_host_path: false` value. Compose v5.8.1
  preserved the value in a rendering check for 0.2.2. That check covered
  rendering only. The installer fix was exercised on Ubuntu 24.04.5 LTS
  x86-64 with Engine 29.1.3 and the Ubuntu Compose package above.
  After correcting the preflight failure, rerun with the
  same `--installation-id`, account and Docker target to resume the existing
  record. If you used the default installation ID, leave the option omitted
  again.
- **Engine refusal.** A server older than 28.0.0 or a non-Linux backend is
  refused before the image pull. Check the server version and container OS
  on the Docker context selected by the installer.
- **Bind failure during activation.** If Docker reports that a bind source
  path does not exist, check the state and `Work` paths on the selected
  daemon host and confirm that they are available to Docker. Use the
  installer’s reported paths and preserve the installation ID.

### After the installer finishes

The workbench is [http://127.0.0.1:8765](http://127.0.0.1:8765). Health is `127.0.0.1:18790`. Both addresses are on this computer only. From another machine, open an SSH tunnel to those loopback ports. Do not publish them on the network.

On a terminal where `percival` is installed and on `PATH`, type `percival`. Release v0.2.5 installs that command on Linux x86-64. If the file exists at `~/.local/bin/percival` and the shell does not find `percival`, run that absolute path, or add `~/.local/bin` to `PATH` and open a new terminal. If only the gateway is up, use the workbench URL above or rerun the installer to install the command.

The instance password is typed in the terminal with hidden characters. The installer asks for a new password only after it confirms that no usable verifier is stored. It does not print the password. If the run stops with `result=prepared state=awaiting-password`, rerun the same command in a terminal and type the password there.

Data stays in `~/.percival`. Projects stay in `~/Work`. Those are the effective paths the installer prints before it asks you to continue. A directory that already has data and is not linked to this installation is left in place.

The workbench can open before a model is configured. Choose a provider, a credential, and a model in **Settings → Models**, then send a short message. Until that credential is set, the agent has nothing to call. New projects are created under `~/Work` with `create_project`. The gateway keeps running after you close the browser or the terminal client. To see the recorded deployment:

```sh
python3 -c 'from pathlib import Path; print(Path.home().joinpath(".config/pblabs/percival/deployment.lock").read_text())'
```

On Windows, the same record is under `%USERPROFILE%\.config\pblabs\percival\deployment.lock` when the installer used that home.

## Install from this checkout

You need Linux, Python 3.11 or newer, and Git. [Bun](https://bun.sh/) is required to run the terminal UI from `tui/` and to rebuild WebUI assets from `webui/`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
nanobot --version
```

If `nanobot` is not on `PATH`, call `.venv/bin/nanobot`.

The contributor environment is in [CONTRIBUTING.md](CONTRIBUTING.md). It installs the `dev` extra, then runs `uv sync --all-extras --dev`, the channel-dependency install, `basedpyright nanobot`, and `ruff check .`.

Pages under `docs/` still show the command `nanobot`. Two of them, [Start Without Technical Background](docs/start/start-without-technical-background.md) and [Install and Quick Start](docs/start/quick-start.md), also still print the HKUDS/nanobot PyPI installer. For a machine install, use [Install](#install). For work inside this checkout, use the commands in this section. For identity, distribution, and release status, this README and [project governance](docs/percival-governance.md) prevail.

## Quick start

Open the browser workbench:

```bash
nanobot webui
```

The launcher creates the config and workspace when they are missing, starts or joins the local gateway, and opens [http://127.0.0.1:8765](http://127.0.0.1:8765). A new install can open before a model is configured. The first-run WebUI binds to localhost.

1. Open **Settings → Models** and choose a provider, a credential, and a model.
2. Start a topic and send `Hello!`.
3. Before project work, choose the workspace and the access mode in the composer. When the gateway announces project discovery, that selector lists the immediate folders under the gateway's project root. On a Docker install those folders are the children of `~/Work`, which the gateway sees at `/home/nanobot/Work`.

A normal reply means the provider, the model, the workspace, and the local gateway are working together.

Leave channels and automations running after the local clients exit:

```bash
nanobot gateway --background
nanobot gateway status
nanobot gateway logs
nanobot gateway restart
nanobot gateway stop
```

Finish model setup in the WebUI before you switch the gateway to the background.

To stay in the terminal, run `nanobot`. That client uses the launch directory as its workspace and shares saved conversations with the WebUI. Type `/` for commands. Press `Enter` to send.

For a single check from a script:

```bash
nanobot -m "Hello!"
```

If no model is configured yet, use `nanobot webui` and **Settings → Models** first.

## Guides

Start at the [documentation index](docs/README.md).

| You want to… | Read |
|---|---|
| Install and get one reply | [Install and Quick Start](docs/start/quick-start.md) |
| Learn the browser workbench | [WebUI](docs/use/webui.md) |
| Connect a chat app | [Chat Apps](docs/use/chat-apps.md) |
| Choose a model | [Providers and Models](docs/configure/providers.md) and the [Provider Cookbook](docs/configure/provider-cookbook.md) |
| Change config, MCP, or web tools | [Configuration](docs/configure/configuration.md) |
| Schedule work | [Automations](docs/use/automations.md) |
| Understand memory | [Memory](docs/use/memory.md) |
| Run the gateway under Docker or a Linux service | [Deployment](docs/operate/deployment.md) |
| Read the runtime map | [Architecture](docs/extend/architecture.md) |
| Fix a failure | [Troubleshooting](docs/start/troubleshooting.md) |

## Services

Positronic Bean Labs can adapt Percival for a specific operation. That work is optional and scoped per project:

- connect Percival to systems a team already uses
- install and configure it in an environment the company chooses
- build automations for a particular routine

Write to `positronicbeanlabs@gmail.com`. The company site, `labs.positronicbean.com`, is under development and is not an operational endpoint. Percival itself is designed for individual use. It is not a native multi-user collaboration platform.

## Security and contributing

Report a vulnerability in this tree by email to `bill.kopp.dev@gmail.com`. The process and the operating rules are in [SECURITY.md](SECURITY.md).

Bill Kopp is the owner and the sole decision-maker for Percival. Development on this tree follows [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md), and the [upstream intake runbook](RUNBOOK-sync-upstream.md). Percival work stays here. A change goes to HKUDS/nanobot only when it is a separable, generic fix and the operator has approved that disclosure.
