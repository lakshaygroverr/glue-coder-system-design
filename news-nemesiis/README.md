# News: NemesIIS (CVE-2026-142748), Dec 2026

Two read-only / local demos from the Glue Coder reels.

**Part 1: is this machine exposed?** (Windows, no admin, changes nothing)
```
powershell -ExecutionPolicy Bypass -File check.ps1
```
Checks: is IIS (W3SVC) installed, .NET Framework version, updates installed since the Dec 8 2026 fix.

**Part 2: why patching alone isn't enough** (Python 3, standard library, local only)
```
python keys.py
```
A tiny site signs login cookies with a key (the same idea as an ASP.NET machine key). A stolen key forges an admin cookie that works before AND after the "patch", and is rejected only after the key is rotated. Our output: MEASURED-keys.txt.

If you run IIS: install the Dec 8 .NET Framework update AND the Dec 10 Windows update, restart, then generate new machine keys on exposed servers.
Sources: Microsoft Security blog (Dec 11 2026), CISA alert (Dec 10 2026), Sophos advisory sophos-sa-20261210-nemesiis.
**Only run checks on machines you own or manage.**
