import sys
from pathlib import Path
import build_pdf as pdf

def run(local=False):
    folder = pdf.ROOT / 'output' / ('local' if local else 'pdf')
    source = folder / 'selected.txt' if local else Path(__file__).with_name('reader.txt')
    pages = [[s.strip() for s in p.splitlines() if s.strip()]
             for p in source.read_text(encoding='utf8').strip().split('%%') if p.strip()]
    title = '四篇论文中文选译' if local else '五篇论文精读与中文译文'
    out = folder / ('三维重建_' + title + '.pdf')
    pdf.c = c = pdf.Canvas(str(out), pagesize=pdf.A4, pageCompression=1)
    pdf.running_title = title
    pdf.home_page = 'p1'
    c.setTitle('三维重建 | ' + title)
    c.setAuthor('三维重建 · 春季研习教材')
    if local:
        rows = [
            ('B1', 'Gaussian Splatting SLAM', '单目跟踪与共视窗口'),
            ('C1', 'Gaussian-LIC', '连续时间里程计和建图'),
            ('D1', 'Gaussian-LIC2', '相机因子与几何监督'),
            ('E1', 'Hybrid Mesh-Gaussian', '裁剪、纹理与联合优化'),
        ]
        subtitle = '从单目高斯跟踪到激光融合，再到网格与高斯的分工'
        note = '供本地研习的非官方节译，按原文顺序编排。每篇包括摘要、核心方法与实验选段。原图、完整表格、相关工作及参考文献请对照原文。文中“我们”指作者，译注单列。'
    else:
        rows = [
            ('01', '从深度到位姿', 'Gaussian-SLAM 与 MonoGS'),
            ('02', '两代系统的差别', 'Gaussian-LIC 与 LIC2'),
            ('03', '地图怎样约束位姿', 'LIC2 连续时间因子图'),
            ('04', '深度、速度与误差', 'LIC2 公式与实验'),
            ('06', '纹理应该听谁的', 'Mesh 与 GS 的联合训练'),
            ('A1', 'Gaussian-SLAM 中文译文', '正文及附录节译'),
        ]
        subtitle = '一套 SLAM 系统里，哪些误差更新位姿，哪些误差更新地图？'
        note = '前半册为独立精读、推导和练习。后半册根据 Yugay 等的 Gaussian-SLAM v2 翻译整理，原文与译文均按 CC BY 4.0 提供。引文版本及改动说明见 A1。'
    L, R, B, W, H = pdf.L, pdf.R, pdf.B, pdf.W, pdf.H
    rect, txt, line = pdf.rect, pdf.txt, pdf.line
    c.bookmarkPage('p1')
    c.addOutlineEntry('目录与阅读说明', 'p1')
    rect(0, 0, W, H, pdf.navy)
    txt(L, 50, '三维重建     /     春季研习教材', 12, 'B', pdf.white)
    txt(R, 50, 'PAPER READER     /     ' + ('02' if local else '01'), 10, 'D', pdf.mint, 'r')
    line(L, 71, R, 71, '#426479')
    for j in range(15):
        x = L + 12 + j * (B - 24) / 14
        y = 150 + 28 * pdf.sin(j * .53)
        pdf.ell(x, y, 29, 11, 33 - j * 5, pdf.gold if j in (4, 5, 6) else pdf.mint, .67)
        pdf.dot(x, y, 1.65, pdf.white)
    txt(L, 257, title, 32, 'B', pdf.white, maxw=B)
    txt(L, 295, subtitle, 13, 'C', pdf.mint, maxw=B)
    txt(L, 352, '点击目录跳转     /     点击正文左上角返回', 10, 'C', '#C3D9E2')
    h = 284 / len(rows)
    for k, (key, name, stub) in enumerate(rows):
        n = next(i for i, a in enumerate(pages, 2) if a[0].startswith(key + ' / '))
        y = 373 + h * k
        line(L, y, R, y, '#426479')
        b = y + .5 * h + 4
        txt(L, b, key, 11, 'D', pdf.gold)
        txt(L+37, b, name, 12.2, 'B', pdf.white, maxw=203)
        txt(L+261, b, stub, 10.5, 'C', '#C3D9E2', maxw=B-300)
        txt(R, b, '%02d' % n, 12, 'D', pdf.mint, 'r')
        c.linkRect('', f'p{n}', (L, H-y-h, R, H-y), relative=0, thickness=0)
    line(L, 657, R, 657, '#426479')
    pdf.para(note, 689, 10.8, 'C', '#C3D9E2', 18)
    txt(L, 802, '原文数据取自论文，未重新训练。各论文符号按原文分别定义。', 9.2, 'C', pdf.muted)
    txt(R, 802, '%02d PAGES' % (len(pages)+1), 9, 'D', pdf.mint, 'r')
    c.showPage()
    for n, page in enumerate(pages, 2):
        pdf.makepage(n, page)
        c.showPage()
    c.save()
    print(out, 'missing', pdf.missing, 'pages', len(pages)+1)

if __name__ == '__main__':
    run('--local' in sys.argv)
