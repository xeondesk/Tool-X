import os
import sys
import subprocess

import requests


class sys:
  pac=None
  sys=None
  home=os.getenv("HOME")
  bin=None
  sudo=None
  conf_dir=None
  def __init__(self):

    # checking for system root access
    if os.path.exists("/usr/lib/sudo"):
      self.sudo="sudo"
    elif os.path.exists("/lib/sudo"):
      self.sudo="sudo"
    elif os.path.exists("/usr/bin/sudo"):
      self.sudo="sudo"
    elif os.path.exists("/bin/sudo"):
      self.sudo="sudo"
    elif os.path.exists("/usr/sbin/sudo"):
      self.sudo="sudo"
    elif os.path.exists("/sbin/sudo"):
      self.sudo="sudo"

    # checking for configuration dir
    if os.path.exists("/usr/etc"):
      self.conf_dir="/usr/etc"
    elif os.path.exists("/data/data/com.termux/files/usr/etc"):
      self.conf_dir="/data/data/com.termux/files/usr/etc"
    elif os.path.exists("/etc"):
      self.conf_dir="/etc"

    # checking for system bin dir and system package manager
    if os.path.exists("/usr/bin/yum"):
      self.sys="linux"
      self.bin="/usr/bin"
      self.pac="yum"
    elif os.path.exists("/bin/yum"):
      self.sys="linux"
      self.bin="/bin"
      self.pac="yum"
    elif os.path.exists("/usr/sbin/yum"):
      self.sys="linux"
      self.bin="/usr/sbin"
      self.pac="yum"
    elif os.path.exists("/sbin/yum"):
      self.sys="linux"
      self.bin="/sbin"
      self.pac="yum"
    elif os.path.exists("/usr/bin/apt"):
      self.sys="linux"
      self.bin="/usr/bin"
      self.pac="apt-get"
    elif os.path.exists("/bin/apt"):
      self.sys="linux"
      self.bin="/bin"
      self.pac="apt-get"
    elif os.path.exists("/usr/sbin/apt"):
      self.sys="linux"
      self.bin="/usr/sbin"
      self.pac="apt-get"
    elif os.path.exists("/sbin/apt"):
      self.sys="linux"
      self.bin="/sbin"
      self.pac="apt-get"
    elif os.path.exists("/data/data/com.termux/files/usr/bin/pkg"):
      self.sys="linux"
      self.bin="/data/data/com.termux/files/usr/bin"
      self.pac="pkg"
    elif os.path.exists("/usr/local/bin/brew"):
      self.sys="linux"
      self.bin="/usr/local/bin"
      self.pac="brew"
      self.sudo=None
    elif os.path.exists("/usr/bin/apk"):
      self.sys="linux"
      self.bin="/usr/bin"
      self.pac="apk"
    elif os.path.exists("/bin/apk"):
      self.sys="linux"
      self.bin="/bin"
      self.pac="apk"
    elif os.path.exists("/usr/sbin/apk"):
      self.sys="linux"
      self.bin="/usr/sbin"
      self.pac="apk"
    elif os.path.exists("/sbin/apk"):
      self.sys="linux"
      self.bin="/sbin"
      self.pac="apk"

  def run(self, args, use_sudo=True, cwd=None, shell=False):
    """Run a command without a shell (subprocess). Prepends sudo when available."""
    cmd = list(args)
    if use_sudo and self.sudo and not shell:
      cmd = [self.sudo] + cmd
    return subprocess.run(cmd, check=False, cwd=cwd, shell=shell)

  def origin_url(self):
    """Return the git remote 'origin' URL, or None if not available."""
    try:
      r = subprocess.run(["git", "config", "--get", "remote.origin.url"],
                         capture_output=True, text=True, check=False)
      if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    except (FileNotFoundError, subprocess.SubprocessError):
      pass
    return None

  def connection(self, timeout=5):
    """Return True if a network connection is available."""
    try:
      r = requests.get("https://www.google.com", timeout=timeout)
      return r.ok
    except requests.RequestException:
      return False
