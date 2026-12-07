# Repositori: jivimuz/G1_Pro_Trial_Stacker
#!/usr/bin/env bash
cd "$(dirname "$0")"
echo "=== Memulai ChatGPT Plus Stacker (Versi Mac) ==="

if [ ! -d ".venv" ]; then
  echo "[1/2] Membuat venv Python dan memasang frida 16.5.9..."
  python3 -m venv .venv
  source .venv/bin/activate
  pip install --upgrade pip
  pip install frida==16.5.9
else
  source .venv/bin/activate
fi

echo "[2/2] Menjalankan run_chatgpt.py dengan adb macOS..."
python run_chatgpt.py "$@"
