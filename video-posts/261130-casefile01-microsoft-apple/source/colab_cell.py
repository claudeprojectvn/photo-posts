import subprocess, sys, os, zipfile, time
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vieneu"], check=True)
from vieneu import Vieneu
tts = Vieneu()
presets = tts.list_preset_voices()
print("PRESETS:", presets)
SCENES = ["Năm một nghìn chín trăm chín mươi bảy, Microsoft bỏ một trăm năm mươi triệu đô cứu Apple, đối thủ lớn nhất của mình. Họ đã làm điều đó như thế nào?", "Lúc đó Apple vừa lỗ hơn một tỷ đô. Steve Jobs sau này kể: công ty chỉ còn cách vỡ nợ chừng chín mươi ngày.", "Nhưng Apple vẫn còn hơn một tỷ đô tiền mặt. Một trăm năm mươi triệu chưa bằng một phần sáu. Tiền không phải thứ cứu Apple.", "Thứ cứu Apple nằm ở mấy dòng điều khoản không ai đọc.", "Apple đang cầm một vụ kiện: cáo buộc mã QuickTime bị dùng trong phần mềm video của Windows, có thể đòi hàng tỷ đô. Bill Gates đáp trả: dọa ngừng làm Office cho Mac.", "Mất Office, máy Mac mất lý do để dân văn phòng mua. Đó là điểm yếu chết người của Apple.", "Nhưng Microsoft cũng sợ. Họ đang bị soi về độc quyền. Apple mà chết, Microsoft mất luôn đối thủ duy nhất để chỉ vào và nói: thị trường vẫn còn cạnh tranh.", "Thế là hai bên đổi chác. Apple bỏ các vụ kiện, đặt Internet Explorer làm trình duyệt mặc định. Microsoft cam kết làm Office cho Mac ít nhất năm năm. Còn một trăm năm mươi triệu? Chỉ là cổ phiếu không có quyền biểu quyết.", "Ngày sáu tháng tám năm một nghìn chín trăm chín mươi bảy, gương mặt Bill Gates hiện lên màn hình khổng lồ. Khán giả la ó. Jobs nói: chúng ta phải bỏ ý nghĩ rằng Apple muốn thắng thì Microsoft phải thua.", "Một năm sau, Apple lãi ba trăm lẻ chín triệu đô. Bài học: khi đàm phán, đừng hỏi mình có gì. Hãy hỏi: vì sao đối phương không thể bỏ đi."]
MAIN = "Thái Sơn"
SAMPLES = ["Mạnh Dũng", "Quang Sơn", "Xuân Vĩnh", "Phạm Tuyên", "Minh Đức", "Thanh Bình"]
os.makedirs("voice", exist_ok=True)
t0 = time.time()
for i, text in enumerate(SCENES, 1):
    tts.save(tts.infer(text, voice=MAIN), f"voice/{i:02d}.wav")
    print("scene", i, "ok", round(time.time() - t0), "s", flush=True)
for v in SAMPLES:
    try:
        tts.save(tts.infer(SCENES[0], voice=v), f"voice/sample_{v.replace(' ', '_')}.wav")
        print("sample", v, "ok", flush=True)
    except Exception as e:
        print("sample", v, "skip", e)
with zipfile.ZipFile("CaseFile01_voice.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir("voice")):
        z.write("voice/" + f, f)
print("ZIP_DONE", os.path.getsize("CaseFile01_voice.zip"))
