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
PHRASES = [[["Hãng Nét Phờ Lích siết một trăm triệu nhà đang xem ké.", 0.45], ["Khách có bỏ đi không?", 0]], [["Năm hai nghìn không trăm mười bảy,", 0.2], ["chính Nét Phờ Lích từng viết:", 0.35], ["yêu là chia sẻ mật khẩu.", 0]], [["Năm năm sau,", 0.2], ["họ mất hai trăm nghìn thuê bao.", 0.45], ["Lần giảm đầu tiên sau hơn mười năm.", 0]], [["Tin vừa công bố,", 0.2], ["ngay hôm sau cổ phiếu rơi ba mươi lăm phần trăm.", 0]], [["Nét Phờ Lích nói ra một chuyện:", 0.35], ["hai trăm hai mươi hai triệu nhà đang trả tiền,", 0.3], ["nhưng hơn một trăm triệu nhà khác đang xem ké.", 0]], [["Thứ từng giúp họ lan nhanh,", 0.2], ["giờ thành chỗ rò tiền.", 0.55], ["Mà cấm thẳng thì dễ mất luôn khách.", 0]], [["Tháng năm, năm hai nghìn không trăm hai mươi ba,", 0.2], ["họ ra tay ở hơn một trăm nước.", 0.45], ["Ai không ở cùng nhà thì tự mua gói,", 0.2], ["hoặc chủ tài khoản trả thêm.", 0.45], ["Cuối tháng bảy, đến lượt Việt Nam.", 0]], [["Nhiều người đoán khách sẽ bỏ.", 0.55], ["Nhưng ở đợt đầu,", 0.2], ["người đăng ký mới đã nhiều hơn người hủy.", 0]], [["Từ hai trăm ba mươi mốt triệu cuối năm hai nghìn không trăm hai mươi hai,", 0.3], ["Nét Phờ Lích lên hơn ba trăm triệu cuối năm hai nghìn không trăm hai mươi tư.", 0]], [["Người xem ké chưa chắc là khách đã mất.", 0.6], ["Có khi họ chỉ là khách chưa được mời trả tiền.", 0]]]
V = "Anh Khôi"
folder = "case09_Anh-Khoi"; os.makedirs(folder, exist_ok=True); os.makedirs("tmp", exist_ok=True)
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
zname = "Case09_Netflix_voices.zip"
with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(folder)): z.write(f"{folder}/{f}", f"{folder}/{f}")
print("ZIP_DONE", zname, os.path.getsize(zname), flush=True)
files.download(zname)
