import os, sys, subprocess, shutil

src = "/mnt/c/Users/feker/AppData/Local/Roblox"
archive = "/home/fekerr/roblox_core11.tar.gz"

if not os.path.exists(src):
    print("Roblox directory not found, already offlined.")
    sys.exit(0)

print("Compressing Roblox directory...")
cmd = ["tar", "-czf", archive, "-C", "/mnt/c/Users/feker/AppData/Local", "Roblox"]
subprocess.check_call(cmd)
print("Archive created:", round(os.path.getsize(archive)/(1024*1024), 2), "MB")

print("Transferring to Google Drive...")
cmd2 = ["rclone", "copy", archive, "gdrive:transfer/core11/roblox_archive/"]
subprocess.check_call(cmd2)
print("Transfer complete.")

os.remove(archive)
shutil.rmtree(src)
print("Roblox offlined and cleaned on core11 successfully!")
