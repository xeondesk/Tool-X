import os
import sys
from time import sleep
from modules.logo import *
from modules.system import *

yellow="\033[1;33m"
blue="\033[1;34m"
nc="\033[00m"

class tool:
  @classmethod
  def install(self):
    while True:
      system=sys()
      os.system("clear")
      logo.ins_tnc()
      inp=input(f"{yellow}Do you want to install Tool-X [Y/n]> {nc}")
      if inp=="y" or inp=="Y":
        os.system("clear")
        logo.installing()
        if system.sudo is not None:
          #require root permission
          if os.path.exists(system.conf_dir+"/Tool-X"):
            pass
          else:
            system.run(["mkdir", system.conf_dir+"/Tool-X"])
          system.run(["cp", "-r", "modules", "core", "Tool-X.py", system.conf_dir+"/Tool-X"])
          system.run(["cp", "-r", "core/Tool-X", system.bin])
          system.run(["cp", "-r", "core/toolx", system.bin])
          system.run(["cp", "mcp_server.py", system.bin+"/toolx-mcp"])
          system.run(["chmod", "+x", system.bin+"/Tool-X"])
          system.run(["chmod", "+x", system.bin+"/toolx"])
          system.run(["chmod", "+x", system.bin+"/toolx-mcp"])
          system.run(["rm", "-rf", "Tool-X"], cwd="..")
          if os.path.exists(system.bin+"/Tool-X") and os.path.exists(system.conf_dir+"/Tool-X"):
            os.system("clear")
            logo.ins_sc()
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
            break
          else:
            os.system("clear")
            logo.not_ins()
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
            break
        else:
          if os.path.exists(system.conf_dir+"/Tool-X"):
            pass
          else:
            system.run(["mkdir", system.conf_dir+"/Tool-X"], use_sudo=False)
          system.run(["cp", "-r", "modules", "core", "Tool-X.py", system.conf_dir+"/Tool-X"], use_sudo=False)
          system.run(["cp", "-r", "core/Tool-X", system.bin], use_sudo=False)
          system.run(["cp", "-r", "core/toolx", system.bin], use_sudo=False)
          system.run(["cp", "mcp_server.py", system.bin+"/toolx-mcp"], use_sudo=False)
          system.run(["chmod", "+x", system.bin+"/Tool-X"], use_sudo=False)
          system.run(["chmod", "+x", system.bin+"/toolx"], use_sudo=False)
          system.run(["chmod", "+x", system.bin+"/toolx-mcp"], use_sudo=False)
          system.run(["rm", "-rf", "Tool-X"], cwd="..", use_sudo=False)
          if os.path.exists(system.bin+"/Tool-X") and os.path.exists(system.conf_dir+"/Tool-X"):
            os.system("clear")
            logo.ins_sc()
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
            break
          else:
            os.system("clear")
            logo.not_ins()
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
            break
      else:
        break

if __name__=="__main__":
  try:
    tool.install()
  except KeyboardInterrupt:
    os.system("clear")
    logo.exit()
