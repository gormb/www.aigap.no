import unreal
names = [n for n in dir(unreal) if "GeometryScript" in n]
unreal.log("SHRINK: ALL " + ",".join(names))
unreal.log("SHRINK: DONE")
