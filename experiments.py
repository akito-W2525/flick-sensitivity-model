"""報告書の数値実験を再現し，README 用の図を figures/ に保存する"""
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import model as m

matplotlib.rcParams['font.family'] = 'Hiragino Sans'

cms = np.arange(2.5, 40.5, 0.5)
mine = 25.51
c = m.calibrate_c()

# 確認：オイラー法と厳密な値
T60 = m.fitts_time(60)
print("分散 オイラー法:", m.move_var(60, T60, c), " 厳密な値:", c*10*60**2/(7*T60))

# 図：終点の分布と 3 つの領域
fig, ax = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
x = np.linspace(-1.5, 1.5, 601)
for k, cm in enumerate([5, mine]):
    T1, pu, ph, po, sigma = m.landing(90, 180/cm, c)
    f = np.exp(-x**2/(2*sigma**2))/(np.sqrt(2*np.pi)*sigma)
    ax[k].plot(x, f, 'k')
    ax[k].fill_between(x, f, where=x < -m.W/2, color='C0', alpha=0.5, label='届かない')
    ax[k].fill_between(x, f, where=abs(x) <= m.W/2, color='C2', alpha=0.4, label='相手に入る')
    ax[k].fill_between(x, f, where=x > m.W/2, color='C3', alpha=0.5, label='通り過ぎ')
    ax[k].set_title(str(cm) + ' cm/180°  通り過ぎ ' + str(round(po*100, 1)) + '%')
    ax[k].set_xlabel('相手の中心からのずれ [度]')
ax[0].set_ylabel('確率密度 [1/度]')
ax[0].legend(fontsize=8)
plt.tight_layout()
plt.savefig('figures/distribution.png', dpi=150)
plt.close()

# 実験 1：フリックの角度ごとの時間
plt.figure(figsize=(7, 4))
for A in [30, 90, 180]:
    T = [m.flick(cm, A, c)[0] for cm in cms]
    print("角度", A, "度  最適:", cms[np.argmin(T)], "cm/180")
    plt.plot(cms, T)
    plt.text(40.5, T[-1], str(A) + '°', va='center')
plt.xlim(0, 44)
plt.xlabel('振り向き [cm/180°]')
plt.ylabel('合わせ終わるまでの時間 [秒]')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('figures/time_by_angle.png', dpi=150)
plt.close()

# 実験 2：相手が現れる角度の広がりごとの平均の時間
plt.figure(figsize=(7, 4))
for sa in [15, 30, 45, 60]:
    Tm = [m.mean_time(cm, sa, c) for cm in cms]
    print("広がり", sa, "度  最適:", cms[np.argmin(Tm)], "cm/180  筆者の設定との差:",
          round(m.mean_time(mine, sa, c) - min(Tm), 4), "秒")
    plt.plot(cms, Tm, label='広がり ' + str(sa) + '°')
plt.axvline(mine, color='k', ls=':', label='筆者の設定')
plt.xlabel('振り向き [cm/180°]')
plt.ylabel('平均の時間 [秒]')
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig('figures/optimal_by_spread.png', dpi=150)
plt.close()

# 上達による最適な振り向きの変化
print("上達による変化 広がり 30 度")
for name, kw, cc in [('基準', {}, c),
                     ('スループット 20 bit/s', {'tp': 20.0}, m.calibrate_c(20.0)),
                     ('手のぶれの係数 0.25 倍', {}, c*0.25),
                     ('手の震え 半分', {'tremor': 0.005}, c)]:
    Tm = [m.mean_time(cm, 30, cc, **kw) for cm in cms]
    print("  ", name, " 最適:", cms[np.argmin(Tm)], "cm/180")
Tm = [m.mean_time(cm, 15, c) for cm in cms]
print("   予測の上達 広がり 15 度  最適:", cms[np.argmin(Tm)], "cm/180")
