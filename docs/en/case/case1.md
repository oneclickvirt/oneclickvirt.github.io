---
outline: deep
---

# ECS

[![Build and Release](https://github.com/oneclickvirt/ecs/actions/workflows/build_binary.yaml/badge.svg)](https://github.com/oneclickvirt/ecs/actions/workflows/build_binary.yaml)

[![FOSSA Status](https://app.fossa.com/api/projects/git%2Bgithub.com%2Foneclickvirt%2Fecs.svg?type=shield)](https://app.fossa.com/projects/git%2Bgithub.com%2Foneclickvirt%2Fecs?ref=badge_shield)

[![Hits](https://hits.spiritlhl.net/goecs.svg?action=hit&title=Hits&title_bg=%23555555&count_bg=%230eecf8&edge_flat=false)](https://hits.spiritlhl.net) [![Downloads](https://ghdownload.spiritlhl.net/oneclickvirt/ecs?color=36c600)](https://github.com/oneclickvirt/ecs/releases)

ECS is the Go-based benchmark and diagnostics suite from the oneclickvirt project.

Repository: https://github.com/oneclickvirt/ecs

Issue tracker: https://github.com/oneclickvirt/ecs/issues

Shell edition: https://github.com/spiritLHLS/ecs/blob/main/README_EN.md

## Overview

- Collects system and network basics through [basics](https://github.com/oneclickvirt/basics) and [gostun](https://github.com/oneclickvirt/gostun)
- Runs CPU, memory, and disk tests through [cputest](https://github.com/oneclickvirt/cputest), [memorytest](https://github.com/oneclickvirt/memorytest), and [disktest](https://github.com/oneclickvirt/disktest)
- Checks media unlock status with [UnlockTests](https://github.com/oneclickvirt/UnlockTests)
- Queries IP quality and security details through [securityCheck](https://github.com/oneclickvirt/securityCheck)
- Tests mail ports with [portchecker](https://github.com/oneclickvirt/portchecker)
- Runs route and network tests through [backtrace](https://github.com/oneclickvirt/backtrace), [nt3](https://github.com/oneclickvirt/nt3), [speedtest](https://github.com/oneclickvirt/speedtest), and [pingtest](https://github.com/oneclickvirt/pingtest)
- `speedtest v0.0.25` pins `showwin/speedtest-go v1.8.2`; its user-configuration request uses a per-request cache-bypass query value so a shared CDN cannot return another client's configuration
- Supports root/admin environments, non-root/non-admin environments, and offline execution
- Supports online execution when local DNS is confirmed unavailable through a process-local DoH/DoT fallback; transient network failures preserve system DNS and no resolver files are rewritten

First-time users should read the upstream getting-started guide first:

https://github.com/oneclickvirt/ecs/blob/master/README_NEW_USER.md

## Online Without Local DNS

The default `-dns-mode=auto` preserves system DNS unless independent probes confirm that the local resolver is unavailable. A successful answer or NXDOMAIN proves system DNS responded; timeouts, SERVFAIL, packet loss, and transient network errors are inconclusive and do not switch resolvers.

After confirmed local DNS failure, ECS validates real TLS DNS queries through fixed addresses for its embedded public upstream catalog and selects the lowest-latency non-filtering DoH or DoT service. Fixed addresses bootstrap only the upstream endpoint; normal test hostnames still resolve dynamically through the selected service.

- `-dns-mode=auto`: default; automatically selects the fastest validated DoH or DoT endpoint only after confirmed local DNS failure.
- `-dns-mode=system`: system DNS only. The existing Android/Termux resolver-file repair remains limited to this mode.
- `-dns-mode=doh`: force built-in DoH.
- `-dns-mode=dot`: force built-in DoT.

The fallback is process-local and never edits `/etc/resolv.conf` or `/etc/hosts`. `-ut-dns` remains the streaming-unlock module's separate explicit DNS override and is never replaced; leave it empty for that module to inherit the process resolver. The endpoint catalog is embedded by `basics v0.0.34`: a candidate enters it only after fixed-address TLS and real DNS-message validation, never merely because it appears on a public list. Release-tag and scheduled CI runs refresh, validate, and synchronize the catalog.

Before the installer script is downloaded, program-local fallback is not available. On an online host without local DNS, use a DoH-capable curl build (for example curl 7.62+) to bootstrap the script:

```bash
export noninteractive=true && curl --doh-url https://cloudflare-dns.com/dns-query --resolve cloudflare-dns.com:443:1.1.1.1,1.0.0.1 -L https://raw.githubusercontent.com/oneclickvirt/ecs/master/goecs.sh -o goecs.sh && chmod +x goecs.sh && ./goecs.sh install && goecs
```

Once downloaded, `goecs.sh` and standalone `ipcheck.sh` still make each network request normally first. They use the embedded, fixed-address DoH bootstrap only when curl explicitly reports `Could not resolve host`; then they probe the catalog with real DNS messages and cache the lowest-latency usable upstream for that run. Timeouts, TLS/HTTP/CDN/proxy errors, packet loss, and similar transient failures are not treated as missing DNS and keep their original failure behavior.

## Supported Systems And Architectures

| Supported for Compilation | Tested on | Supported OS for Compilation | Tested OS |
|---------------------------|-----------|------------------------------|-----------|
| amd64                     | amd64     | Linux                        | Linux     |
| arm64                     | arm64     | Windows                      | Windows   |
| arm                       |           | macOS (Darwin)               | macOS     |
| 386                       |           | FreeBSD                      |           |
| mips, mipsle              |           | Android                      |           |
| mips64, mips64le          |           |                              |           |
| ppc64, ppc64le            |           |                              |           |
| s390x                     | s390x     |                              |           |
| riscv64                   |           |                              |           |

Systems still pending support:

| OS | Notes |
|----|-------|
| OpenBSD / NetBSD | Some official Golang libraries are still unsupported there, especially network-related ones. |

## Quick Start

The one-line installer below defaults to:

- no dependency installation
- no package manager update
- non-interactive mode

```bash
export noninteractive=true && curl -L https://raw.githubusercontent.com/oneclickvirt/ecs/master/goecs.sh -o goecs.sh && chmod +x goecs.sh && ./goecs.sh install && goecs
```

Short link:

```bash
export noninteractive=true && curl -L https://bash.spiritlhl.net/goecs -o goecs.sh && chmod +x goecs.sh && ./goecs.sh install && goecs
```

### Homebrew

Install on macOS or Linux (ARM64 or x86-64).

```bash
brew tap oneclickvirt/tap
brew trust --formula oneclickvirt/tap/goecs
brew install oneclickvirt/tap/goecs
goecs
```

On older Homebrew versions without `brew trust`, run `brew install oneclickvirt/tap/goecs` directly.
Upgrade with `brew update && brew upgrade oneclickvirt/tap/goecs`.

## Step-By-Step Usage

1. Download the installer script:

```bash
curl -L https://raw.githubusercontent.com/oneclickvirt/ecs/master/goecs.sh -o goecs.sh && chmod +x goecs.sh
```

2. Optionally install dependencies and prepare the environment:

```bash
./goecs.sh env
```

Non-interactive mode:

```bash
export noninteractive=true && ./goecs.sh env
```

3. Install the `goecs` binary:

```bash
./goecs.sh install
```

4. Upgrade `goecs`:

```bash
./goecs.sh upgrade
```

5. Uninstall `goecs`:

```bash
./goecs.sh uninstall
```

6. Show installer help:

```bash
./goecs.sh -h
```

7. Launch the menu directly:

```bash
goecs
```

## Common Runtime Flags

Use `goecs -h` to view the full parameter list. The most commonly used options are:

- `-menu=false`: run without the interactive menu
- `-l en` or `-l zh`: set the interface language
- `-cpu-method sysbench|geekbench|winsat`: choose the CPU test backend
- `-cpu-thread single|multi`: switch between single-core and multi-core CPU tests
- `-memory-method stream|sysbench|dd|winsat|auto`: choose the memory test method
- `-disk-method fio|dd|winsat`: choose the disk test method
- `-diskp /path/to/test`: choose the disk test path
- `-speed=false`, `-security=false`, `-ut=false`: disable individual modules when needed
- `-spnum 2`: set the number of speed test servers per carrier
- `-upload=false`: do not upload the share result
- `-dns-mode=auto|system|doh|dot`: select conservative automatic fallback, system DNS only, forced DoH, or forced DoT

## Windows

1. Download the release archive that contains the `.exe` binary: [Releases](https://github.com/oneclickvirt/ecs/releases)
2. Extract it, then run it as Administrator.

Notes:

- In virtual machines, running without Administrator privileges is often still acceptable because ECS will fall back to substitute test methods when native tools are unavailable.
- Avoid the builds labeled with `GUI` for now. The standard CI release archives are the stable choice.

## Docker

Docker image: https://hub.docker.com/r/spiritlhl/goecs

Make sure Docker is already installed before running the examples below.

Privileged mode with host networking:

```shell
docker run --rm --privileged --network host spiritlhl/goecs:latest -menu=false
```

Unprivileged mode without host networking:

```shell
docker run --rm spiritlhl/goecs:latest -menu=false
```

Docker-based runs are convenient, but hardware-related results and virtualization detection can be less accurate. Direct execution on the host remains the recommended approach.

CNB mirror image: https://cnb.cool/oneclickvirt/ecs/-/packages/docker/ecs

Make sure Docker is already installed before running the examples below.

Privileged mode with host networking:

```shell
docker run --rm --privileged --network host docker.cnb.cool/oneclickvirt/ecs:latest -menu=false
```

Unprivileged mode without host networking:

```shell
docker run --rm docker.cnb.cool/oneclickvirt/ecs:latest -menu=false
```

## DeepSeek Harness Plugin

```bash
dsh plugin --profile web add dsh-plugin-goecs
```

<details>
<summary>Expand to view installation and usage</summary>

The plugin supports DSH hosts on Linux, macOS and Windows. It requires DSH `>=0.2.2-rc.1 <0.3.0-0` and Node.js 22.6 or newer. The npm CLI also needs the Node.js version required by its DSH release. DSH `0.2.2-rc.5`, for example, requires Node.js 24.9 or newer.

- **Web**: Start with `dsh --profile web` after installation, or restart an existing Web profile. To update, run `dsh plugin --profile web add dsh-plugin-goecs@latest`. Check the installed version with `dsh plugin --profile web list dsh-plugin-goecs --depth 0`. If your registry still resolves an older version, replace `@latest` with the version shown on npm.
- **Desktop**: Open **Plugins → Add Plugin → Install third-party plugin**, enter `dsh-plugin-goecs`, then install and enable it. For a local install, run `npm pack dsh-plugin-goecs --ignore-scripts` and select the resulting `.tgz`. For a local Web install, pass the file path to `dsh plugin --profile web add`. Use Desktop's plugin list to update and follow any restart prompt.
- **CLI / CI**: Install in the profile you run, for example `dsh plugin --profile headless add dsh-plugin-goecs`. A host with the `tools` service exposes `goecs_info`, `goecs_run`, and `goecs_task`. Select proxy or direct routing explicitly in a headless run when a proxy is detected.

Open **GoECS** from the sidebar. Choose the local machine or an SSH host, then choose a test preset. The plugin finds an existing executable or a verified cached copy and downloads the matching architecture when needed. Verify the SSH host fingerprint on the first connection. If the remote host has no usable executable, the plugin can upload a verified copy over SSH. Advanced options are collapsed by default. Preset 2 runs concurrently.

Local tests request administrator permission by default. Disable this in the plugin settings or choose to run under the current account when prompted. If a proxy is detected, choose proxy or direct routing. Native TCP, ICMP and route probes follow the system routing table.

The terminal streams progress during the test. Report views become available after the test finishes or stops. Public upload and share links are enabled by default and can be disabled in the test options. With a share link, the default view is Pastebin Mode 2, and copying it includes interpretation, comparisons and rankings. Without a link, the default is Mode 1 (TXT). Markdown and JSON are available from the view selector. Switching DSH pages preserves the current task and its displayed output. The History page keeps reports in the plugin's data directory and supports remarks, share links, and single or batch deletion.

[Published plugin](https://www.npmjs.com/package/dsh-plugin-goecs)

</details>

## Build From Source

1. Clone the public branch:

```bash
git clone -b public https://github.com/oneclickvirt/ecs.git
cd ecs
```

2. Install Go 1.25.4 or newer.

3. Build the binary:

```bash
go build -o goecs
```

4. Run a non-interactive English test:

```bash
./goecs -menu=false
```

Supported compile targets:

- `GOOS`: `linux`, `windows`, `darwin`, `freebsd`, `openbsd`
- `GOARCH`: `amd64`, `arm`, `arm64`, `386`, `mips`, `mipsle`, `s390x`, `riscv64`

Cross-compile examples:

```bash
GOOS=windows GOARCH=amd64 go build -o goecs.exe
GOOS=darwin GOARCH=amd64 go build -o goecs_darwin
```

## FAQ

#### Why does ECS use sysbench by default instead of geekbench?

`sysbench` is lighter, more stable across environments, and easier to compare historically. `geekbench` is still supported, but it requires a heavier online environment and its scores vary more across major versions.

#### Why was the project rewritten in Golang instead of Rust?

Most upstream tooling and surrounding ecosystem components are already maintained in Golang, so it is the more practical choice for this project.

#### Why not continue with the Shell edition only?

Prebuilt binaries are much easier to run across inconsistent environments. That reduces environment-specific failures and makes the tool easier to distribute.

#### Are there explanations for every individual test item?

Yes. Each test module has its own upstream repository. Follow the component links in the overview section for implementation details and project-specific notes.

#### How do I stop a running test?

Press `Ctrl+C`. ECS will still keep the already collected results in the current directory and retain the generated share link information.

#### How can I use ECS in a non-root environment?

Try the manual installation flow first. If dependency installation is not possible, download the matching release archive, extract it, and run the binary directly. Docker is another fallback when it is available.

## Notes

- The upstream repository remains the source of truth for the latest release assets and low-level usage details: https://github.com/oneclickvirt/ecs
- The shell implementation remains available separately: https://github.com/spiritLHLS/ecs
