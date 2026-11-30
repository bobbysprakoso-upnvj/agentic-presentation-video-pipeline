#!/usr/bin/env python3
"""Minimal obs-websocket v5 control for virtual camera and recording."""
import argparse
import base64
import hashlib
import json
import os
import sys
import websocket


class Obs:
    def __init__(self, password=None):
        self.ws = websocket.create_connection("ws://127.0.0.1:4455", timeout=10)
        hello = json.loads(self.ws.recv())
        d = hello.get("d", {})
        payload = {"requestType": "Identify", "requestId": "0", "d": {}}
        auth = d.get("authentication")
        if auth:
            secret = base64.b64encode(hashlib.sha256(
                (str(password or "") + auth["salt"]).encode()).digest()).decode()
            token = base64.b64encode(hashlib.sha256(
                (secret + auth["sessionToken"]).encode()).digest()).decode()
            payload["d"]["authentication"] = token
        self.ws.send(json.dumps({"op": 1, "d": payload}))
        self.ws.recv()
        self.n = 0

    def send(self, request_type, data=None):
        self.n += 1
        rid = str(self.n)
        self.ws.send(json.dumps({"op": 1, "d": {"requestType": request_type,
                                                "requestId": rid, "d": data or {}}}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("op") == 2 and msg.get("d", {}).get("requestId") == rid:
                return msg["d"]

    def close(self):
        self.ws.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["status", "cam", "cam-photo", "preview", "record", "stop"])
    ap.add_argument("--scene-prefix", default="TALK")
    ap.add_argument("--host", default="ws://127.0.0.1:4455")
    a = ap.parse_args()
    o = Obs(os.environ.get("OBS_WS_PASSWORD", ""))
    prefix = a.scene_prefix
    try:
        if a.command == "status":
            print("program:", o.send("GetCurrentProgramScene")["responseData"]["currentProgramSceneName"])
            print("recording:", o.send("GetRecordStatus")["responseData"]["outputActive"])
            print("virtualcam:", o.send("GetVirtualCamStatus")["responseData"]["outputActive"])
        elif a.command in ("cam", "cam-photo"):
            scene = f"{prefix}_CamWithSlides" if a.command == "cam" else f"{prefix}_VirtualCam"
            o.send("SetCurrentProgramScene", {"sceneName": scene})
            try:
                o.send("StartVirtualCam")
            except Exception:
                pass
            print("virtual camera active:", scene)
        elif a.command in ("record", "preview"):
            o.send("SetCurrentProgramScene", {"sceneName": f"{prefix}_Record"})
            if a.command == "record":
                print("recording:", o.send("StartRecord")["responseData"])
            else:
                print("scene active:", f"{prefix}_Record")
        elif a.command == "stop":
            print("output:", o.send("StopRecord")["responseData"].get("outputPath"))
    finally:
        o.close()


if __name__ == "__main__":
    main()
