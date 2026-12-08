# ZeroTrustKit (ZTK)

<p align="center">
  <img src="assets/logo.png" alt="ZeroTrustKit Logo" width="200">
</p>

<h3 align="center">
DevSecOps Bootstrap Platform for Ubuntu and macOS
</h3>

<p align="center">
One command. Complete DevSecOps workstation.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.2.5-green.svg">
  <img src="https://img.shields.io/badge/platform-Ubuntu%20%7C%20macOS-orange.svg">
  <img src="https://img.shields.io/badge/arch-amd64%20%7C%20arm64-informational.svg">
  <img src="https://img.shields.io/badge/package-APT%20%7C%20Homebrew-informational.svg">
  <img src="https://img.shields.io/badge/license-MIT-green.svg">
  <img src="https://img.shields.io/badge/status-active-success.svg">
</p>

---

## Overview

ZeroTrustKit (ZTK) is a cross-platform DevSecOps bootstrap platform for quickly preparing Ubuntu and macOS workstations for modern cloud, infrastructure, security, container, Kubernetes, and automation workflows.

ZTK provides an interactive terminal interface that lets engineers install or update commonly used DevOps and DevSecOps tools from one place. It automatically detects the operating system and architecture, then selects the appropriate installation backend:

- **Ubuntu/Linux:** APT using existing administrator-configured repositories
- **macOS:** Homebrew
- **Linux architectures:** AMD64/x86_64 and ARM64/aarch64
- **macOS architectures:** Intel and Apple Silicon

> **macOS note:** Homebrew is the supported installation path for ZTK on macOS. ZTK uses Bash features newer than the Bash version bundled with macOS, so the Homebrew formula declares a compatible Bash dependency.

## Architecture

```mermaid
graph TD
    A[User Executes ztk] --> B{Detect Platform}
    B -->|Linux| C{Detect Architecture}
    B -->|macOS| D[Homebrew]

    C -->|AMD64| E[APT (AMD64)]
    C -->|ARM64| F[APT (ARM64)]

    D --> G{Choose Mode}
    E --> G
    F --> G

    G -->|Interactive| H[Queue System]
    G -->|CLI Flags| I[Direct Installation]

    H --> J[Select Tools]
    J --> K[Build Installation Queue]
    K --> L[Execute Queue]

    I --> M[Install Single Tool]

    L --> N[Tool Detection]
    M --> N

    N --> O{Already Installed?}
    O -->|Yes| P[Update Tool]
    O -->|No| Q[Install Tool]

    P --> R[Ready for DevSecOps Work]
    Q --> R
```

## Features

### Interactive Installation Queue

- Select multiple tools before execution
- Queue-based installation and updates
- Detect existing installations
- Update supported tools to newer versions
- Platform-aware APT/Homebrew backend
- AMD64 and ARM64 Linux architecture detection
- Green terminal theme with built-in shield, shell prompt and lock ASCII banner
- Base-package inventory with installed counts and missing package names
- Quiet installation progress by default; full output with `--verbose`
- Failed operations retain a private diagnostic log and remain selected for retry
- Direct single-tool installation through CLI flags

### Included Tools

| Category | Tools |
| --- | --- |
| Infrastructure as Code | Terraform |
| Cloud | AWS CLI, Google Cloud CLI, Azure CLI |
| Containers | Docker, Docker Compose, Lazydocker |
| Kubernetes | kubectl, Helm, Minikube |
| Security | Snyk, Trivy |
| Automation | Ansible |
| Networking | Nmap |
| Development | Git, Python |
| Utilities | curl, wget, jq, tmux, zsh, htop, tree |

---

# Installation

## macOS — Homebrew (Recommended)

Install ZeroTrustKit directly from the official tap:

```bash
brew install Daxxtropezz/tap/ztk
```

Homebrew can install a fully qualified formula directly from a tap, so manually tapping the repository first is optional.

Then launch ZTK:

```bash
ztk
```

Alternatively, add the tap first:

```bash
brew tap Daxxtropezz/tap
brew install Daxxtropezz/tap/ztk
```

### macOS Requirements

- Homebrew
- Intel or Apple Silicon Mac

The Homebrew formula installs a compatible Bash version required by ZTK.

> Docker installation on macOS uses Docker Desktop through Homebrew Cask.

