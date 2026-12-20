#!/usr/bin/env python3
"""Latitude Terminal launcher — XFCE Terminal with a themed Zsh session."""
import os, shutil
terminal=shutil.which("xfce4-terminal")
if not terminal:
    raise SystemExit("XFCE Terminal is not installed.")
args=[terminal,"--title=LATITUDE TERMINAL","--color-bg=#0b0d15","--color-fg=#e8edff"]
zsh=shutil.which("zsh")
if zsh:
    args += ["--command=zsh"]
os.execv(terminal,args)
