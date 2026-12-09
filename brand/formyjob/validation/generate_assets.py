from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT

NAVY = "#0B1F3A"
BLUE = "#2F6FED"
CYAN = "#35C6B5"
LIGHT_BLUE = "#78A4FF"
WHITE = "#FFFFFF"
INK = "#14233B"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]
    if bold:
        candidates = [candidates[1], candidates[3], candidates[0], candidates[2]]
    else:
        candidates = [candidates[0], candidates[2], candidates[1], candidates[3]]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def draw_symbol(draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: float,
                background: str = NAVY, foreground: str = WHITE):
    s = scale
    draw.rounded_rectangle(
        (cx - 256*s, cy - 256*s, cx + 256*s, cy + 256*s),
        radius=int(96*s),
        fill=background,
    )
    line = int(24*s)
    node = int(58*s)
    x1, y1 = int(cx-92*s), int(cy)
    x2, y2 = int(cx), int(cy-92*s)
    x3, y3 = int(cx+92*s), int(cy)
    x4, y4 = int(cx), int(cy+92*s)
    draw.line((x1+node, cy, cx+92*s-node, cy), fill=LIGHT_BLUE, width=line)
    draw.line((cx, y2+node, cx, cy+92*s-node), fill=LIGHT_BLUE, width=line)
    draw.ellipse((x1-node, y1-node, x1+node, y1+node), fill=foreground)
    draw.ellipse((x2-node, y2-node, x2+node, y2+node), fill=BLUE)
    draw.ellipse((x3-node, y3-node, x3+node, y3+node), fill=CYAN)
    draw.ellipse((x4-node, y4-node, x4+node, y4+node), fill=foreground)
    inner = int(38*s)
    draw.ellipse((cx-inner, y4-inner, cx+inner, y4+inner), fill="#18375F")
    draw.line((cx-27*s, cy+92*s, cx-11*s, cy+108*s, cx+21*s, cy+72*s),
              fill=foreground, width=int(12*s), joint="curve")


def draw_horizontal_logo(size=(1440, 320), dark=False):
    image = Image.new("RGBA", size, (11, 31, 58, 255) if dark else (255, 255, 255, 0))
    draw = ImageDraw.Draw(image)
    symbol_size = 240
    symbol = Image.new("RGBA", (512, 512), (0,0,0,0))
    sd = ImageDraw.Draw(symbol)
    draw_symbol(sd, 256, 256, 1.0, WHITE if dark else NAVY, NAVY if dark else WHITE)
    symbol = symbol.resize((symbol_size, symbol_size), Image.Resampling.LANCZOS)
    image.alpha_composite(symbol, (40, 40))
    name_font = font(150, True)
    text_color = WHITE if dark else INK
    draw = ImageDraw.Draw(image)
    draw.text((330, 72), "FormyJob", font=name_font, fill=text_color, stroke_width=0)
    return image


def ensure_dirs():
    for path in [
        OUT/"logo/png",
        OUT/"website/favicon",
        OUT/"website/icons",
        OUT/"website/social",
        OUT/"android/foreground",
        OUT/"android/background",
        OUT/"android/monochrome",
        OUT/"android/previews",
        OUT/"presentation",
        OUT/"validation",
    ]:
        path.mkdir(parents=True, exist_ok=True)


def save_web_assets():
    favicon_dir = OUT/"website/favicon"
    symbol = Image.new("RGBA", (512, 512), (0,0,0,0))
    d = ImageDraw.Draw(symbol)
    draw_symbol(d, 256, 256, 1.0)
    symbol.save(favicon_dir/"favicon-512.png")

    for size in (16, 32, 48, 180, 192, 512):
        resized = symbol.resize((size, size), Image.Resampling.LANCZOS)
        name = "apple-touch-icon.png" if size == 180 else f"icon-{size}.png"
        resized.save(favicon_dir/name)
    symbol.resize((64,64), Image.Resampling.LANCZOS).save(
        favicon_dir/"favicon.ico", format="ICO", sizes=[(16,16),(32,32),(48,48),(64,64)]
    )

    icons = OUT/"website/icons"
    for size in (192, 512):
        symbol.resize((size,size), Image.Resampling.LANCZOS).save(icons/f"formyjob-{size}.png")

    social = OUT/"website/social"
    og = Image.new("RGB", (1200,630), "#0B1F3A")
    draw = ImageDraw.Draw(og)
    mark = Image.new("RGBA",(512,512),(0,0,0,0))
    md = ImageDraw.Draw(mark)
    draw_symbol(md,256,256,1.0,WHITE,NAVY)
    mark=mark.resize((300,300),Image.Resampling.LANCZOS)
    og.paste(mark,(80,165),mark)
    draw = ImageDraw.Draw(og)
    draw.text((430,190),"FormyJob",font=font(82,True),fill=WHITE)
    draw.text((430,290),"Atur pekerjaan. Jaga tindak lanjut.",font=font(36),fill="#78A4FF")
    draw.text((430,350),"Work & business management",font=font(30),fill=WHITE)
    draw.rounded_rectangle((430,430,770,510),radius=18,fill=BLUE)
    draw.text((470,450),"app.formyjob.my.id",font=font(29,True),fill=WHITE)
    og.save(social/"formyjob-og-1200x630.png")
    og.save(social/"formyjob-social-preview.png")


