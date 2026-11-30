import subprocess, sys, os, zipfile, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
from vieneu import Vieneu
from google.colab import files
tts = Vieneu()
SCENES = ["Starbucks bán cà phê, hay đang làm ngân hàng?", "Ba mươi sáu triệu người Mỹ dùng chương trình thành viên Starbucks Rewards. Họ chiếm gần sáu mươi phần trăm số tiền khách trả tại các cửa hàng Starbucks tự vận hành ở Mỹ.", "Nhưng điều đáng chú ý không phải ly cà phê, mà là họ trả tiền trước. Chỉ riêng quý ba năm hai nghìn không trăm hai mươi sáu, khách ở Mỹ đã nạp hơn ba tỷ một trăm triệu đô vào thẻ và app.", "Vậy số tiền đó nằm ở đâu, trước khi bạn kịp uống?", "Cuối năm tài chính hai nghìn không trăm hai mươi sáu, Starbucks đang giữ gần một tỷ bảy trăm triệu đô tiền nạp sẵn và điểm thưởng chưa dùng. Chưa ly nào được giao.", "Gửi ngân hàng, bạn được trả lãi, có bảo hiểm tiền gửi, muốn rút lúc nào cũng được. Nạp vào Starbucks thì không lãi, không bảo hiểm, không đổi lại thành tiền mặt. Điều khoản thẻ ghi rõ như vậy.", "Vậy Starbucks trả lãi bằng gì? Nạp năm mươi đô, bạn được tặng hai mươi lăm sao, đủ để thêm một shot espresso.", "Có những đồng tiền không bao giờ được tiêu: thẻ quà tặng bị quên, số dư lẻ còn sót. Năm tài chính hai nghìn không trăm hai mươi lăm, phần này lên tới hai trăm hai mươi hai triệu đô. Starbucks ghi thẳng vào doanh thu, mà không phải pha ly nào.", "Tiền vào trước. Hàng giao sau. Phần không ai dùng thành doanh thu. Một nguồn vốn không lãi suất, nằm sẵn trong túi khách hàng.", "Starbucks bán cà phê. Nhưng họ hiểu rõ mình còn đang làm một việc khác: giữ tiền của khách. Bài học: hãy biết mình thực sự đang kinh doanh ngành gì."]
VOICES = {"mien-nam_Thai-Son": "Thái Sơn", "mien-bac_Anh-Khoi": "Anh Khôi"}
t0 = time.time()
for folder, v in VOICES.items():
    os.makedirs(folder, exist_ok=True)
    for i, text in enumerate(SCENES, 1):
        tts.save(tts.infer(text, voice=v), f"{folder}/{i:02d}.wav")
        print(folder, i, "ok", round(time.time() - t0), "s", flush=True)
    zname = f"Case02_{folder}.zip"
    with zipfile.ZipFile(zname, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(folder)):
            z.write(f"{folder}/{f}", f"{folder}/{f}")
    print("ZIP_DONE", zname, os.path.getsize(zname), flush=True)
    files.download(zname)
