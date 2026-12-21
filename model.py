"""フリックによる照準合わせの数理モデル

Fitts の法則と速さに比例する手のぶれをもとに，通り過ぎ・届かないことによる修正と
マウスの置き直しを含めた「照準を合わせ終わるまでの時間」を計算する．
"""
import numpy as np
from scipy import special

# 人の動きの性質
TP = 4.0          # スループット [bit/s]
TAU = 0.15        # 修正を始めるまでの遅れ [s]
T_REV = 0.1       # 通り過ぎたときの切り返しの時間 [s]
TREMOR = 0.01     # 手の震えの大きさ [cm]

# マウスとマウスパッド
DPI = 1600
PAD = 34.0        # マウスパッドの横幅 [cm]
MOUSE = 6.35      # マウスの横幅 [cm]
T_LIFT = 0.3      # 置き直し 1 回の時間 [s]

# 相手の大きさ [度]
W = 1.0

DT = 0.001
ANGLES = np.arange(5, 181, 5)


def fitts_time(A, tp=TP):
    """1 回目の動作の時間を Fitts の法則で求める"""
    return np.log2(A/W + 1)/tp


def move_var(A, T, c):
    """速さの 2 乗に比例して増える分散をオイラー法で積分する"""
    t = 0
    V = 0
    while t < T:
        s = t/T
        v = A/T*30*(s**2 - 2*s**3 + s**4)
        V = V + DT*c*v**2
        t += DT
    return V


def calibrate_c(tp=TP):
    """60 度のフリックで的中率が約 96% になるように係数 c を決める"""
    return (W/4.133)**2/move_var(60, fitts_time(60, tp), 1)


def Phi(z):
    return 0.5*(1 + special.erf(z/np.sqrt(2)))


def lifts(hand, pad=PAD, mouse=MOUSE):
    """置き直しの回数：端に達したら中央に置き直す"""
    half = (pad - mouse)/2
    if hand <= half:
        return 0
    return int(np.ceil(hand/half)) - 1


def landing(A, G, c, tp=TP, tremor=TREMOR, dpi=DPI):
    """1 回の動作の時間と，届かない・相手に入る・通り過ぎる確率"""
    T = fitts_time(A, tp)
    var = move_var(A, T, c) + (G*tremor)**2 + (G*2.54/dpi)**2/12
    sigma = np.sqrt(var)
    p_under = Phi(-W/2/sigma)
    p_over = 1 - Phi(W/2/sigma)
    p_hit = 1 - p_under - p_over
    return T, p_under, p_hit, p_over, sigma


def flick(cm180, A, c, tp=TP, tremor=TREMOR, t_lift=T_LIFT, pad=PAD, mouse=MOUSE, dpi=DPI):
    """振り向き cm180 [cm/180°] で角度 A [度] のフリックを合わせ終わるまでの時間の期待値"""
    G = 180/cm180
    n = lifts(A/G, pad, mouse)
    T1, pu, ph, po, sigma = landing(A, G, c, tp, tremor, dpi)

    # 修正の動き：外れた量だけ動かす
    miss = sigma*np.sqrt(2/np.pi)
    Tc, cu, ch, co, s2 = landing(max(miss, W), G, c, tp, tremor, dpi)
    Tc = Tc + TAU
    more = (1 - ch)/ch*Tc

    T = T1 + n*t_lift + pu*(Tc + more) + po*(Tc + T_REV + more)
    return T, pu, ph, po, n


def weights(sa):
    """相手が現れる角度の出やすさ：正面ほど出やすい"""
    g = np.exp(-ANGLES**2/(2*sa**2))
    return g/np.sum(g)


def mean_time(cm180, sa, c, **kw):
    """さまざまな角度のフリックの平均の時間"""
    g = weights(sa)
    return np.sum(g*np.array([flick(cm180, A, c, **kw)[0] for A in ANGLES]))


def cm180_from_settings(dpi, sens, yaw):
    """DPI，ゲーム内の感度，1 カウントあたりの回転角 yaw [度] から振り向き [cm/180°] を求める"""
    return 180*2.54/(dpi*sens*yaw)
