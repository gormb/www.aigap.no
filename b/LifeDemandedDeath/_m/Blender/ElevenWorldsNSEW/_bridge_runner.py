import bpy
import traceback

LOG = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\Blender\ElevenWorldsNSEW\_bridge_status.txt"


def write(message):
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(message + "\n")


try:
    write("runner started")
    result = bpy.ops.preferences.addon_enable(module="blender_mcp")
    write("enable: %r" % (result,))
    result = bpy.ops.blendermcp.start_server()
    write("start: %r" % (result,))
    server = getattr(bpy.types, "blendermcp_server", None)
    write("server=%r running=%r serving=%r" % (server, getattr(server, "running", None), server.is_serving() if server else None))

    def keep_alive():
        live = getattr(bpy.types, "blendermcp_server", None)
        return 1.0 if live is not None and live.running else None

    bpy.app.timers.register(keep_alive, first_interval=1.0, persistent=True)
except Exception:
    write(traceback.format_exc())
