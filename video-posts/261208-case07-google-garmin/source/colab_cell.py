import subprocess, sys, os, zipfile, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
from vieneu import Vieneu
from google.colab import files
tts = Vieneu()
SCENES = ["Hãng Gu Gồ cho chỉ đường miễn phí. Vậy sao hãng bán máy chỉ đường lại thu gấp đôi?", "Đó là hãng Ga Min. Năm hai nghìn không trăm lẻ tám, họ thu ba phẩy bốn chín tỷ đô, hơn bảy phần mười đến từ thiết bị cho ô tô và di động.", "Ngày hai mươi tám tháng mười, năm hai nghìn không trăm lẻ chín, Gu Gồ công bố chỉ đường theo từng ngã rẽ, miễn phí, trên điện thoại An Đroi.", "Cổ phiếu Ga Min mất hơn mười lăm phần trăm chỉ trong một ngày.", "Doanh thu cũng đi xuống. Phải mười một năm, tới năm hai nghìn không trăm mười chín, Ga Min mới vượt lại mốc cũ.", "Họ không đấu với giá không đồng. Họ mang công nghệ định vị tới nơi điện thoại chưa làm tốt.", "Lên cổ tay người chạy bộ, người leo núi. Lên tàu thuyền. Vào buồng lái máy bay.", "Năm hai nghìn không trăm hai mươi lăm, riêng mảng thể thao thu hai phẩy ba sáu tỷ đô, gần bằng cả mảng ô tô và di động năm hai nghìn không trăm lẻ tám.", "Cả công ty đạt bảy phẩy hai lăm tỷ đô, một kỷ lục mới.", "Khi thứ bạn bán bỗng thành miễn phí, câu cần hỏi là: mình còn giỏi gì mà người ta vẫn chịu trả tiền?"]
VOICES = {"mien-bac_Anh-Khoi": "Anh Khôi"}
t0 = time.time()
for folder, v in VOICES.items():
    os.makedirs(folder, exist_ok=True)
    for i, text in enumerate(SCENES, 1):
        tts.save(tts.infer(text, voice=v), f"{folder}/{i:02d}.wav")
        print(folder, i, "ok", round(time.time() - t0), "s", flush=True)
zname = "Case07_Garmin_voices.zip"
with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
    for folder in VOICES:
        for f in sorted(os.listdir(folder)):
            z.write(f"{folder}/{f}", f"{folder}/{f}")
print("ZIP_DONE", zname, os.path.getsize(zname), flush=True)
files.download(zname)
