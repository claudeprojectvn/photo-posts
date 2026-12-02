import subprocess, sys, os, zipfile, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
from vieneu import Vieneu
from google.colab import files
tts = Vieneu()
SCENES = ["Hãng Bi Oai Đi, từ một xưởng pin hai mươi người, đã vượt Tesla thế nào? Chuyện bắt đầu từ năm một nghìn chín trăm chín mươi lăm.", "Năm hai nghìn không trăm mười một, trên truyền hình Bloomberg, Elon Musk được hỏi về Bi Oai Đi. Ông bật cười: Anh đã thấy xe của họ chưa?", "Năm hai nghìn không trăm hai mươi lăm, Bi Oai Đi bán hai phẩy hai sáu triệu xe chạy hoàn toàn bằng điện. Tesla bán một phẩy sáu tư triệu.", "Bí quyết không nằm ở chiếc xe, mà ở cách xưởng pin ấy làm ra sản phẩm, từ ba mươi năm trước.", "Năm một nghìn chín trăm chín mươi lăm, kỹ sư Vương Truyền Phúc lập xưởng pin sạc ở Thâm Quyến, với khoảng hai mươi người. Thị trường pin khi đó nằm trong tay người Nhật.", "Người Nhật làm pin bằng dây chuyền tự động rất đắt. Ông Vương không đủ tiền mua.", "Ông tách từng việc của máy thành những thao tác tay đơn giản, kèm đồ gá rẻ tiền để công nhân làm chuẩn như máy. Giá thành chỉ bằng một phần nhỏ hàng Nhật.", "Năm hai nghìn không trăm linh ba, Bi Oai Đi mua lại một hãng ô tô quốc doanh sắp phá sản, và mang theo đúng cách làm đó: phần nào đắt nhất thì tự làm, từ pin, chip cho tới động cơ. Họ còn được tiếp sức bởi chính sách hỗ trợ xe điện mạnh tay của Trung Quốc.", "Năm hai nghìn không trăm hai mươi ba, chính Musk thừa nhận: xe của họ giờ rất cạnh tranh. Cuối năm đó, Bi Oai Đi lần đầu bán nhiều xe thuần điện hơn Tesla trong một quý.", "Chín tháng đầu năm hai nghìn không trăm hai mươi sáu, Bi Oai Đi bán hơn một phẩy sáu triệu xe thuần điện, Tesla khoảng một phẩy ba triệu. Khoảng cách đã lên hơn ba trăm nghìn xe. Bài học: không mua nổi cỗ máy, thì thiết kế lại quy trình."]
VOICES = {"mien-nam_Thai-Son": "Thái Sơn", "mien-bac_Anh-Khoi": "Anh Khôi"}
t0 = time.time()
for folder, v in VOICES.items():
    os.makedirs(folder, exist_ok=True)
    for i, text in enumerate(SCENES, 1):
        tts.save(tts.infer(text, voice=v), f"{folder}/{i:02d}.wav")
        print(folder, i, "ok", round(time.time() - t0), "s", flush=True)
zname = "Case04_BYD_voices.zip"
with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
    for folder in VOICES:
        for f in sorted(os.listdir(folder)):
            z.write(f"{folder}/{f}", f"{folder}/{f}")
print("ZIP_DONE", zname, os.path.getsize(zname), flush=True)
files.download(zname)
