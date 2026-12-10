import subprocess, sys, os, zipfile, time
import numpy as np
from scipy.io import wavfile
try:
    tts
except NameError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
    from vieneu import Vieneu
    tts = Vieneu()
from google.colab import files
PHRASES = [[["Hãng Ê Bi En Bi tăng gấp đôi doanh thu chỉ sau một tuần.", 0.5], ["Nhờ một cái máy ảnh thuê.", 0]], [["Năm hai nghìn không trăm lẻ chín,", 0.2], ["doanh thu Ê Bi En Bi chỉ khoảng hai trăm đô một tuần.", 0.45], ["Và nó đứng yên suốt tám tháng.", 0]], [["Nhìn kỹ các tin đăng ở Niu Yooc,", 0.2], ["một thứ lộ ra.", 0.55], ["Ảnh quá tệ.", 0.6], ["Giô Ghe Bi A sau này kể:", 0.3], ["toàn ảnh chụp bằng điện thoại,", 0.2], ["trông như ảnh rao vặt.", 0]], [["Khách phải trả tiền để ngủ nhà người lạ.", 0.6], ["Mà chỉ có vài tấm ảnh mờ để tin.", 0]], [["Họ vào Oai Com Bi Nây Tơ.", 0.45], ["Nhà đầu tư Pôn Gờ Ra Hem gợi ý một cách chẳng giống công nghệ chút nào:", 0.4], ["tới Niu Yooc,", 0.3], ["thuê máy ảnh,", 0.3], ["chụp lại cho từng chủ nhà.", 0]], [["Bờ Rai An Chét Ki và Giô Ghe Bi A bay tới Niu Yooc.", 0.45], ["Gặp từng chủ nhà,", 0.25], ["và tự tay chụp lại căn hộ.", 0]], [["Một tuần sau,", 0.3], ["doanh thu lên bốn trăm đô một tuần.", 0.55], ["Con số nhỏ.", 0.45], ["Nhưng là lần tăng đầu tiên sau hơn tám tháng.", 0]], [["Họ không dừng ở đó.", 0.55], ["Năm hai nghìn không trăm mười một,", 0.2], ["Ê Bi En Bi ra chương trình chụp ảnh chuyên nghiệp miễn phí cho chủ nhà,", 0.25], ["với hơn một nghìn nhiếp ảnh gia tự do.", 0]], [["Theo Ê Bi En Bi công bố,", 0.25], ["căn có ảnh chuyên nghiệp", 0.15], ["được đặt nhiều gấp hai phẩy năm lần.", 0]], [["Khi khách không kiểm chứng được thứ sắp mua,", 0.3], ["đừng thêm tính năng.", 0.5], ["Hãy thêm bằng chứng.", 0.6], ["Và bắt đầu bằng việc tự tay làm.", 0]]]
V = "Anh Khôi"
folder = "v2_mien-bac_Anh-Khoi"; os.makedirs(folder, exist_ok=True); os.makedirs("tmp", exist_ok=True)
t0 = time.time()
for i, scene in enumerate(PHRASES, 1):
    parts = []; sr = None
    for k, (text, gap) in enumerate(scene):
        p = f"tmp/{i:02d}_{k}.wav"
        tts.save(tts.infer(text, voice=V), p)
        sr, x = wavfile.read(p)
        x = x.astype(np.float32)
        if x.ndim > 1: x = x.mean(1)
        # trim edge silence of each phrase, then add the chosen pause
        nz = np.where(np.abs(x) > 0.01 * 32768)[0]
        if len(nz): x = x[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.05 * sr)]
        parts.append(x)
        if gap: parts.append(np.zeros(int(gap * sr), np.float32))
    wavfile.write(f"{folder}/{i:02d}.wav", sr, np.concatenate(parts).astype(np.int16))
    print("scene", i, "ok", round(time.time() - t0), "s", flush=True)
zname = "Case08_Airbnb_voices_v2.zip"
with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(folder)): z.write(f"{folder}/{f}", f"{folder}/{f}")
print("ZIP_DONE", zname, os.path.getsize(zname), flush=True)
