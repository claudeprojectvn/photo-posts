import subprocess, sys, os, zipfile, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
from vieneu import Vieneu
from google.colab import files
tts = Vieneu()
SCENES = ["Hãng Ê Bi En Bi tăng gấp đôi doanh thu chỉ sau một tuần, nhờ một cái máy ảnh thuê.", "Năm hai nghìn không trăm lẻ chín, doanh thu Ê Bi En Bi chỉ khoảng hai trăm đô một tuần, và đứng yên suốt tám tháng.", "Nhìn kỹ các tin đăng ở Niu Yooc, một thứ lộ ra: ảnh quá tệ. Giô Ghe Bi A sau này kể, toàn ảnh chụp bằng điện thoại, trông như ảnh rao vặt.", "Khách phải trả tiền để ngủ nhà người lạ, mà chỉ có vài tấm ảnh mờ để tin.", "Họ vào Oai Com Bi Nây Tơ. Nhà đầu tư Pôn Gờ Ra Hem gợi ý một cách chẳng giống công nghệ chút nào: tới Niu Yooc, thuê máy ảnh, chụp lại cho từng chủ nhà.", "Bờ Rai An Chét Ki và Giô Ghe Bi A bay tới Niu Yooc, gặp từng chủ nhà và tự tay chụp lại căn hộ.", "Một tuần sau, doanh thu lên bốn trăm đô một tuần. Con số nhỏ, nhưng là lần tăng đầu tiên sau hơn tám tháng.", "Họ không dừng ở đó. Năm hai nghìn không trăm mười một, Ê Bi En Bi ra chương trình chụp ảnh chuyên nghiệp miễn phí cho chủ nhà, với hơn một nghìn nhiếp ảnh gia tự do.", "Theo Ê Bi En Bi công bố, căn có ảnh chuyên nghiệp được đặt nhiều gấp hai phẩy năm lần.", "Khi khách không kiểm chứng được thứ sắp mua, đừng thêm tính năng. Hãy thêm bằng chứng, và bắt đầu bằng việc tự tay làm."]
VOICES = {"mien-bac_Anh-Khoi": "Anh Khôi"}
t0 = time.time()
for folder, v in VOICES.items():
    os.makedirs(folder, exist_ok=True)
    for i, text in enumerate(SCENES, 1):
        tts.save(tts.infer(text, voice=v), f"{folder}/{i:02d}.wav")
        print(folder, i, "ok", round(time.time() - t0), "s", flush=True)
zname = "Case08_Airbnb_voices.zip"
with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
    for folder in VOICES:
        for f in sorted(os.listdir(folder)):
            z.write(f"{folder}/{f}", f"{folder}/{f}")
print("ZIP_DONE", zname, os.path.getsize(zname), flush=True)
files.download(zname)
