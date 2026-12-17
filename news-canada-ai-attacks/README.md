# News: AI cyber attacks in Canada (Dec 2026)

What an automated scan sees on a small site with one (well, three) common mistakes. Everything runs on your own machine (127.0.0.1). Fake shop, fake keys.

```
python demo.py            # standard library only, Python 3.8+
PAUSE=2 python demo.py    # holds each result on screen (used for the recording)
```

1. Starts a fake shop with 3 mistakes: a deployed `.env` file, a deployed `.git` folder, and debug errors that print a stack trace.
2. Asks it for 90 well-known paths, 20 at a time, and prints what leaks.
3. Starts the FIXED shop and runs the same scan: 0 leaks.

Our output: MEASURED.txt (recording: 90 requests in 58 ms, 3 leaks; fixed: 0).

**Only scan sites you own or have written permission to test.**

Background: Canadian Centre for Cyber Security, "Cyber threat actors increasingly use automated and AI-enabled tools in cyber attacks" (Nov 2026) and "Agentic artificial intelligence is accelerating cyber attacks" (Oct 2026), cyber.gc.ca.
