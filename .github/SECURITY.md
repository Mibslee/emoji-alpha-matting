# 🔒 Security Policy

## Supported Versions

We release security updates for the following versions of `emoji-alpha-matting`:

| Version | Supported          |
|---------|--------------------|
| 1.0.x   | ✅ Active support  |
| < 1.0   | ❌ End-of-life     |

## 🚨 Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report them via one of the following channels:

### Preferred: GitHub Security Advisories (Private)

1. Go to https://github.com/Mibslee/emoji-alpha-matting/security/advisories/new
2. Click **"New draft security advisory"**
3. Fill in the affected version, description, and reproduction steps
4. Submit — only the maintainer (Shane) will see it

### Alternative: Email

Send an email to: **shanestudio_ai@163.com**

Subject prefix: `[SECURITY] emoji-alpha-matting`

Please include:
- Description of the vulnerability
- Steps to reproduce / proof-of-concept
- Affected version(s)
- Potential impact
- Your name / credit (optional, for the fix acknowledgment)

## ⏱️ Response Timeline

| Stage | Target Time |
|---|---|
| Initial acknowledgement | Within 3 business days |
| Triage and severity assessment | Within 7 business days |
| Patch development | Within 30 days for high/critical |
| Public disclosure | After patch is released (coordinated) |

## 🛡️ Severity Classification (CVSS v3.1)

| Severity | Response SLA | Examples |
|---|---|---|
| 🔴 Critical (9.0-10.0) | 24h | Remote code execution, model supply-chain attack |
| 🟠 High (7.0-8.9) | 7d | Arbitrary file read/write, model backdoor |
| 🟡 Medium (4.0-6.9) | 30d | Denial of service, model extraction attack |
| 🟢 Low (0.1-3.9) | 90d | Information disclosure, low-impact bugs |

## 🏆 Recognition

We follow a **coordinated disclosure** model. Reporters will be:
- Credited in the security advisory (unless anonymity is requested)
- Listed in our [Security Hall of Fame](#security-hall-of-fame) in CHANGELOG
- Eligible for a bounty in the future (not currently funded)

## 🔐 Security Hall of Fame

<!-- Reporters who helped us improve security, in chronological order. -->

_No vulnerabilities reported yet._

## 📋 Known Security Considerations

### Model Supply-Chain

This project downloads pre-trained model weights from:
- **BiRefNet**: [HuggingFace `ZhengPeng7/BiRefNet`](https://huggingface.co/ZhengPeng7/BiRefNet) — MIT licensed
- **rembg**: [PyPI `rembg`](https://pypi.org/project/rembg/) — MIT licensed

These are **trusted upstream sources**, but we recommend:
- Pinning model versions in production via `revision=` parameter
- Running in a sandboxed environment (e.g., Docker, modal.com) when processing untrusted images
- Reviewing model integrity via HuggingFace's SHA256 hashes before deployment

### Untrusted Input Images

When processing images from untrusted sources:
- ⚠️ **Image parsing vulnerabilities** (libpng, libwebp CVEs) can affect PIL/Pillow
- Pin Pillow to a patched version: `pip install "Pillow>=10.3.0"`
- Consider running in a sandboxed container
- Avoid `--allow-remote-urls` (currently not supported, but flagged for future)

### Local File I/O

The CLI reads from and writes to your local filesystem. To prevent unintended file access:
- ✅ Always pass explicit absolute paths
- ⚠️ Don't run with `sudo` or elevated privileges
- ⚠️ Don't `cd` into untrusted directories before running

## 📚 Additional Resources

- [GitHub Security Lab](https://securitylab.github.com/)
- [OWASP Top 10](https://owasp.org/Top10/)
- [Python Security Best Practices](https://python.readthedocs.io/en/stable/library/security.html)

---

**Thank you for helping keep emoji-alpha-matting and its users safe!** 🛡️
