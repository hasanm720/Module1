"""Python port of the course six-sensor Angstrom simulator, coupled TEC + rod mode.

Source: https://sethfraden.github.io/Phys39F26-course/simulators/angstrom-six-sensor/ (page JavaScript
read Nov 30, 2026). The port follows the page's physicsStep, pidStep and advance functions step by step:
  - TEC: Seebeck S, resistance R, conductance Kt, 12 V supply, current limit 8 A; cold (rod-side) plate
    capacity 12 J/K, hot side 180 J/K with 0.55 K/W heat sink; contact conductance 15000 W/m^2K * A.
  - Rod: explicit finite differences, N = clamp(round(L_mm/2.5), 24, 100) nodes, dx = L/N, zero-flux ends,
    natural convection h = 10 W/m^2K to 22 °C ambient.
  - Six thermistors at fixed fractions of L with a 2 s first-order lag. PID senses T0 (x = 0).
  - PID every 0.1 s, output in % duty (-100..100). Conditional anti-windup; integral clamped to ±120 %.
  - Physics substep 0.01 s. No heating/cooling compensation ratio (the TEC physics sets the asymmetry).

    from coupled_tec_rod_model import simulate
    out = simulate(period=100, Ta=40, Tb=16, kp=6.27, ki=0.196, duration=6000)
"""
import math

import numpy as np

MATERIALS = {'aluminum': (167.0, 2700.0, 896.0), 'copper': (390.0, 8960.0, 385.0),
             'brass': (110.0, 8500.0, 380.0), 'steel': (50.0, 7850.0, 490.0),
             'stainless': (16.0, 8000.0, 500.0), 'acrylic': (0.19, 1180.0, 1470.0)}   # k, rho, c
TAMB = 22.0
S, R, KT, VSUP, IMAX = 0.0513, 1.861, 0.560, 12.0, 8.0
CC, CH, RHS, GLEAK, HCONTACT = 12.0, 180.0, 0.55, 0.15, 15000.0
H_CONV = 10.0
SUB_DT, PID_DT = 0.01, 0.1
SENSOR_FRACS = [0, 0.12, 0.28, 0.48, 0.72, 0.95]
TAU_SENSOR = 2.0


def simulate(period, Ta, Tb, kp, ki, duration, material='aluminum', diam_mm=12.7, len_mm=300.0, record_dt=0.25,
             sensor_mm=None):
    """Run the coupled model with PI on T0 and T_set = Ta + Tb sin(2 pi t / period).

    kp in % duty per °C, ki in % duty per (°C s); ki = 0 turns the I term off (P only).
    Returns a dict of arrays sampled every record_dt: t, duty (%), pwm (counts), tec (rod-side plate), sp, T (6 x n).
    sensor_mm: six positions along the rod from the TEC end (default: the simulator's fixed fractions).
    The PID always senses the first one (the simulator's T0).
    """
    k, rho, c = MATERIALS[material]
    d, L = diam_mm/1000, len_mm/1000
    N = max(24, min(100, round(len_mm/2.5)))
    dx = L/N
    A = math.pi*d*d/4
    Gc = HCONTACT*A
    alpha = k/(rho*c)
    conv = 4*H_CONV/(rho*c*d)
    cap = rho*c*A*dx
    T = np.full(N, TAMB)
    Tc = Th = TAMB
    Ts = np.full(6, TAMB)
    integ = 0.0
    u = 0.0
    duty = 0.0
    pid_acc = chart_acc = 0.0
    time = 0.0
    idx = []
    fracs = SENSOR_FRACS if sensor_mm is None else [x/len_mm for x in sensor_mm]
    for f in fracs:
        x = f*(N - 1)
        j = min(N - 2, int(math.floor(x)))
        idx.append((j, x - j))
    rec = {'t': [], 'duty': [], 'tec': [], 'sp': [], 'T': []}

    def setpoint(t):
        return Ta + Tb*math.sin(2*math.pi*t/period)

    def push():
        rec['t'].append(time); rec['duty'].append(duty*100); rec['tec'].append(Tc)
        rec['sp'].append(setpoint(time)); rec['T'].append(Ts.copy())

    push()
    steps = int(round(duration/SUB_DT))
    for _ in range(steps):
        h = SUB_DT
        pid_acc += h; chart_acc += h
        if pid_acc >= PID_DT:
            dt = pid_acc; pid_acc = 0.0
            e = setpoint(time) - Ts[0]
            P = kp*e
            if ki > 0:
                u_unsat = P + integ
                if not ((u_unsat >= 100 and e > 0) or (u_unsat <= -100 and e < 0)):
                    integ += ki*e*dt
                integ = max(-120.0, min(120.0, integ))
            u = max(-100.0, min(100.0, P + (integ if ki > 0 else 0.0)))
            duty = u/100
        # TEC electrical and plates
        I = 0.0
        if abs(duty) > 0.002:
            V = duty*VSUP
            I = (V - (-S*(Th - Tc)))/R
            I = max(-IMAX, min(IMAX, I))
        Ic = -I
        Qc = S*Ic*(Tc + 273.15) - 0.5*Ic*Ic*R - KT*(Th - Tc)
        Qh = S*Ic*(Th + 273.15) + 0.5*Ic*Ic*R - KT*(Th - Tc)
        T0_old = T[0]
        Tc_new = Tc + h*(-Qc + Gc*(T0_old - Tc) + GLEAK*(TAMB - Tc))/CC
        Th = Th + h*(Qh - (Th - TAMB)/RHS)/CH
        # rod conduction, zero-flux ends, contact with the plate at node 0 (uses the updated plate temp)
        Tl = np.concatenate(([T[0]], T[:-1]))
        Tr = np.concatenate((T[1:], [T[-1]]))
        dT = alpha*(Tl - 2*T + Tr)/(dx*dx) - conv*(T - TAMB)
        dT[0] += Gc*(Tc_new - T[0])/cap
        Tc = Tc_new
        T = T + h*dT
        for i, (j, f) in enumerate(idx):
            Ts[i] += h*((T[j]*(1 - f) + T[j + 1]*f) - Ts[i])/TAU_SENSOR
        time += h
        if chart_acc >= 0.25:
            chart_acc = 0.0
            if record_dt <= 0.25 or abs(time/record_dt - round(time/record_dt)) < 1e-6:
                push()
    out = {key: np.array(v) for key, v in rec.items()}
    out['T'] = out['T'].T
    out['pwm'] = out['duty']*255/100
    out['positions_mm'] = np.array(fracs)*len_mm
    return out
