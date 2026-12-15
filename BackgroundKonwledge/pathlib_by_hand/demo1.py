from pathlib import Path

# So here, we are going to create an object who named "Path"

p = Path("a/b/c.txt")

# Given that my operation system is linux.
# So that the type of this object would be "Posix"
# If the os.nmae == 'nt', which refers to Windos system, Then the object type would be "WindowsPath"

# Sure I can instantate with the Posix type Path directly, but in the linux system, I can't instantiate WinodwsPath 
# from pathlib import WindowsPath
# p = WindowsPath(...)



# So, Why need we this object? 
# well, think about this, what is the initial way to operate path? 
# string operations :  "/usr" + "/data"
# but what if I say that you have to trans this program from linux to Winodws. Shall we supposed to wirte a lot of  "if os.name ... else"？
# otherwise, It is super easy to operate path with pathlib once you got the brief usage of it.

rel = Path("plans") / "02-课1-init.md"
print(f"rel = {rel}")
print(f"absolute() = {rel.absolute()}")
print(f"resolve() = {rel.resolve()}")