def save_logo_assets():
    logo = OUT/"logo/png"
    draw_horizontal_logo().save(logo/"formyjob-horizontal-light.png")
    draw_horizontal_logo(dark=True).save(logo/"formyjob-horizontal-dark.png")

    stacked = Image.new("RGBA",(560,660), (255,255,255,0))
    sd = ImageDraw.Draw(stacked)
    sd.rounded_rectangle((160,20,400,260),radius=48,fill=NAVY)
    mini = Image.new("RGBA",(512,512),(0,0,0,0))
    md=ImageDraw.Draw(mini)
    draw_symbol(md,256,256,1.0)
    mini=mini.resize((240,240),Image.Resampling.LANCZOS)
    stacked.alpha_composite(mini,(160,20))
    sd=ImageDraw.Draw(stacked)
    sd.text((280,330),"FormyJob",font=font(82,True),fill=INK,anchor="ma")
    sd.text((280,430),"ORGANIZE WORK",font=font(28,True),fill="#5E6B7E",anchor="ma")
    stacked.save(logo/"formyjob-stacked.png")

    symbol = Image.new("RGBA",(1024,1024),(0,0,0,0))
    sd=ImageDraw.Draw(symbol)
    draw_symbol(sd,512,512,2.0)
    symbol.save(logo/"formyjob-symbol.png")

    mono=Image.new("RGBA",(1024,1024),(0,0,0,0))
    md=ImageDraw.Draw(mono)
    md.rounded_rectangle((0,0,1024,1024),radius=192,fill=INK)
    md.line((184,512,840,512),fill=WHITE,width=48)
    md.line((512,184,512,840),fill=WHITE,width=48)
    for point in [(184,512),(512,184),(840,512),(512,840)]:
        md.ellipse((point[0]-116,point[1]-116,point[0]+116,point[1]+116),fill=WHITE)
    md.ellipse((396,724,628,956),fill=INK)
    md.line((448,840,496,888,580,792),fill=WHITE,width=24,joint="curve")
    mono.save(logo/"formyjob-monochrome.png")


