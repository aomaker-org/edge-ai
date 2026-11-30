import os, sys, subprocess, hashlib, glob

src_dir = "/mnt/c/Users/feker/src20230213"
out_dir = "/home/fekerr/archive_staging/src20230213"
os.makedirs(out_dir, exist_ok=True)

# Clean out old parts
for f in glob.glob(os.path.join(out_dir, "src20230213*")):
    try:
        os.remove(f)
    except:
        pass

tar_file = os.path.join(out_dir, "src20230213.tar.gz")
print(f"Archiving {src_dir} to {tar_file}...")
cmd = ["tar", "-czf", tar_file, "-C", "/mnt/c/Users/feker", "src20230213"]
subprocess.check_call(cmd)

tar_size = os.path.getsize(tar_file)
print(f"Archive created: {round(tar_size / (1024*1024), 2)} MB")

print("Chunking into 100MB pieces...")
chunk_size = 100 * 1024 * 1024
part_num = 0
checksums = []

with open(tar_file, "rb") as f_in:
    while True:
        chunk = f_in.read(chunk_size)
        if not chunk:
            break
        part_name = f"src20230213.tar.gz.part_{part_num:03d}"
        part_path = os.path.join(out_dir, part_name)
        with open(part_path, "wb") as f_part:
            f_part.write(chunk)
        
        sha = hashlib.sha256(chunk).hexdigest()
        checksums.append(f"{sha}  {part_name}")
        print(f"Created {part_name} ({round(len(chunk)/(1024*1024), 2)} MB) - SHA256: {sha[:12]}...")
        part_num += 1

# Write checksums
with open(os.path.join(out_dir, "checksums.sha256"), "w") as f_chk:
    f_chk.write("\n".join(checksums) + "\n")

# Remove intermediate unchunked tar
os.remove(tar_file)
print("=== All chunks and checksums created successfully! ===")
