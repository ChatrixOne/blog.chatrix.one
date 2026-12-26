---
title:       "SSH-Audit - Security Checking Tool"
date:        2024-01-23
lastmod:     2026-12-24
description: "A poorly configured SSH server is a sure recipe for an upcoming disaster. How to use SSH-Audit to improve security."
tags:        ["security", "linux", "tools", "ssh"]
image:       "/images/posts/ssh_audit/card.jpg"
---

## Introduction

In times of continuously growing cybercrime, ensuring server security is of paramount importance. One critical aspect of protecting systems is managing and securing remote access, and **SSH** (**Secure Shell**) is a widely used protocol for this purpose. To improve the security of your SSH configurations, there is an invaluable tool called **SSH-Audit**. In this article we look at its capabilities, features, and how to use it to strengthen the security of SSH remote connections.

## Understanding SSH and its importance

**SSH** is a cryptographic network protocol that facilitates secure communication between two systems over an insecure network. It is widely used for remote access and command execution, providing a secure alternative to traditional vulnerable protocols such as **Telnet**. SSH security lies in encrypting data transmitted between the client and server, along with robust authentication mechanisms.

Despite its secure design, misconfigured SSH settings can lead to vulnerabilities that malicious actors can exploit. This is where **SSH-Audit** proves invaluable.

## What is SSH-Audit?

**SSH-Audit** is an open source tool designed to audit SSH server configurations. It connects to the server from the outside, just like an SSH client, looks at the algorithms the server offers and identifies potential security issues or misconfigurations that could compromise system security. Written in **Python**, SSH-Audit is straightforward to use, providing a quick and effective way to assess the security state of your SSH servers.

## Key features

### Cipher and key exchange analysis

SSH-Audit checks the supported ciphers and key exchange algorithms of the SSH server, gives insight into the security levels of these algorithms, and suggests more secure alternatives if needed.

### Vulnerability detection

The tool can identify vulnerabilities and weaknesses in the SSH server configuration, checking for the presence of weak algorithms or deprecated settings.

### Configuration recommendations

SSH-Audit offers practical recommendations for improving the SSH server configuration, including guidance on which ciphers, key exchange algorithms, and other settings to use for enhanced security.

## How to use SSH-Audit

Using SSH-Audit is straightforward. Simply install it and run it against the SSH server you want to analyse.

### Installation

On Debian and Ubuntu it is in the standard repositories:

```bash
sudo apt install ssh-audit
```

For the newest version, use `pipx`. A plain `pip3 install` is refused on newer systems, because it could break the Python packages of the system.

```bash
pipx install ssh-audit
```

As a **Snap** package:

```bash
snap install ssh-audit
```

Or directly from GitHub:

```bash
git clone https://github.com/jtesta/ssh-audit.git
cd ssh-audit
python3 ssh-audit.py example.com
```

### Running it

```bash
ssh-audit example.com
```

If the server listens on another port, add it with `-p`, for example `ssh-audit -p 2222 example.com`. All options are listed by `ssh-audit --help`.

> Replace `example.com` with the host name or **IP** address of your own server. Test only servers that you own or are allowed to test.

### Reading the result

Every algorithm is marked as `[info]`, `[warn]` or `[fail]`. At the end there is a list of recommendations:

```text
# algorithm recommendations (for OpenSSH 8.9)
(rec) -ecdh-sha2-nistp256                   -- kex algorithm to remove
(rec) -ecdsa-sha2-nistp256                  -- key algorithm to remove
(rec) -hmac-sha1                            -- mac algorithm to remove
```

Before you change the configuration of a remote server, keep your current **SSH** session open and test the new settings with a second one. If something goes wrong, you can still undo it from the first.

The ready-made [hardening guides](https://www.ssh-audit.com/hardening_guides.html) show the exact settings for the common distributions.

### Online version

If you prefer not to install anything, use the online version at: [ssh-audit.com](https://www.ssh-audit.com/)

## Links

- [SSH-Audit GitHub](https://github.com/jtesta/ssh-audit)
- [Online SSH-Audit](https://www.ssh-audit.com/)
