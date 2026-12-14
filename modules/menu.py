import os
import json
from time import sleep
from .logo import *
from .system import *

red="\033[1;31m"
green="\033[1;32m"
yellow="\033[1;33m"
blue="\033[1;34m"
violet="\033[1;37m"
nc="\033[00m"

class main:
  def install_tools(self):
    while True:
      tool=tools()
      num=1
      total=len(tool.names)
      os.system("clear")
      logo.install_tools()
      print(f"\007")
      for tool_name in tool.names:
        print (f" {green}[ {violet}{num} {green}] {yellow}Install {green}{tool_name}{nc}")
        num+=1
      print(f"")
      logo.back()
      cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
      if cmd=="00" or cmd=="back":
        self.menu()
        break
      else:
        try:
          if int(cmd)>=1 and int(cmd)<=int(total):
            os.system("clear")
            logo.installing()
            print(f"{green}Installing ....{nc}")
            tool.install(tool.names[int(cmd)-1])
          else:
            print(f"\007{red}Sorry,{violet} '{cmd}' {blue}: {red}invalid input !!{nc}")
            sleep(1)
        except ValueError:
          print(f"\007{red}Sorry,{violet} '{cmd}' {blue}: {red}invalid input !!{nc}")
          sleep(1)

  def category(self):
    while True:
      tool=tools()
      total=len(tool.category)
      num=1
      os.system("clear")
      logo.tool_header()
      print(f"")
      for cat in tool.category:
        print (f"  {green}[ {violet}{num} {green}] {yellow}{tool.category_data[cat]}{nc}")
        num+=1
      print(f"")
      logo.back()
      cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
      if cmd=="00" or cmd=="back":
        self.menu()
        break
      else:
        try:
          if int(cmd) in range(1,int(total)+1):
            while True:
              print(int(cmd)-1)
              print(tool.category[int(cmd)-1])
              cnt=1
              os.system("clear")
              logo.tool_header()
              print(f"")
              tmp_cat_tool=[]
              for i in tool.names:
                if tool.category[int(cmd)-1] in tool.data[i]["category"]:
                  tmp_cat_tool.append(tool.data[i]['name'])
                  print(f" {green}[ {violet}{cnt} {green}] {yellow}Install {green}{tool.data[i]['name']}{nc}")
                  cnt+=1
              print(f"")
              logo.back()
              tcmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
              if tcmd=="00" or tcmd=="back":
                break
              else:
                try:
                  cat_total=len(tmp_cat_tool)
                  if int(tcmd) in range(1,int(cat_total)+1):
                    os.system("clear")
                    logo.installing()
                    print(f"{green}Installing ....{nc}")
                    tool.install(tmp_cat_tool[int(tcmd)-1])
                  else:
                    print(f"\007{red}Sorry,{violet} '{tcmd}' {blue}: {red}invalid input !!{nc}")
                    sleep(1)
                except ValueError:
                  print(f"\007{red}Sorry,{violet} '{tcmd}' {blue}: {red}invalid input !!{nc}")
                  sleep(1)
          else:
            print(f"\007{red}Sorry,{violet} '{cmd}' {blue}: {red}invalid input !!{nc}")
            sleep(1)
        except ValueError:
          print(f"\007{red}Sorry,{violet} '{cmd}' {blue}: {red}invalid input !!{nc}")
          sleep(1)

  def update(self):
    while True:
      os.system("clear")
      logo.update()
      cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
      if cmd=="1":
        system=sys()
        if system.connection():
          repo_url = system.origin_url() or "https://github.com/threatcode/Tool-X.git"
          os.system("clear")
          logo.updating()
          if system.sudo != None:
            if os.path.exists(system.home+"/Tool-X"):
              pass
            else:
              system.run(["git", "clone", repo_url, system.home+"/Tool-X"])
            if os.path.exists(system.home+"/Tool-X/install.aex"):
              system.run(["sh", "install.aex"], cwd=system.home+"/Tool-X")
              if os.path.exists(system.bin+"/Tool-X") and os.path.exists(system.conf_dir+"/Tool-X"):
                os.system("clear")
                logo.updated()
                cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
              else:
                os.system("clear")
                logo.update_error()
                cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
            else:
              os.system("clear")
              logo.update_error()
              cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
          else:
            if os.path.exists(system.home+"/Tool-X"):
              pass
            else:
              system.run(["git", "clone", repo_url, system.home+"/Tool-X"], use_sudo=False)
            if os.path.exists(system.home+"/Tool-X/install.aex"):
              system.run(["sh", "install.aex"], cwd=system.home+"/Tool-X", use_sudo=False)
              if os.path.exists(system.bin+"/Tool-X") and os.path.exists(system.conf_dir+"/Tool-X"):
                os.system("clear")
                logo.updated()
                cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
              else:
                os.system("clear")
                logo.update_error()
                cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
            else:
              os.system("clear")
              logo.update_error()
              cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
        else:
          os.system("clear")
          logo.nonet()
          tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
      elif cmd=="0" or cmd=="back":
        self.menu()
        break
      else:
        print(f"\007{red}Sorry,{violet} '{cmd}' {blue}: {red}invalid input !!{nc}")
        sleep(1)

  def about(self):
    while True:
      tool=tools()
      total=len(tool.names)
      os.system("clear")
      logo.about(total)
      cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
      self.menu()
      break

  def menu(self):
    while True:
      tool=tools()
      total=len(tool.names)
      os.system("clear")
      logo.menu(total)
      cmd=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
      if cmd == "1":
        self.install_tools()
        break
      elif cmd == "2":
        self.category()
        break
      elif cmd == "3":
        self.update()
        break
      elif cmd == "4":
        self.about()
        break
      elif cmd == "x" or cmd == "X" or cmd == "exit":
        os.system("clear")
        logo.exit()
        break
      elif cmd=="rm -t" or cmd=="rm -T" or cmd=="uninstall tool-x" or cmd=="uninstall Tool-X":
        system=sys()
        system.run(["rm", "-rf", system.bin+"/Tool-X"])
        system.run(["rm", "-rf", system.bin+"/toolx"])
        system.run(["rm", "-rf", system.conf_dir+"/Tool-X"])
        os.system("clear")
        logo.exit()
        break
      else:
        print(f"\007{red}Sorry,{violet} '{cmd}' {blue}: {red}invalid input !!{nc}")
        sleep(1)

