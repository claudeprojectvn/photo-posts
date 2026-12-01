import subprocess, sys, os, zipfile, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
from vieneu import Vieneu
from google.colab import files
tts = Vieneu()
SCENES = ["Intel trả tới một nửa tiền quảng cáo cho các hãng máy tính. Để làm gì? Chuyện bắt đầu từ năm một nghìn chín trăm chín mươi mốt.", "Hồi đó, Intel đặt tên chip bằng số: hai tám sáu, ba tám sáu, bốn tám sáu. Người mua chỉ hỏi: máy ba tám sáu. Họ nhớ con số, không nhớ chữ Intel.", "Rồi AMD cũng bán chip mang tên ba tám sáu. Intel kiện, và thua. Năm một nghìn chín trăm chín mươi mốt, tòa án Mỹ cho rằng một con số quá chung chung, không thể giữ làm nhãn hiệu riêng.", "Cái tên người mua biết, giờ ai cũng dùng được. Intel cần một cái tên không ai lấy được: chính chữ Intel.", "Dennis Carter, trợ lý của tổng giám đốc Andy Grove, đề xuất: thôi thuyết phục hãng lắp máy. Hãy làm sao để chính người mua đòi chip Intel.", "Cách làm: hãng nào in dòng chữ Intel Inside trong quảng cáo, Intel trả tới một nửa chi phí quảng cáo đó.", "Hãng máy tính được quảng cáo với nửa giá. Intel thì có tên mình trong quảng cáo của cả ngành.", "Có người gọi đây là ném tiền qua cửa sổ. Intel vẫn chi hai trăm năm mươi triệu đô ban đầu. Hết năm một nghìn chín trăm chín mươi hai, hơn năm trăm hãng tham gia. Bảy mươi phần trăm quảng cáo đủ điều kiện có logo Intel.", "Rồi logo ấy theo lên chính chiếc máy: một miếng tem nhỏ, nằm đó nhiều năm, ngay chỗ người dùng đặt tay mỗi ngày.", "Cuối thập niên chín mươi, tạp chí Advertising Age gọi đây là chương trình quảng cáo hợp tác hiệu quả nhất lịch sử. Intel trả tiền để người mua gọi tên Intel trước tên hãng máy. Trong chuỗi giá trị, ai được khách gọi tên, người đó giữ giá."]
VOICES = {"mien-nam_Thai-Son": "Thái Sơn", "mien-bac_Anh-Khoi": "Anh Khôi"}
t0 = time.time()
for folder, v in VOICES.items():
    os.makedirs(folder, exist_ok=True)
    for i, text in enumerate(SCENES, 1):
        tts.save(tts.infer(text, voice=v), f"{folder}/{i:02d}.wav")
        print(folder, i, "ok", round(time.time() - t0), "s", flush=True)
    zname = f"Case03_{folder}.zip"
    with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(folder)):
            z.write(f"{folder}/{f}", f"{folder}/{f}")
    print("ZIP_DONE", zname, os.path.getsize(zname), flush=True)
    files.download(zname)
