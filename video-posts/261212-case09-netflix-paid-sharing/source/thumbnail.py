from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
RED=(187,26,18);BG=(11,11,11);DG=(48,48,48);MG=(138,138,138);LG=(214,214,214);WH=(255,255,255)
P='/usr/share/fonts/opentype/inter/'
def F(k,s): return ImageFont.truetype(P+{'b':'InterDisplay-Black.otf','x':'Inter-ExtraBold.otf','m':'Inter-Medium.otf'}[k],s)
def T(d,y,s,size,col=WH,k='b',x=540):
    while d.textlength(s,font=F(k,size))>920: size-=2
    d.text((x,y),s,font=F(k,size),fill=col,anchor='mm')
def block(d,y,s,size,bg=RED,fg=WH):
    while d.textlength(s,font=F('b',size))>860: size-=2
    w=d.textlength(s,font=F('b',size))
    d.rectangle((540-w/2-30,y-size*.66,540+w/2+30,y+size*.66),fill=bg); T(d,y,s,size,fg)
def base(banner=True):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    d.rectangle((72,238,84,320),fill=RED)
    d.text((104,236),"CASE #09",font=F('x',38),fill=WH);d.text((104,284),"Netflix, 2022–2024",font=F('m',30),fill=MG)
    if banner: T(d,390,"SIẾT XEM KÉ, KHÁCH CÓ BỎ?",42)
    return im,d
def sub(d,*ls):
    for i,l in enumerate(ls): T(d,1335+i*74,l,50,WH,'x')
def src(d,s): T(d,1225,s,26,MG,'m')

def cover(v):
    im,d=base(False)
    if v=='A':
        block(d,640,"NETFLIX",110,WH,BG);block(d,860,"CẤM DÙNG CHUNG",100);T(d,1060,"KHÁCH CÓ BỎ ĐI?",80,LG)
    if v=='B':
        block(d,600,"NETFLIX",110,WH,BG);T(d,780,"SIẾT",130);block(d,980,"100 TRIỆU",170);T(d,1180,"NHÀ XEM KÉ",110);T(d,1330,"Khách có bỏ đi không?",54,LG,'x');T(d,1420,"Chuyện bắt đầu từ năm 2022",36,MG,'m')
    if v=='C':
        T(d,620,"TỪNG KHEN",110);block(d,800,"NETFLIX",110,WH,BG);T(d,980,"GIỜ LẠI",100);block(d,1160,"THU TIỀN",160);T(d,1330,"chuyện dùng chung mật khẩu",46,LG,'x')
    return im

def s2():
    im,d=base();T(d,560,"NĂM 2017",60,MG)
    d.rectangle((110,680,970,1060),outline=DG,width=4)
    T(d,780,"NETFLIX",56);T(d,880,"“Love is sharing",72);T(d,965,"a password.”",72)
    src(d,"Nguồn: Netflix đăng ngày 10/3/2017");sub(d,"Chính Netflix từng viết:","yêu là chia sẻ mật khẩu.");return im
def s3():
    im,d=base();T(d,560,"QUÝ 1/2022",60,MG);T(d,800,"−200.000",190,RED);T(d,960,"THUÊ BAO",80)
    T(d,1080,"Lần giảm đầu tiên sau hơn 10 năm",40,LG,'x');src(d,"Nguồn: báo cáo Q1/2022 của Netflix");sub(d,"5 năm sau, họ mất","200.000 thuê bao.");return im
def s4():
    im,d=base()
    d.line([(120,620),(300,590),(470,640),(560,625),(640,1010),(960,1050)],fill=WH,width=10)
    d.line([(560,625),(640,1010)],fill=RED,width=20);block(d,1140,"−35% TRONG 1 NGÀY",66)
    src(d,"Phiên 20/4/2022 · nguồn: CNBC · đồ thị minh họa");sub(d,"Cổ phiếu rơi 35%","chỉ trong 1 ngày.");return im
def s5():
    im,d=base()
    d.rectangle((130,520,520,1090),fill=LG);d.rectangle((560,833,950,1090),fill=RED)
    T(d,700,"222",130,BG,x=325);T(d,810,"TRIỆU NHÀ",44,BG,x=325);T(d,880,"trả tiền",40,BG,'x',x=325)
    T(d,920,"100+",110,WH,x=755);T(d,1010,"TRIỆU XEM KÉ",40,WH,x=755)
    src(d,"Nguồn: thư cổ đông Q1/2022 (ước tính của Netflix)");sub(d,"222 triệu nhà trả tiền,","hơn 100 triệu nhà xem ké.");return im