class tools:
  def __init__(self):
    system=sys()
    # Prefer the installed system path; fall back to the local core/ dir for
    # development / in-place execution.
    data_path = system.conf_dir+"/Tool-X/core/data.json"
    cat_path = system.conf_dir+"/Tool-X/core/cat.json"
    if not os.path.exists(data_path):
        data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "core", "data.json"))
    if not os.path.exists(cat_path):
        cat_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "core", "cat.json"))
    with open(data_path) as data_file:
      self.data=json.load(data_file)
    with open(cat_path) as cat_file:
      self.category_data=json.load(cat_file)
    self.names=list(self.data.keys())
    self.category=list(self.category_data.keys())

  def install(self,name):
    package_name=self.data[name]["package_name"]
    package_manager=self.data[name]["package_manager"]
    url=self.data[name]["url"]
    req=list(self.data[name]["dependency"])
    system=sys()

    if system.connection():
      if len(req)!=0 and req[0]!=None:
        for dep in req:
          if os.path.exists(system.bin+"/"+dep):
            pass
          else:
            system.run([system.pac, "install", dep, "-y"])

      if package_manager=="package_manager":
        if os.path.exists(system.bin+"/"+package_name):
          os.system("clear")
          logo.already_installed(name)
          tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
        else:
          system.run([system.pac, "install", package_name, "-y"])
          # check tool is installed or not
          if os.path.exists(system.bin+"/"+package_name):
            os.system("clear")
            logo.installed(name)
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
          else:
            os.system("clear")
            logo.not_installed(name)
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")

      elif package_manager=="git":
        if os.path.exists(system.home+"/"+package_name):
          os.system("clear")
          logo.already_installed(name)
          tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
        else:
          system.run(["git", "clone", url, system.home+"/"+package_name])
          # check tool is installed or not
          if os.path.exists(system.home+"/"+package_name):
            os.system("clear")
            logo.installed(name)
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
          else:
            os.system("clear")
            logo.not_installed(name)
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")

      elif package_manager=="wget":
        if os.path.exists(system.home+"/"+package_name):
          os.system("clear")
          logo.already_installed(name)
          tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
        else:
          system.run(["wget", url, "-O", system.home+"/"+package_name])
          # check tool is installed or not
          if os.path.exists(system.home+"/"+package_name):
            os.system("clear")
            logo.installed(name)
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
          else:
            os.system("clear")
            logo.not_installed(name)
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")

      elif package_manager=="curl":
        if os.path.exists(system.home+"/"+package_name):
          os.system("clear")
          logo.already_installed(name)
          tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
        else:
          system.run(["curl", "-L", url, "-o", system.home+"/"+package_name])
          # check tool is installed or not
          if os.path.exists(system.home+"/"+package_name):
            os.system("clear")
            logo.installed(name)
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
          else:
            os.system("clear")
            logo.not_installed(name)
            tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
    else:
      os.system("clear")
      logo.nonet()
      tmp=input(f"{blue}Tool-X{nc}@{blue}space {yellow}$ {nc}")
