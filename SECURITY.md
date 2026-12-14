# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| main    | :white_check_mark: |

Older releases are not actively maintained. Please use the latest version from
`main`.

## Reporting a Vulnerability

Tool-X installs and executes third-party tooling (via git clone, curl, and
system package managers) and may run with elevated privileges. Because of this,
treat the tool catalog (`core/data.json`) as trusted supply-chain material.

If you discover a security issue (for example, command injection through
catalog data, an untrusted install source, or privilege-escalation risk),
**please do not open a public GitHub issue**.

Instead, contact the maintainers directly through GitHub's private
vulnerability reporting feature or by emailing the repository owner. Include:

- A clear description of the vulnerability
- Steps to reproduce (including which tool / catalog entry triggers it)
- The affected file(s) and line number(s)
- Suggested remediation, if you have one

We will acknowledge receipt within 7 business days and keep you informed of
our investigation and any fix timeline.

## Disclosure Policy

Once a report is validated, we will:

1. Prepare a fix in a private branch.
2. Disclose the issue publicly only after the fix is released.
3. Credit the reporter (unless they wish to remain anonymous).

## Safe Use

Use this tool at your own risk. The maintainers are not responsible for how
the installed tools are used or for any harm resulting from their use. Only
install tools you intend to use, and only on systems you own or are
authorized to test.
