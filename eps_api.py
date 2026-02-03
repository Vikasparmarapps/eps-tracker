import os
import requests

EPS_TRACK_URL = "http://api.epspl.co.in/api/Client/TrackingDetail"

def fetch_tracking(awb: str):
    params = {
        "Token": "kdsfo320j34373@!32*lkwew",
        "UserID": "KAPD",
        "Password": "Deep@1234",
        "AwbNo": awb,
        "Type": "json"
    }

    r = requests.get(EPS_TRACK_URL, params=params, timeout=30)
    r.raise_for_status()
    return r.json()
