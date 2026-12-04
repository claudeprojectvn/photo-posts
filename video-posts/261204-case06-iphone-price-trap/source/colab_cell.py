import subprocess, sys, os, zipfile, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
from vieneu import Vieneu
from google.colab import files
tts = Vieneu()
SCENES = ["Trên bảng giá Ai Phôn có một cái bẫy. Bạn đã từng dẫm chưa?", "Cái bẫy không nằm ở giá. Nó nằm ở cách các mức giá được xếp cạnh nhau.", "Giả sử bạn định mua Ai Phôn mười tám Prô, bản hai trăm năm mươi sáu gi ga, giá gần ba mươi chín triệu. Ngay bên cạnh là bản Prô Mắc, màn hình to hơn, chỉ đắt hơn ba triệu. Bạn nghĩ: thêm ba triệu thôi mà.", "Sang bước chọn bộ nhớ: lên năm trăm mười hai gi ga, thêm sáu triệu rưỡi. Mỗi bước bạn chỉ nhìn khoản chênh, nên lần nào cũng thấy đáng.", "Còn đây là cái bẫy chính: ở đầu bảng có bản hai tê ra bai, giá gần tám mươi mốt triệu. Đặt cạnh con số đó, bản bốn mươi tám triệu bỗng trông rất vừa phải. Giới nghiên cứu gọi đây là hiệu ứng thỏa hiệp: khi phân vân, người ta né hai đầu và chọn phương án ở giữa.", "Cộng lại: từ ba mươi chín triệu thành bốn mươi tám triệu rưỡi. Bạn đã trả thêm chín triệu rưỡi, gần một phần tư giá ban đầu.", "Lần sau nhìn bảng giá, hãy tự hỏi: nếu chỉ có một lựa chọn, mình có trả số tiền này không? Người bán giỏi không ép bạn mua đắt. Họ xếp các lựa chọn để bạn tự chọn."]
VOICES = {"mien-bac_Anh-Khoi": "Anh Khôi"}
t0 = time.time()
for folder, v in VOICES.items():
    os.makedirs(folder, exist_ok=True)
    for i, text in enumerate(SCENES, 1):
        tts.save(tts.infer(text, voice=v), f"{folder}/{i:02d}.wav")
        print(folder, i, "ok", round(time.time() - t0), "s", flush=True)
zname = "Case06_iPhone_voices.zip"
with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
    for folder in VOICES:
        for f in sorted(os.listdir(folder)):
            z.write(f"{folder}/{f}", f"{folder}/{f}")
print("ZIP_DONE", zname, os.path.getsize(zname), flush=True)
files.download(zname)
