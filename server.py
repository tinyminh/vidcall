from aiohttp import web
from aiortc import RTCPeerConnection, RTCSessionDescription
from aiortc.contrib.media import MediaBlackhole

pcs = set()

async def offer(request):
    params = await request.json()
    offer = RTCSessionDescription(sdp=params["sdp"], type=params["type"])

    pc = RTCPeerConnection()
    pcs.add(pc)

    # Only accept audio tracks
    @pc.on("track")
    async def on_track(track):
        if track.kind == "audio":
            # discard audio (or optionally process/record)
            recorder = MediaBlackhole()
            await recorder.addTrack(track)
            await recorder.start()

    await pc.setRemoteDescription(offer)
    answer = await pc.createAnswer()
    await pc.setLocalDescription(answer)

    return web.json_response({
        "sdp": pc.localDescription.sdp,
        "type": pc.localDescription.type,
    })

async def health(request):
    return web.Response(text="OK")

app = web.Application()
app.add_routes([
    web.get("/", health),
    web.post("/offer", offer),
])

web.run_app(app, host="0.0.0.0", port=10000)
