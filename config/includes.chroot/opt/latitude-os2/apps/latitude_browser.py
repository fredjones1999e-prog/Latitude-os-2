#!/usr/bin/env python3
"""Open the system browser with Latitude OS branding and defaults."""
import os, shutil
for browser in ("firefox-esr", "firefox", "chromium"):
    path=shutil.which(browser)
    if path:
        os.execv(path,[path,"--new-window","https://duckduckgo.com/"])
os.execvp("xdg-open",["xdg-open","https://duckduckgo.com/"])
