import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

g, rho = 9.81, 1.225
m, A = 0.175, 0.0355                      # mass (kg), pindala (m^2)
CL0, CLa = 0.15, 1.4                      # CL = CL0 + CLa*alpha
CD0, CDa, a0 = 0.08, 2.7, np.radians(-4)  # CD = CD0 + CDa*(alpha-a0)^2

def tegurid(alpha):
    return CL0 + CLa * alpha, CD0 + CDa * (alpha - a0) ** 2

def tuletised(t, s, theta):
    x, y, vx, vy = s
    v = np.hypot(vx, vy)
    alpha = theta - np.arctan2(vy, vx)    # ründenurk
    CL, CD = tegurid(alpha)
    q = 0.5 * rho * v**2 * A              # dünaamiline rõhk
    L, D = q * CL, q * CD
    ux, uy = -vy / v, vx / v              # tõste suund (risti kiirusega)
    dx, dy = vx / v, vy / v               # liikumise suund
    ax = (L * ux - D * dx) / m
    ay = (L * uy - D * dy) / m - g
    return [vx, vy, ax, ay]

def maandumine(t, s, theta):
    return s[1]
maandumine.terminal = True
maandumine.direction = -1

def lenda(v0, viskenurk, theta_kraadid):
    g0 = np.radians(viskenurk)
    s0 = [0, 1.5, v0 * np.cos(g0), v0 * np.sin(g0)]
    return solve_ivp(tuletised, (0, 20), s0,
                     args=(np.radians(theta_kraadid),),
                     events=maandumine, max_step=0.01)

for theta in (0, 5, 10):
    sol = lenda(25, 6, theta)
    plt.plot(sol.y[0], sol.y[1], label=f'theta = {theta}°')
plt.legend()
plt.xlabel('Edasi (m)')
plt.ylabel('Kõrgus (m)')
plt.show()