---

## Ubuntu — Launchpad PPA (Recommended)

Add the official PPA and install ZTK:

```bash
sudo add-apt-repository ppa:daxxtropezz/ztk
sudo apt update
sudo apt install ztk
```

### Supported Ubuntu Releases

| Ubuntu Release | Codename |
| --- | --- |
| 24.04 | noble |
| 22.04 | jammy |
| 25.10 | resolute |

### Supported Linux Architectures

ZTK v1.2.5 detects the host architecture and delegates package architecture selection to the package manager:

| Architecture | Common Names | ZTK Support |
| --- | --- | :---: |
| AMD64 | `x86_64`, `amd64` | ✓ |
| ARM64 | `arm64`, `aarch64` | ✓ |

APT and Homebrew select compatible packages for the host architecture. Some tools do not have packages in default APT repositories; install them using verified vendor instructions if a suitable repository is unavailable.

> Individual third-party tools are still subject to the architectures and Linux distributions supported by their upstream vendors.

### Azure CLI on Ubuntu

Azure CLI is available as the `azure_cli` ZTK tool.

```bash
ztk --install azure_cli
```

ZTK uses the existing APT package source for Azure CLI. Configure the official Microsoft repository and verify its signing key separately before installing.

> Microsoft currently documents Ubuntu 22.04 (`jammy`) and Ubuntu 24.04 (`noble`) as tested Ubuntu releases for Azure CLI packages. On another Ubuntu codename, ZTK displays a warning and uses the existing configured APT source only, if available.

---

## Ubuntu — Manual APT Repository

Add the repository manually if you do not want to use `add-apt-repository`.

Replace `YOUR_UBUNTU_VERSION_HERE` with a supported PPA codename such as `noble`, `jammy`, or `resolute`:

```text
deb https://ppa.launchpadcontent.net/daxxtropezz/ztk/ubuntu YOUR_UBUNTU_VERSION_HERE main
deb-src https://ppa.launchpadcontent.net/daxxtropezz/ztk/ubuntu YOUR_UBUNTU_VERSION_HERE main
```

Update package metadata and install:

```bash
sudo apt update
sudo apt install ztk
```

---

## Clone Repository

### Ubuntu/Linux

Clone the project directly:

```bash
git clone https://github.com/Daxxtropezz/ZeroTrustKit.git
cd ZeroTrustKit
chmod +x ztk
./ztk
```

### macOS

For macOS, the recommended and supported installation method is Homebrew:

```bash
brew install Daxxtropezz/tap/ztk
```

A stock macOS installation includes an older system Bash that does not support all Bash features used by ZTK. Avoid running the repository script directly with `/bin/bash` unless you have already installed and selected a modern Bash version.

---

# Usage

## Interactive Mode

Launch ZTK:

```bash
ztk
```

Controls:

```text
[1-17]  Select/Deselect Tool
[0]     Execute Queue
[C]     Clear Queue
[R]     Refresh
[Q]     Quit
```

---

## Install an Individual Tool

Install Terraform:

```bash
ztk --install terraform
```

Install Docker:

```bash
ztk --install docker
```

Install Trivy:

```bash
ztk --install trivy
```

Install Azure CLI:

```bash
ztk --install azure_cli
```

---

## List Available Tools

```bash
ztk --list
```

---

## Check Installation Status

```bash
ztk --status
```

The Base Packages entry now reflects the actual package-manager inventory:

- Ubuntu, Debian-based Linux and Ubuntu WSL: checks installed APT packages using `dpkg-query` (14 packages).
- macOS: checks installed Homebrew formulae (9 packages); system-provided commands do not count as Homebrew formulae.
- A partial installation lists each missing package; an unavailable package manager is reported as unknown.
- Base packages can still be selected to install missing dependencies or update installed packages.

Run from Bash or Zsh as `ztk` (or `bash ./ztk` for a source checkout). Use modern Bash 4+ on macOS. WSL runs the Linux backend; native Windows Git Bash and non-APT Linux distributions are not supported installation targets.

## Installation output

By default, ZTK shows compact progress and a final success/failure status. Detailed installer output is captured privately and removed on success. Failed operations retain a temporary log (owner-only permissions) and display its path and last 15 lines. Authentication still uses sudo when required; no password is stored or bypassed. Quiet mode does not accept installer input from stdin. If a package or vendor installer needs interactive input, rerun with verbose mode:

