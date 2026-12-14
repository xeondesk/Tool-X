RED="\033[1;31m"
GREEN="\033[1;32m"
YELLOW="\033[1;33m"
BLUE="\033[1;34m"
PURPLE="\033[1;35m"
CYAN="\033[1;36m"
white="\033[1;37m"
NC="\033[00m"

import datetime

class Logo:
  @classmethod
  def tool_header(cls):
    print(f'''\007

{YELLOW}
         _____           _    __  __
        |_   _|__   ___ | |   \ \/ /
          | |/ _ \ / _ \| |____\  /
          | | (_) | (_) | |____/  \    
          |_|\___/ \___/|_|   /_/\_\ {PURPLE}v2.1


{CYAN} =============================================
{YELLOW}|          Install Best Hacking Tool          |
{CYAN} ============================================={NC}''')

  @classmethod
  def tool_footer(cls):
    print(f'''{CYAN}_______________________________________________
==============================================={NC}''')


  @classmethod
  def not_ins(cls):
    cls.tool_header()
    print (f'''
{CYAN}  [ + ]  {RED}We can't install Tool-X.
{CYAN}  [ + ]  {RED}There are some error.
{CYAN}  [ + ]  {RED}Please try again after some time!''')
    cls.tool_footer()

  @classmethod
  def ins_tnc(cls):
    cls.tool_header()
    print (f'''
{YELLOW}  [ + ] {GREEN}Use It At Your Own Risk.
{YELLOW}  [ + ] {GREEN}No Warranty.
{YELLOW}  [ + ] {GREEN}Use it legal purpose only.
{YELLOW}  [ + ] {GREEN}We are not responsible for your actions.
{YELLOW}  [ + ] {GREEN}Do not do things that are forbidden.

{RED} If you are installing this tool.
 that means you are agree with all terms.''')
    cls.tool_footer()

  @classmethod
  def ins_sc(cls):
    cls.tool_header()
    print (f'''
{YELLOW}    [ + ] {GREEN}Tool-X installed successfully.
{YELLOW}    [ + ] {GREEN}To run Tool-X,
{YELLOW}    [ + ] {GREEN}Type Tool-X in your terminal.''')
    cls.tool_footer()

  @classmethod
  def update(cls):
    cls.tool_header()
    print (f'''
{YELLOW}  [ 1 ] {GREEN}Update your Tool-X.
{YELLOW}  [ 0 ] {GREEN}For Back.{NC}''')
    cls.tool_footer()

  @classmethod
  def updated(cls):
    cls.tool_header()
    print (f'''
{YELLOW}      [ + ] {GREEN}Tool-X Updated Successfully.
{YELLOW}      [ + ] {GREEN}Press Enter to continue.{NC}''')
    cls.tool_footer()

  @classmethod
  def nonet(cls):
    cls.tool_header()
    print (f'''
{CYAN}  [ + ]  {RED}No network connection?
{CYAN}  [ + ]  {RED}Are you offline?
{CYAN}  [ + ]  {RED}Please try again after some time.{NC}''')
    cls.tool_footer()

  @classmethod
  def update_error(cls):
    cls.tool_header()
    print (f'''
{RED}  [ + ]  {RED}We can't Update Tool-X.\033[1;m
{RED}  [ + ]  {RED}Please try again after some time.{NC}''')
    cls.tool_footer()


  @classmethod
  def about(cls,total):
    cls.tool_header()
    latest_update = datetime.datetime.now().strftime("%d/%m/%Y")
    print (f'''
{YELLOW}       [+] Tool Name :- {GREEN}Tool-X
{YELLOW}       [+] Latest Update :- {GREEN}{latest_update}\033[1;m
{YELLOW}       [+] Tools :- {GREEN}total {total} tools.\033[1;m

{YELLOW} [+] {GREEN}Tool-x is automatic tool installer.
{YELLOW} [+] {GREEN}Made for termux and linux based system.
{RED} [+] Note :- Use this tool at your own risk.''')
    cls.tool_footer()


  @classmethod
  def install_tools(cls):
    print (f"""{YELLOW} =============================================
{GREEN}|_____________ Select your tool ______________|
 {YELLOW}============================================={NC}""")

  @classmethod
  def already_installed(cls,name):
    cls.tool_header()
    print(f'''
{YELLOW}  [ + ] {GREEN}Sorry ??
{YELLOW}  [ + ] {white}'{name}'{GREEN} is already Installed !!
''')
    cls.tool_footer()

  @classmethod
  def installed(cls,name):
    cls.tool_header()
    print(f'''
{YELLOW}  [ + ] {GREEN}Installed Successfully !!
{yellow}  [ + ] {white}'{name}'{green} is Installed Successfully !!
''')
    cls.tool_footer()

  @classmethod
  def not_installed(cls,name):
    cls.tool_header()
    print(f'''
{YELLOW}  [ + ] {RED}Tool not installed.
{yellow}  [ + ] {white}'{name}'{red} is not installed !!
''')
    cls.tool_footer()

  @classmethod
  def back(cls):
    print (f"""\033[01;36m =============================================
{YELLOW}|  00) Back                                   |
 \033[01;36m============================================={NC}""")

  @classmethod
  def updating(cls):
    print (f"""{YELLOW} =============================================
{GREEN}|______________ Updating Tool-X ______________|
 {YELLOW}============================================={NC}""")

  @classmethod
  def installing(cls):
    print (f"""{YELLOW} =============================================
{GREEN}|________________ Installing _________________|
 {YELLOW}============================================={NC}""")

  @classmethod
  def menu(cls,total):
    cls.tool_header()
    print (f'''
{YELLOW}  [ 1 ] {GREEN}Show all tools.{YELLOW} [ {PURPLE}{total} tools{YELLOW} ]
{YELLOW}  [ 2 ] {GREEN}Tools Category.
{YELLOW}  [ 3 ] {GREEN}Update Tool-X.
{YELLOW}  [ 4 ] {GREEN}About Us.
{YELLOW}  [ x ] {GREEN}For Exit.''')
    cls.tool_footer()

  @classmethod
  def exit(cls):
    cls.tool_header()
    print (f'''
{YELLOW}         [ + ] {GREEN}Thanks for using Tool-X
{YELLOW}         [ + ] {GREEN}Good Bye.....!{NC}''')
    cls.tool_footer()


# Backwards-compatible alias: menu.py references the lowercase `logo` class name
# from the original code. Keep both `Logo` (PEP8) and `logo` available.
logo = Logo
