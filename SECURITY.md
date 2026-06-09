# Security policy

Only the latest release (1.2.x) gets security patches. If you're on an older version, update first.

## Reporting a vulnerability

**Don't open a public issue.** Report vulnerabilities privately.

1. Use [GitHub Security Advisories](https://github.com/LxveAce/headless-marauder-gui/security/advisories) (preferred), or
2. Email **lxveace@proton.me** with `[SECURITY] headless-marauder-gui` in the subject.

Include what you found, how to reproduce it, and which version you're running. I'll acknowledge it within a couple days and try to get a patch out within two weeks for anything serious.

## Scope

Bugs in this project's Python code — command injection, path traversal in logging/flashing, XSS or access issues in the web UI, unsafe data handling, that kind of thing.

Report Marauder firmware bugs [upstream](https://github.com/justcallmekoko/ESP32Marauder). This policy excludes third-party issues we cannot reasonably mitigate, social engineering, physical access to the ESP32 and attacks that already require code execution on the host.

## Web UI access

The browser UI binds to `127.0.0.1:5000` by default — localhost only, no auth. That's intentional. If you pass `--host 0.0.0.0` to expose it on your LAN, anyone on the network can control the board. That's a documented tradeoff, not a vulnerability. If you need LAN access with auth, stick a reverse proxy in front of it.

## Disclosure

I follow coordinated disclosure. Once a fix ships, the vulnerability gets documented in the release notes. I'd appreciate a heads-up before going public — ideally give me two weeks to patch.