def save_android_assets():
    foreground_dir = OUT/"android/foreground"
    background_dir = OUT/"android/background"
    monochrome_dir = OUT/"android/monochrome"
    preview_dir = OUT/"android/previews"

    for size in (48,72,96,144,192):
        fg=Image.new("RGBA",(108,108),(0,0,0,0))
        fd=ImageDraw.Draw(fg)
        fd.rounded_rectangle((18,18,90,90),radius=18,fill=NAVY)
        fd.line((34,54,74,54),fill=LIGHT_BLUE,width=5)
        fd.line((54,34,54,74),fill=LIGHT_BLUE,width=5)
        fd.ellipse((34-10,54-10,34+10,54+10),fill=WHITE)
        fd.ellipse((54-10,34-10,54+10,34+10),fill=BLUE)
        fd.ellipse((74-10,54-10,74+10,54+10),fill=CYAN)
        fd.ellipse((54-10,74-10,54+10,74+10),fill=WHITE)
        fd.ellipse((54-5,74-5,54+5,74+5),fill=INK)
        fg.resize((size,size),Image.Resampling.LANCZOS).save(foreground_dir/f"foreground-{size}.png")

    bg=Image.new("RGBA",(108,108),NAVY)
    bg.save(background_dir/"background-108.png")
    bg.resize((512,512),Image.Resampling.LANCZOS).save(background_dir/"background-512.png")

    mc=Image.new("RGBA",(108,108),(0,0,0,0))
    mcd=ImageDraw.Draw(mc)
    mcd.rounded_rectangle((18,18,90,90),radius=18,fill=INK)
    mcd.line((34,54,74,54),fill=WHITE,width=5)
    mcd.line((54,34,54,74),fill=WHITE,width=5)
    for point in [(34,54),(54,34),(74,54),(54,74)]:
        mcd.ellipse((point[0]-10,point[1]-10,point[0]+10,point[1]+10),fill=WHITE)
    mc.resize((512,512),Image.Resampling.LANCZOS).save(monochrome_dir/"monochrome-512.png")

    density_sizes = {
        "mdpi": 48,
        "hdpi": 72,
        "xhdpi": 96,
        "xxhdpi": 144,
        "xxxhdpi": 192,
    }
    for density, size in density_sizes.items():
        fg = Image.open(foreground_dir/f"foreground-{size}.png").convert("RGBA")
        fg.save(foreground_dir/f"foreground-{density}.png")
        mc.resize((size,size),Image.Resampling.LANCZOS).save(
            monochrome_dir/f"monochrome-{density}.png"
        )

    for name,background in [("light","#EEF3FA"),("dark","#071827")]:
        preview=Image.new("RGB",(800,500),background)
        pd=ImageDraw.Draw(preview)
        pd.text((40,30),"FormyJob Android Launcher",font=font(34,True),fill=INK if name=="light" else WHITE)
        icon=Image.new("RGBA",(420,420),(0,0,0,0))
        idr=ImageDraw.Draw(icon)
        idr.rounded_rectangle((54,54,366,366),radius=72,fill=NAVY)
        idr.line((110,210,310,210),fill=LIGHT_BLUE,width=20)
        idr.line((210,110,210,310),fill=LIGHT_BLUE,width=20)
        for point,color in [((110,210),WHITE),((210,110),BLUE),((310,210),CYAN),((210,310),WHITE)]:
            idr.ellipse((point[0]-38,point[1]-38,point[0]+38,point[1]+38),fill=color)
        idr.ellipse((172,272,248,348),fill=INK)
        preview.paste(icon,(190,80),icon)
        preview.save(preview_dir/f"formyjob-launcher-{name}.png")


def save_presentation():
    presentation=Image.new("RGB",(1600,900),"#F7F9FC")
    d=ImageDraw.Draw(presentation)
    d.rectangle((0,0,1600,220),fill=NAVY)
    d.text((80,70),"FormyJob Brand System",font=font(72,True),fill=WHITE)
    d.text((80,150),"Work & business management",font=font(32),fill=LIGHT_BLUE)

    mark=Image.new("RGBA",(512,512),(0,0,0,0))
    md=ImageDraw.Draw(mark)
    draw_symbol(md,256,256,1.0)
    mark=mark.resize((260,260),Image.Resampling.LANCZOS)
    presentation.paste(mark,(80,300),mark)
    d=ImageDraw.Draw(presentation)
    d.text((380,310),"FormyJob",font=font(64,True),fill=INK)
    d.text((380,390),"Atur pekerjaan. Jaga tindak lanjut.",font=font(34),fill="#5E6B7E")

    colors=[("#2F6FED","PRIMARY"),("#35C6B5","ACCENT"),("#0B1F3A","NAVY"),("#F7F9FC","BACKGROUND")]
    x=380
    for color,label in colors:
        d.rounded_rectangle((x,500,x+180,650),radius=24,fill=color,outline="#DCE3EC",width=2)
        d.text((x,670),label,font=font(20,True),fill=INK)
        d.text((x,700),color,font=font(18),fill="#5E6B7E")
        x+=230

    d.text((1180,300),"App Icon",font=font(26,True),fill=INK)
    icon=mark.resize((220,220),Image.Resampling.LANCZOS)
    presentation.paste(icon,(1180,350),icon)
    d.text((1180,610),"app.formyjob.my.id",font=font(22,True),fill="#5E6B7E")
    presentation.save(OUT/"presentation/formyjob-brand-presentation.png")
    presentation.save(OUT/"presentation/formyjob-brand-presentation-preview.png")


ensure_dirs()
save_logo_assets()
save_web_assets()
save_android_assets()
save_presentation()
