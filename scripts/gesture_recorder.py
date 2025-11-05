import json

def save_gesture(name, phrase):
    data = {}
    try:
        with open("data/gesture_map.json", "r") as f:
            data = json.load(f)
    except:
        pass

    data[name] = phrase
    with open("data/gesture_map.json", "w") as f:
        json.dump(data, f, indent=2)
