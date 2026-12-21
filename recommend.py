"""自分の設定とマウスパッドから，フリックに最適な振り向きを求める

例：
    python recommend.py --cm180 25.51 --pad 34 --mouse 6.35
    python recommend.py --dpi 1600 --sens 0.3 --yaw ゲームごとの値 --pad 34
"""
import argparse
import numpy as np
import model as m

parser = argparse.ArgumentParser(description='フリックに最適な振り向きを求める')
parser.add_argument('--cm180', type=float, help='今の振り向き [cm/180°]')
parser.add_argument('--dpi', type=float, help='マウスの DPI')
parser.add_argument('--sens', type=float, help='ゲーム内の感度')
parser.add_argument('--yaw', type=float, help='感度 1 のときに 1 カウントで回転する角度 [度]')
parser.add_argument('--pad', type=float, default=m.PAD, help='マウスパッドの横幅 [cm]')
parser.add_argument('--mouse', type=float, default=m.MOUSE, help='マウスの横幅 [cm]')
parser.add_argument('--spread', type=float, default=30, help='相手が現れる角度の広がり [度]')
args = parser.parse_args()

if args.cm180 is not None:
    mine = args.cm180
elif None not in (args.dpi, args.sens, args.yaw):
    mine = m.cm180_from_settings(args.dpi, args.sens, args.yaw)
else:
    parser.error('--cm180 か，--dpi と --sens と --yaw を指定してください')

c = m.calibrate_c()
kw = {'pad': args.pad, 'mouse': args.mouse}
cms = np.arange(2.5, 60.5, 0.5)
Tm = [m.mean_time(cm, args.spread, c, **kw) for cm in cms]
best = cms[np.argmin(Tm)]
Tmine = m.mean_time(mine, args.spread, c, **kw)
no_lift = 180*(args.pad - args.mouse)/2/mine

print("今の振り向き      :", round(mine, 2), "cm/180°")
print("置き直さずに回れる:", round(min(no_lift, 180), 1), "度まで")
print("最適な振り向き    :", best, "cm/180°  相手が現れる角度の広がり", args.spread, "度の場合")
print("平均の時間の差    :", round(Tmine - min(Tm), 4), "秒")
