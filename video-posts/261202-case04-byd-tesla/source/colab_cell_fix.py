import subprocess, sys, os
if not os.path.exists("Case04_fix.zip"):
    if "tts" not in globals():
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
        from vieneu import Vieneu
        tts = Vieneu()
    from google.colab import files
    import os, zipfile
    os.makedirs("fix", exist_ok=True)
    ITEMS = {"01": "Hãng Bi Oai Đi, từ một xưởng pin hai mươi người, đã vượt Tesla thế nào? Chuyện bắt đầu từ năm một nghìn chín trăm chín mươi lăm.", "03": "Năm hai nghìn không trăm hai mươi lăm, Bi Oai Đi bán hai phẩy hai sáu triệu xe chạy hoàn toàn bằng điện. Tesla bán một phẩy sáu tư triệu.", "04": "Bí quyết không nằm ở chiếc xe, mà ở cách xưởng pin ấy làm ra sản phẩm, từ ba mươi năm trước.", "06": "Người Nhật làm pin bằng dây chuyền tự động rất đắt. Ông Vương không đủ tiền mua.", "08": "Năm hai nghìn không trăm linh ba, Bi Oai Đi mua lại một hãng ô tô quốc doanh sắp phá sản, và mang theo đúng cách làm đó: phần nào đắt nhất thì tự làm, từ pin, chip cho tới động cơ. Họ còn được tiếp sức bởi chính sách hỗ trợ xe điện mạnh tay của Trung Quốc.", "09": "Năm hai nghìn không trăm hai mươi ba, chính Musk thừa nhận: xe của họ giờ rất cạnh tranh. Cuối năm đó, Bi Oai Đi lần đầu bán nhiều xe thuần điện hơn Tesla trong một quý.", "10": "Chín tháng đầu năm hai nghìn không trăm hai mươi sáu, Bi Oai Đi bán hơn một phẩy sáu triệu xe thuần điện, Tesla khoảng một phẩy ba triệu. Khoảng cách đã lên hơn ba trăm nghìn xe. Bài học: không mua nổi cỗ máy, thì thiết kế lại quy trình."}
    for k, text in ITEMS.items():
        tts.save(tts.infer(text, voice="Thái Sơn"), f"fix/{k}_A.wav")
        tts.save(tts.infer("… " + text, voice="Thái Sơn"), f"fix/{k}_B.wav")
        print(k, "ok", flush=True)
    with zipfile.ZipFile("Case04_fix.zip", "w") as z:
        for f in sorted(os.listdir("fix")): z.write(f"fix/{f}", f)
    print("ZIP_DONE", flush=True)

from google.colab import files
files.download("Case04_fix.zip")
