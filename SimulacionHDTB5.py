"""
    Simulación de procesos con SimPy - Sistema Operativo Tiempo Compartido
    Carlos Altán 25772
"""
import simpy
import random
import statistics
import matplotlib.pyplot as plt

RANDOM_SEED = 42


def simular(num_procesos, intervalo,
            memoria=100,
            instrucciones_por_tick=3,
            velocidad_cpu=1,
            num_cpus=1):

    random.seed(RANDOM_SEED)
    env = simpy.Environment()

    RAM = simpy.Container(env, init=memoria, capacity=memoria)
    CPU = simpy.Resource(env, capacity=num_cpus)

    tiempos = []

    def process(env, nombre):
        llegada = env.now
        memoria_necesaria = random.randint(1, 10)
        instrucciones = random.randint(1, 10)

        yield RAM.get(memoria_necesaria)

        while instrucciones > 0:
            with CPU.request() as req:
                yield req  

                ejecutar = min(instrucciones_por_tick, instrucciones)
                yield env.timeout(velocidad_cpu)
                instrucciones -= ejecutar

            if instrucciones <= 0:
                break  

            decision = random.randint(1, 21)
            if decision == 1:
                yield env.timeout(random.uniform(1, 5))

        yield RAM.put(memoria_necesaria)  
        tiempos.append(env.now - llegada)

    def generador():
        for i in range(num_procesos):
            env.process(process(env, f"P{i}"))
            tiempo_llegada = random.expovariate(1.0 / intervalo)
            yield env.timeout(tiempo_llegada)

    env.process(generador())
    env.run()

    return statistics.mean(tiempos), statistics.stdev(tiempos)

# Por intervalos y cantidades de procesos

cantidades = [25, 50, 100, 150, 200]
intervalos = [10, 5, 1]

print("=" * 60)
print("TAREA 1 & 2 — Configuración base")
print("=" * 60)

resultados_base = {}

for intervalo in intervalos:
    promedios = []
    print(f"\nIntervalo = {intervalo}")
    print(f"  {'N':>6} | {'Promedio':>10} | {'Std':>10}")
    print(f"  {'-'*32}")
    for n in cantidades:
        prom, std = simular(n, intervalo)
        print(f"  {n:>6} | {prom:>10.2f} | {std:>10.2f}")
        promedios.append(prom)
    resultados_base[intervalo] = promedios

# Gráfica por tiempo promedio por intervalo
plt.figure(figsize=(9, 5))
for intervalo in intervalos:
    plt.plot(cantidades, resultados_base[intervalo],
             marker='o', label=f"Intervalo {intervalo}")
plt.xlabel("Número de procesos")
plt.ylabel("Tiempo promedio en el sistema")
plt.title("Tarea 1 & 2 — Carga vs Tiempo promedio (configuración base)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("grafica_tarea1_2.png", dpi=150)
plt.show()



escenarios = {
    "Base (RAM=100, 1 CPU, 3 instr)":  dict(),
    "a) RAM=200":                        dict(memoria=200),
    "b) CPU rápido (6 instr/tick)":      dict(instrucciones_por_tick=6),
    "c) 2 CPUs":                          dict(num_cpus=2),
}

# Una gráfica por intervalo 
for intervalo in intervalos:
    print(f"\n{'='*60}")
    print(f"Intervalo = {intervalo} — comparación de estrategias")
    print(f"{'='*60}")

    plt.figure(figsize=(9, 5))

    for nombre, kwargs in escenarios.items():
        promedios = []
        print(f"\n  [{nombre}]")
        print(f"  {'N':>6} | {'Promedio':>10} | {'Std':>10}")
        print(f"  {'-'*32}")
        for n in cantidades:
            prom, std = simular(n, intervalo, **kwargs)
            print(f"  {n:>6} | {prom:>10.2f} | {std:>10.2f}")
            promedios.append(prom)
        plt.plot(cantidades, promedios, marker='o', label=nombre)

    plt.xlabel("Número de procesos")
    plt.ylabel("Tiempo promedio en el sistema")
    plt.title(f"Tarea 3 — Estrategias de optimización (intervalo={intervalo})")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"grafica_tarea3_intervalo{intervalo}.png", dpi=150)
    plt.show()


print("\n" + "=" * 60)
print("RESUMEN FINAL — 200 procesos, intervalo=1")
print("=" * 60)
for nombre, kwargs in escenarios.items():
    prom, std = simular(200, 1, **kwargs)
    print(f"  {nombre:35} | avg={prom:8.2f} | std={std:8.2f}")