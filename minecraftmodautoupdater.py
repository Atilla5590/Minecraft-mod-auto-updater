try:
  import hashlib,requests,json,time,shutil
  from readchar import readkey,key
  from pathlib import Path
except ImportError:
  print("Please run setup.py")
  raise SystemExit(1)
modfolder=""
minecraftloader=""
minecraftversion=""
def clearscreen():
  print("\033[H\033[J",end="")
def leave():
  print("Thank you for using minecraft mod auto updater.")
  print("Created by Atilla5590.")
  raise SystemExit(0)
clearscreen()
selection=0
while 1:
  menu=[
    "Mod folder: "+str(modfolder),
    "Target loader: "+minecraftloader,
    "Target version: "+minecraftversion,
    "Start",
    "Exit"
  ]
  clearscreen()
  print("Welcome to Minecraft mod auto updater.")
  print("Created by Atilla5590.")
  print("Note: the updater only works with mods downloaded from Modrinth.")
  print("The developer is not liable for any damages done to your system.\n./updated will be cleared and replaced with mods after starting the update.\nMake sure to do a full backup of mod folder and ./updated.\nThank you for your understanding.")
  for a,b in enumerate(menu):
    if a==selection:
      print("> "+b)
    else:
      print(". "+b)
  print("Choose an option in the menu by pressing: down arrow to go down, up arrow to go up, enter to select")
  try:
    a=readkey()
  except:
    selection=4
    a=key.ENTER
  if a==key.DOWN:
    selection=(selection+1)%len(menu)
  if a==key.UP:
    selection=(selection-1)%len(menu)
  if a==key.ENTER:
    b=selection
    match selection:
      case 0:
        print("Type in the path of your mod folder. This is not the target mod folder.")
        modfolder=Path(input("> "))
        if not modfolder.is_dir():
          print("Invalid path")
          modfolder=""
      case 1:
        available=["Forge","Fabric","Quilt","Neoforge"]
        print("Choose a loader:",", ".join(available))
        minecraftloader=input("> ").title()
        if minecraftloader not in available:
          print("Not found")
          minecraftloader=""
      case 2:
        available=[]
        response=requests.get("https://api.modrinth.com/v2/tag/game_version")
        data=response.json()
        for a in data:
          if a["version_type"]=="release":
            available.append(a["version"])
        print(f"Enter a minecraft version. Supported from {available[-1]} to {available[0]}.")
        minecraftversion=input("> ")
        if minecraftversion not in available:
          print("Not found")
          minecraftversion=""
      case 3:
        if all([modfolder,minecraftloader,minecraftversion]):
          if input("Type yes to confirm: ")=="yes":
            break
        else:
          print("Fill in all fields first")
      case 4:
        leave()
    time.sleep(1)
clearscreen()
files=list(modfolder.glob("*.jar"))
if not files:
  print("No mods found in that folder")
  raise SystemExit(1)
mods=[]
minecraftloader=minecraftloader.lower()
clearscreen()
print("Scanning mods",end="",flush=1)
for a in files:
  print(".",end="",flush=1)
  projectid="???"
  support=""
  versionfile=""
  with open(a,"rb")as f:
    hash=hashlib.file_digest(f,"sha512").hexdigest()
  response=requests.get(f"https://api.modrinth.com/v2/version_file/{hash}",params={"algorithm":"sha512"})
  if response.status_code==200:
    data=response.json()
    projectid=data["project_id"]
    response=requests.get(f"https://api.modrinth.com/v2/project/{projectid}")
    data=response.json()
    versions=data["game_versions"]
    if minecraftloader in data["loaders"]:
      support="No version for mod loader"
      response=requests.get(f"https://api.modrinth.com/v2/project/{projectid}/version",params={"game_versions":json.dumps([minecraftversion]),"loaders":json.dumps([minecraftloader])})
      if response.status_code==200:
        data=response.json()
        if data and data[0]["files"]:
          versionfile=data[0]["files"][0]
          support="Yes"
    else:
      support="No mod loader"
  else:
    support="Not found"
  mods.append({
    "file":a,
    "name":a.name,
    "available":support,
    "projectid":projectid,
    "versionfile":versionfile
  })
  time.sleep(0.2)
menu=[
  "Start updating",
  "Cancel"
]
selection=0
while 1:
  clearscreen()
  print("Order: mod name, available, project id")
  for a in mods:
    print(f"{a['name']}, {a['available']}, {a['projectid']}")
  for a in mods:
    if a["available"]!="Yes":
      print("Not all mods are going to be updated. You will need to later update them manually.")
      break
  for a,b in enumerate(menu):
    if selection==a:
      print("> "+b)
    else:
      print(". "+b)
  print("Choose an option in the menu by pressing: down arrow to go down, up arrow to go up, enter to select")
  try:
    a=readkey()
  except:
    selection=1
    a=key.ENTER
  if a==key.DOWN:
    selection=(selection+1)%len(menu)
  if a==key.UP:
    selection=(selection-1)%len(menu)
  if a==key.ENTER:
    b=selection
    if b==0:
      updated=Path("./updated").resolve()
      print(f"Warning: this will clear the contents of {updated}.\nThis is not reversible!\nThe developer is not liable for your files.\nDiscard if you need to backup first.\nThe updated mods folder will be {updated}.")
      if input("Type in yes to confirm: ")=="yes":
        if updated.exists():
          shutil.rmtree(updated)
        updated.mkdir()
        clearscreen()
        print("Updating mods")
        for c in mods:
          print("Downloading updated:",c["name"])
          try:
            if c["available"]!="Yes":
              continue
            response=requests.get(c["versionfile"]["url"],timeout=60)
            response.raise_for_status()
            with open(updated/c["versionfile"]["filename"],"wb")as f:
              f.write(response.content)
            print("Download complete.")
            time.sleep(1)
          except Exception as e:
            print("Error on download:",str(e))
        print("Updating has finished.")
        leave()
    if b==1:
      if input("Type in yes to exit: ")=="yes":
        leave()
True