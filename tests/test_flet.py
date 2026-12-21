"""Exercise the actual Flet websocket protocol, not a mocked control tree."""
import json
from fastapi.testclient import TestClient
from backend.main import app

def register(w,width="1060",height="820"):
    w.send_json({"action":"registerWebClient","payload":{"pageName":"","pageRoute":"/",
        "pageWidth":width,"pageHeight":height,"windowWidth":width,"windowHeight":height,
        "windowTop":"0","windowLeft":"0","isPWA":"false","isWeb":"true","isDebug":"false",
        "platform":"linux","platformBrightness":"dark","media":"{}","sessionId":""}})
    assert w.receive_json()["action"]=="registerWebClient"
    initial=w.receive_json(); props=w.receive_json()
    assert "New game" in json.dumps(initial)
    assert "white_king.png" in json.dumps(props)
    return props

def test_web_ui_gameplay_protocol():
    with TestClient(app) as c:
        with c.websocket_connect("/ws") as w:
            props=register(w)
            ids={}
            for event in props["payload"]:
                for p in event.get("payload",{}).get("props",[]):
                    if "tooltip" in p:
                        ids[json.loads(p["tooltip"]).split(" ·")[0]]=p["i"]
            def click(sq):
                w.send_json({"action":"pageEventFromWeb","payload":{"eventTarget":ids[sq],"eventName":"click","eventData":""}})
            click("e2")
            selected=False
            for _ in range(8):
                message=w.receive_json()
                if "#E6C54F" in json.dumps(message):
                    selected=True;break
            assert selected
            click("e4")
            moved=False
            for _ in range(12):
                message=w.receive_json()
                if "Computer thinking" in json.dumps(message):
                    moved=True;break
            assert moved

def test_mobile_layout_initializes():
    with TestClient(app) as c:
        with c.websocket_connect("/ws") as w:
            register(w,"390","844")
