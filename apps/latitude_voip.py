#!/usr/bin/env python3
"""Launches the real Goobert VOIP service in a dedicated browser window."""
import shutil, subprocess, sys, os
URL="https://goobert-voip-9.vercel.app/"
# Firefox handles HTTPS microphone/camera permission prompts. No fake backend is bundled.
for browser in ("firefox-esr", "firefox", "chromium", "google-chrome"):
    path=shutil.which(browser)
    if path:
        args=[path]
        if browser in ("chromium", "google-chrome"):
            args += ["--app="+URL, "--class=GoobertVOIP"]
        else:
            args += ["--new-window", URL]
        os.execv(path,args)
os.execvp("xdg-open",["xdg-open",URL])
