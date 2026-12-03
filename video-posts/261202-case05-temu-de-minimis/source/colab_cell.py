import subprocess, sys, os, zipfile, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
from vieneu import Vieneu
from google.colab import files
tts = Vieneu()
SCENES = ["Một điều luật làm sụp đổ cả một đế chế thương mại điện tử ở Mỹ như thế nào? Chuyện xảy ra năm hai nghìn không trăm hai mươi lăm.", "Đó là Tê Mu, sàn bán hàng giá rẻ của Trung Quốc. Bao năm nay, hàng trị giá dưới tám trăm đô gửi vào Mỹ được miễn thuế.", "Riêng năm hai nghìn không trăm hai mươi bốn, có hơn một phẩy ba sáu tỷ gói hàng như vậy vào Mỹ.", "Tê Mu gửi thẳng từng gói hàng từ Trung Quốc tới tay người mua, nhờ vậy giữ được giá rất rẻ.", "Ngày hai tháng Năm, điều luật ấy hết hiệu lực với hàng Trung Quốc. Ngày hai mươi chín tháng Tám, nó hết với cả thế giới.", "Tê Mu ngừng gửi hàng thẳng từ Trung Quốc, chuyển sang bán từ kho trong nước Mỹ.", "Tháng Năm, tiền quảng cáo của Tê Mu ở Mỹ giảm chín mươi lăm phần trăm so với cùng kỳ. Số người dùng mỗi ngày giảm hơn một nửa so với tháng Ba.", "Một năm trước, Tê Mu thường nằm trong top ba bảng xếp hạng ứng dụng ở Mỹ. Tháng Năm, hạng trung bình tụt xuống một trăm ba mươi hai.", "Cùng năm đó, Việt Nam cũng thu hẹp ưu đãi này. Từ ngày mười tám tháng Hai, hàng nhập dưới một triệu đồng gửi chuyển phát nhanh phải chịu thuế giá trị gia tăng. Trước đó, mỗi ngày có khoảng bốn đến năm triệu đơn nhỏ từ Trung Quốc về Việt Nam.", "Hai thị trường, cùng một năm, cùng thu hẹp miễn thuế cho hàng nhỏ. Bài học: mô hình dựa vào một điều luật, chỉ sống được đến khi điều luật đổi."]
VOICES = {"mien-bac_Anh-Khoi": "Anh Khôi"}
t0 = time.time()
for folder, v in VOICES.items():
    os.makedirs(folder, exist_ok=True)
    for i, text in enumerate(SCENES, 1):
        tts.save(tts.infer(text, voice=v), f"{folder}/{i:02d}.wav")
        print(folder, i, "ok", round(time.time() - t0), "s", flush=True)
zname = "Case05_Temu_voices.zip"
with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
    for folder in VOICES:
        for f in sorted(os.listdir(folder)):
            z.write(f"{folder}/{f}", f"{folder}/{f}")
print("ZIP_DONE", zname, os.path.getsize(zname), flush=True)
files.download(zname)
