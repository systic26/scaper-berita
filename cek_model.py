import requests

API_KEY = "AIzaSyCQbjjKO4ZtqLgfBbZAzXgKd40umnes2Zc" # api key gemini

def list_models():
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            models = response.json().get('models', [])
            print("✅ DAFTAR MODEL YANG TERSEDIA:")
            for m in models:
                if "generateContent" in m['supportedGenerationMethods']:
                    print(f"- {m['name']}")
        else:
            print(f"❌ Error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_models()