"""Comprobaciones físicas y comparación temporal reproducible."""
import numpy as np
from congelador import derivada, termostato, simular, aperturas_aleatorias


def main():
    assert np.allclose(derivada([25, 25, 25], 0, 0), 0)
    x = [-25, -25, -20.45]
    apagado, encendido = derivada(x, 0, 0), derivada(x, 0, 250)
    assert apagado[0] > 0 and encendido[0] < 0
    assert derivada(x, 1, 0)[0] > apagado[0]
    assert abs(derivada([-24, -25, -20.45], 0, 0)[1]) < abs(derivada([-24, -25, -20.45], 0, 0)[0])
    assert termostato(-24, False) and not termostato(-26, True)
    assert termostato(-25, True) and not termostato(-25, False)
    eventos = aperturas_aleatorias(101)
    assert eventos == aperturas_aleatorias(101)
    assert all(20 <= b-a <= 90 for a, b in eventos)
    assert all(b <= c for (_, b), (c, _) in zip(eventos, eventos[1:]))
    casos = {'cerrada': [], 'manual': [(7200, 7260)], 'aleatoria': eventos}
    resultados = {}
    for nombre, puertas in casos.items():
        grueso = simular(puertas, 1)
        fino = simular(puertas, .5)[::2]
        diferencia = np.max(np.abs(grueso[:, 1:4] - fino[:, 1:4]), axis=0)
        print(f'{nombre}: máximo |RK4 1 s - 0.5 s| [aire, producto, pared] °C = {diferencia}')
        assert np.max(diferencia) < .1
        resultados[nombre] = grueso
    base, manual = resultados['cerrada'], resultados['manual']
    aumento = manual[7260, 1] - base[7260, 1]
    assert aumento > 1
    assert np.array_equal(base[:7201, 1:4], manual[:7201, 1:4])
    # El aire responde de inmediato; el producto cambia gradualmente.
    assert abs(manual[7260, 2] - base[7260, 2]) < aumento
    print(f'Aumento del aire al cierre de la apertura manual: {aumento:.6f} °C')
    print('Pruebas físicas, histéresis, eventos y convergencia: aprobadas')


if __name__ == '__main__':
    main()