```bash
ztk --verbose
ztk --verbose --install azure_cli
```

`NO_COLOR=1 ztk` disables theme colors. Homebrew must already be installed on macOS (see https://brew.sh/).

---

## Help

```bash
ztk --help
```

---

# Supported Tools

| Tool | Purpose | Ubuntu AMD64 | Ubuntu ARM64 | macOS |
| --- | --- | :---: | :---: | :---: |
| Git | Version Control | ✓ | ✓ | ✓ |
| Terraform | Infrastructure as Code | ✓ | ✓ | ✓ |
| AWS CLI | AWS Management | ✓ | ✓ | ✓ |
| Docker | Container Platform | ✓ | ✓ | ✓ |
| Docker Compose | Multi-container Applications | ✓ | ✓ | ✓ |
| Lazydocker | Docker TUI | ✓ | ✓ | ✓ |
| Ansible | Automation | ✓ | ✓ | ✓ |
| Snyk | Security Scanning | ✓ | ✓ | ✓ |
| Trivy | Vulnerability Scanning | ✓ | ✓ | ✓ |
| Google Cloud CLI | GCP Management | ✓ | ✓ | ✓ |
| Azure CLI | Microsoft Azure Management | ✓* | ✓* | ✓ |
| kubectl | Kubernetes CLI | ✓ | ✓ | ✓ |
| Helm | Kubernetes Package Manager | ✓ | ✓ | ✓ |
| Minikube | Local Kubernetes Cluster | ✓ | ✓ | ✓ |
| Nmap | Network Discovery | ✓ | ✓ | ✓ |
| Python | Development Environment | ✓ | ✓ | ✓ |

\* Azure CLI installation on Ubuntu depends on Microsoft's package support for the detected Ubuntu release. ZTK warns when the detected Ubuntu codename is outside the releases currently documented as tested by Microsoft.

---

# Platform and Architecture Behavior

ZTK automatically detects the host operating system using `uname -s` and the architecture using `uname -m`.

```text
Linux / x86_64  -> APT (AMD64)
Linux / aarch64 -> APT (ARM64)
macOS / Intel   -> Homebrew
macOS / ARM64   -> Homebrew
```

On macOS, ZTK uses Homebrew formulae and casks where appropriate. On Ubuntu, it uses existing APT repositories only.

ZTK delegates architecture selection to the package manager. It does not download standalone binaries or execute remote installation scripts.

---

# Preview

The screenshots below show an earlier CLI appearance. The v1.2.5 banner is built in and does not require Figlet or Lolcat.

<img src="assets/ss1.png" alt="Screenshot 1" width="400">
<img src="assets/ss2.png" alt="Screenshot 2" width="400">

---

# Roadmap

Future planned improvements include:

- More DevSecOps and cloud-native tooling
- Improved installation result and error reporting
- Platform-specific health checks
- Expanded Linux distribution support
- Automated release and package validation

<!--
Potential tools:
- OpenTofu
- Podman
- Falco
- kube-bench
- kube-hunter
- Checkov
- Terrascan
- OWASP ZAP
- Burp Suite Community
- Semgrep
- GitHub CLI
- GitLab CLI
- ArgoCD CLI
- FluxCD
- Vault CLI
- Tailscale
-->

---

# Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Push the branch.
5. Open a Pull Request.

---

# Security

Run ZTK as a normal user. It requests sudo for APT operations only and does not add users to the Docker group. Linux installations rely on administrator-configured APT repositories; ZTK does not import repository keys or add repositories automatically. If a package is unavailable (for example AWS CLI v2, Snyk, Lazydocker or Minikube on some distributions), use the vendor's verified installation instructions or configure a trusted signed repository first. Existing APT sources, local trust settings and Homebrew taps must still be reviewed by the administrator. APT authentication is explicitly required, but administrator overrides such as `trusted=yes` can undermine it. No guarantee is made that third-party packages are vulnerability-free.

If you discover a security issue, please open a private security report through GitHub Security Advisories rather than a public issue.

---

# Author

Daxxtropezz

---

# License

This project is licensed under the [MIT License](LICENSE).
