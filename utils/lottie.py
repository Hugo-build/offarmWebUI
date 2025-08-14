from streamlit_lottie import st_lottie
import requests  # if loading from URL
import json

def load_lottie_url(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

def load_lottie_file(file_path: str):
    with open(file_path, "r") as f:
        return json.load(f)

def st_lottie_style1(lottie_json: dict):
    st_lottie(lottie_json,
              speed=1,
              reverse=False,
              loop=True,
              quality="high",
              height=200,
              width=200
              )

