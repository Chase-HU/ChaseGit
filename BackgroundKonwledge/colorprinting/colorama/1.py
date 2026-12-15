from colorama import Fore, Back, init, Style 
from colorama import just_fix_windows_console
import os 

TEXT = "HELLO, COLORAMA" 

# This if for  Winodws 
# Appearantly I won't use Winodws.
if os.name == "nt":
    just_fix_windows_console()

print(Fore.YELLOW + Style.BRIGHT +TEXT)
print("Hello,World!")

print(Style.RESET_ALL)

    
    