def s6():
    im,d=base();T(d,600,"CÁCH GIÚP NETFLIX LAN NHANH",50,LG)
    T(d,700,"↓",100,MG,'x');block(d,850,"CHỖ RÒ DOANH THU",72)
    T(d,1020,"CẤM THẲNG?",80);T(d,1110,"Dễ mất luôn khách.",44,MG,'x');sub(d,"Thứ giúp họ lớn","giờ làm họ mất tiền.");return im
def s7():
    im,d=base();T(d,540,"THÁNG 5/2023",70);T(d,620,"hơn 100 nước",44,MG,'x')
    for i,(a,b) in enumerate([("Cùng nhà","dùng như cũ"),("Khác nhà","tự mua gói riêng"),("Hoặc","chủ trả thêm (tùy nước)")]):
        y=720+i*130;d.rectangle((110,y,970,y+105),fill=(26,26,26));d.rectangle((110,y,124,y+105),fill=RED)
        d.text((160,y+52),a,font=F('x',42),fill=WH,anchor='lm');d.text((940,y+52),b,font=F('m',38),fill=LG,anchor='rm')
    T(d,1145,"VIỆT NAM: CUỐI THÁNG 7/2023",46,RED);src(d,"Nguồn: thư cổ đông Q2/2023; MoMo");sub(d,"Muốn xem tiếp thì","phải trả tiền.");return im
def s8():
    im,d=base();T(d,560,"KẾT QUẢ ĐỢT ĐẦU",56,MG)
    T(d,720,"ĐĂNG KÝ MỚI",80);T(d,840,">",150,RED);T(d,970,"HỦY GÓI",80,MG)
    block(d,1110,"DOANH THU TĂNG Ở MỌI KHU VỰC",44);src(d,"Nguồn: thư cổ đông Q2/2023");sub(d,"Người đăng ký mới","nhiều hơn người hủy.");return im
def s9():
    im,d=base()
    for i,(y,v,l) in enumerate([("2022",230.75,"231"),("2023",260.28,"260"),("2024",301.63,"302")]):
        x=170+i*270;h=v*1.7;d.rectangle((x,1090-h,x+200,1090),fill=RED if i==2 else MG)
        T(d,1090-h-45,l,70,x=x+100);T(d,1130,"cuối "+y,34,LG,'x',x=x+100)
    T(d,480,"THUÊ BAO (TRIỆU)",48,LG)
    T(d,1180,"Không chỉ nhờ siết: còn gói quảng cáo, phim mới",30,LG,'x');src(d,"Nguồn: thư cổ đông Q4/2023, Q4/2024");sub(d,"2 năm sau: từ 231 triệu","lên hơn 300 triệu.");return im
def s10():
    im,d=base();T(d,640,"NGƯỜI XEM KÉ",90,MG);T(d,780,"không hẳn là",56,LG,'x')
    T(d,890,"KHÁCH ĐÃ MẤT",90);block(d,1070,"CHƯA ĐƯỢC MỜI TRẢ TIỀN",62);return im

def sheet(frames,labels,cols,out,cw=360):
    ch=cw*16//9;rows=(len(frames)+cols-1)//cols
    S=Image.new('RGB',(cols*(cw+16)+16,rows*(ch+60)+16),(70,70,70));d=ImageDraw.Draw(S)
    for i,(f,l) in enumerate(zip(frames,labels)):
        x=16+(i%cols)*(cw+16);y=16+(i//cols)*(ch+60)
        d.text((x,y+4),l,font=F('x',26),fill=WH);S.paste(f.resize((cw,ch),Image.LANCZOS),(x,y+44))
    S.save(out)
sheet([cover(v) for v in 'ABC'],['Bìa A','Bìa B (đề xuất)','Bìa C'],3,'netflix_case09_bia.png')
sheet([cover('B'),s2(),s3(),s4(),s5(),s6(),s7(),s8(),s9(),s10()],
 ['1 · 0–6s','2 · 6–13s','3 · 13–21s','4 · 21–28s','5 · 28–37s','6 · 37–45s','7 · 45–56s','8 · 56–64s','9 · 64–75s','10 · 75–84s'],5,'netflix_case09_storyboard.png')
