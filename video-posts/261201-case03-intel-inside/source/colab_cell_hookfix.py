import subprocess, sys, os, zipfile
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
from vieneu import Vieneu
from google.colab import files
tts = Vieneu()
HOOK = "Hãng Intel trả tới một nửa tiền quảng cáo cho các hãng máy tính. Để làm gì? Chuyện bắt đầu từ năm một nghìn chín trăm chín mươi mốt."
os.makedirs("hookfix", exist_ok=True)
for name, v in {"mien-nam_Thai-Son": "Thái Sơn", "mien-bac_Anh-Khoi": "Anh Khôi"}.items():
    tts.save(tts.infer(HOOK, voice=v), f"hookfix/{name}_01.wav"); print(name, "ok", flush=True)
with zipfile.ZipFile("Case03_hookfix.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir("hookfix")): z.write(f"hookfix/{f}", f)
print("ZIP_DONE", flush=True)
files.download("Case03_hookfix.zip")
