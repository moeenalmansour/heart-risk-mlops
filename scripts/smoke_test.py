import json
import sys
import urllib.request

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
PATIENT = {
    "age": 63,
    "sex": 1,
    "chest_pain_type": 1,
    "resting_blood_pressure": 145,
    "cholesterol": 233,
    "fasting_blood_sugar": 1,
    "resting_ecg": 2,
    "max_heart_rate": 150,
    "exercise_angina": 0,
    "st_depression": 2.3,
    "st_slope": 3,
    "major_vessels": 0,
    "thalassemia": 6,
}


def call(path, body=None):
    data = json.dumps(body).encode() if body else None
    request = urllib.request.Request(
        BASE_URL + path, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read())


def main():
    print("health:", call("/health"))
    print("ready:", call("/ready"))
    print("model-info:", call("/model-info"))
    print("predict:", call("/predict", PATIENT))


if __name__ == "__main__":
    main()
