# -*- coding: utf-8 -*-
"""生成模拟界面截图，仅用于验证文档链路，不包含任何真实数据。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "books", "etatrade", "images")
FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"

def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)

def win(w, h, title):
    img = Image.new("RGB", (w, h), "#f3f5f8")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 44], fill="#2b5797")
    d.text((16, 9), title, font=font(18, True), fill="white")
    return img, d

def button(d, x, y, text, primary=False):
    f = font(14)
    tw = d.textlength(text, font=f)
    d.rectangle([x, y, x + tw + 28, y + 34], fill="#2b5797" if primary else "#e4e9f0", outline="#2b5797" if primary else "#b8c2d0")
    d.text((x + 14, y + 7), text, font=f, fill="white" if primary else "#222")

def input_box(d, x, y, w, text=""):
    d.rectangle([x, y, x + w, y + 34], fill="white", outline="#b8c2d0")
    if text:
        d.text((x + 10, y + 7), text, font=font(14), fill="#333")

def mark(d, cx, cy, n):
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill="#d92b2b")
    d.text((cx - 6, cy - 11), str(n), font=font(16, True), fill="white")

def box(d, xy, width=3):
    d.rectangle(xy, outline="#d92b2b", width=width)

def save(img, rel):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p, optimize=True)
    print("saved", rel)

# ---------- 登录界面 ----------
img, d = win(720, 520, "EtaTrade 登录")
d.text((260, 80), "EtaTrade 交易客户端", font=font(24, True), fill="#2b5797")
d.text((160, 150), "站点", font=font(14))
input_box(d, 260, 144, 300, "模拟站点 - 测试环境")
d.text((160, 210), "用户名", font=font(14))
input_box(d, 260, 204, 300, "demo_user")
d.text((160, 270), "密码", font=font(14))
input_box(d, 260, 264, 300, "********")
d.rectangle([260, 320, 280, 340], outline="#888", width=2)
d.text((288, 318), "记住密码", font=font(13), fill="#555")
button(d, 260, 380, "登录", primary=True)
button(d, 400, 380, "取消")
box(d, [252, 136, 568, 186]); mark(d, 600, 160, 1)
box(d, [252, 196, 568, 246]); mark(d, 600, 220, 2)
box(d, [252, 256, 568, 306]); mark(d, 600, 280, 3)
box(d, [252, 372, 384, 422]); mark(d, 420, 396, 4)
save(img, "login/login-window.png")

# ---------- 委托界面 ----------
img, d = win(960, 640, "EtaTrade - 委托")
d.text((20, 60), "合约", font=font(14))
input_box(d, 20, 84, 220, "IF2606")
d.text((20, 130), "买卖方向", font=font(14))
button(d, 20, 154, "买入", primary=True)
button(d, 120, 154, "卖出")
d.text((20, 200), "委托类型", font=font(14))
input_box(d, 20, 224, 220, "限价")
d.text((20, 270), "价格", font=font(14))
input_box(d, 20, 294, 220, "3900.0")
d.text((20, 340), "数量", font=font(14))
input_box(d, 20, 364, 220, "1")
button(d, 20, 420, "提交", primary=True)
button(d, 130, 420, "重置")
box(d, [12, 76, 248, 126]); mark(d, 270, 100, 1)
box(d, [12, 146, 232, 196]); mark(d, 270, 170, 2)
box(d, [12, 216, 248, 266]); mark(d, 270, 240, 3)
box(d, [12, 286, 248, 336]); mark(d, 270, 310, 4)
box(d, [12, 356, 248, 406]); mark(d, 270, 380, 5)
box(d, [12, 412, 130, 462]); mark(d, 160, 470, 6)
d.rectangle([280, 60, 940, 620], fill="white", outline="#c8d0dc")
d.text((300, 74), "IF2606 行情（模拟）", font=font(15, True))
rows = [("最新价", "3898.2"), ("买一", "3898.0"), ("卖一", "3898.4"), ("成交量", "12345")]
y = 110
for k, v in rows:
    d.text((300, y), k, font=font(14), fill="#555")
    d.text((420, y), v, font=font(14), fill="#222")
    y += 32
d.text((300, 270), "提示：提交前请核对合约、方向、价格与数量。", font=font(13), fill="#8a6d3b")
d.text((300, 300), "本图为链路验证用的模拟界面，非真实产品截图。", font=font(13), fill="#999")
save(img, "trading/order-entry.png")

# ---------- 配置界面 ----------
img, d = win(900, 560, "系统配置")
d.rectangle([0, 44, 220, 560], fill="#e9eef5")
items = ["站点设置", "连接参数", "界面布局", "交易设置", "快捷键", "日志级别"]
y = 60
for i, it in enumerate(items):
    if i == 3:
        d.rectangle([10, y - 4, 210, y + 30], fill="#2b5797")
        d.text((20, y), it, font=font(14, True), fill="white")
    else:
        d.text((20, y), it, font=font(14), fill="#333")
    y += 40
box(d, [4, 190, 216, 226]); mark(d, 240, 206, 1)
d.text((250, 70), "交易设置", font=font(18, True))
d.text((250, 130), "下单确认", font=font(14))
d.rectangle([400, 126, 440, 152], fill="#2b5797")
d.ellipse([418, 128, 438, 148], fill="white")
d.text((450, 130), "开启", font=font(13), fill="#555")
box(d, [392, 118, 500, 160]); mark(d, 540, 138, 2)
d.text((250, 190), "默认委托数量", font=font(14))
input_box(d, 400, 184, 200, "1")
d.text((250, 250), "撤单快捷键", font=font(14))
input_box(d, 400, 244, 200, "Ctrl+D")
d.text((250, 310), "日志级别", font=font(14))
input_box(d, 400, 304, 200, "INFO")
button(d, 250, 400, "保存", primary=True)
button(d, 360, 400, "取消")
box(d, [242, 392, 374, 442]); mark(d, 400, 470, 3)
save(img, "settings/config-window.png")

# ---------- 日志界面 ----------
img, d = win(900, 560, "日志")
d.text((20, 60), "时间范围", font=font(14))
input_box(d, 100, 54, 160, "2026-12-17")
input_box(d, 270, 54, 160, "2026-12-17")
button(d, 450, 54, "查询")
button(d, 540, 54, "导出", primary=True)
box(d, [532, 46, 670, 96]); mark(d, 700, 70, 2)
d.rectangle([20, 110, 880, 540], fill="white", outline="#c8d0dc")
logs = [
    "09:14:50.120  INFO  客户端启动，版本 1.10.12（模拟）",
    "09:15:02.310  INFO  连接站点 模拟站点-测试环境 成功",
    "09:15:03.005  INFO  用户 demo_user 登录成功",
    "09:30:11.882  INFO  提交委托 IF2606 买入 限价 3900.0 x1，委托号 100231",
    "09:30:11.910  WARN  委托被交易所拒绝：价格超出涨跌停（模拟）",
]
y = 125
for l in logs:
    d.text((30, y), l, font=font(12), fill="#222")
    y += 28
box(d, [12, 100, 888, 548]); mark(d, 910, 124, 1)
save(img, "settings/logs-window.png")
