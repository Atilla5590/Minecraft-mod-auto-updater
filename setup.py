import subprocess,sys,time
print("This will install the depencies for minecraft mod auto updater")
subprocess.run([sys.executable,"-m","pip","install","requests","readchar"],check=True)
print("Setup is done")
time.sleep(2)
subprocess.run([sys.executable,"minecraftmodautoupdater.py"],check=True)
sys.exit()