import argparse
from loader import cargar_escenario
from schedulers import round_robin, prioridades_simular
from metrics import calcular_metricas
from plots import graficar_gantt, graficar_sensibilidad_quantum


def imprimir_resultado(titulo, res_sim, met):
    print(f"\n=== {titulo} ===")
    print("Gantt:", res_sim["gantt"])
    print("PID | Fin | Retorno | Espera | Respuesta")
    for pid, m in met["por_proceso"].items():
        print(
            f"{pid:3s} | {m['fin']:3d} | {m['retorno']:7d} | "
            f"{m['espera']:6d} | {m['respuesta']:9d}"
        )
    p = met["promedios"]
    print(
        f"Promedios -> Retorno: {p['retorno']:.2f} | "
        f"Espera: {p['espera']:.2f} | Respuesta: {p['respuesta']:.2f}"
    )
    print(
        f"Cambios de contexto: {met['cambios_contexto']} | "
        f"Costo cambios: {met['tiempo_cambios']:.2f} | "
        f"Tiempo total: {met['tiempo_total']:.2f} | "
        f"Utilización CPU: {met['utilizacion_cpu']:.1f}%"
    )


def main():
    parser = argparse.ArgumentParser(description="Simulador P5: RR vs Prioridades con aging")
    parser.add_argument("escenario", help="Ruta al archivo JSON del escenario")
    parser.add_argument("--quantum", type=int, help="Sobrescribir quantum del escenario")
    parser.add_argument("--aging", action="store_true", help="Activar aging en prioridades")
    parser.add_argument("--sin-aging", action="store_true", help="Desactivar aging en prioridades")
    parser.add_argument("--barrido-quantum", action="store_true", help="Evaluar varios quantums")
    parser.add_argument("--mostrar", action="store_true", help="Mostrar ventanas de matplotlib")
    args = parser.parse_args()

    esc = cargar_escenario(args.escenario)
    procesos = esc["procesos"]
    quantum = args.quantum if args.quantum is not None else esc["quantum"]
    costo = esc["costo_cambio_contexto"]
    apropiativo = esc["apropiativo"]

    aging_cfg = dict(esc["aging"])
    if args.aging:
        aging_cfg["activo"] = True
    elif args.sin_aging:
        aging_cfg["activo"] = False

    rr_sim = round_robin(procesos, quantum)
    rr_met = calcular_metricas(procesos, rr_sim, costo)
    imprimir_resultado(f"Round Robin (q={quantum})", rr_sim, rr_met)
    graficar_gantt(
        rr_sim["gantt"],
        procesos,
        f"Gantt Round Robin (q={quantum}) - {esc['nombre']}",
        "gantt_rr.png",
        mostrar=args.mostrar,
    )

    prio_sim = prioridades_simular(procesos, apropiativo=apropiativo, aging=aging_cfg)
    prio_met = calcular_metricas(procesos, prio_sim, costo)
    estado_aging = "con aging" if aging_cfg["activo"] else "sin aging"
    imprimir_resultado(f"Prioridades ({estado_aging})", prio_sim, prio_met)
    graficar_gantt(
        prio_sim["gantt"],
        procesos,
        f"Gantt Prioridades ({estado_aging}) - {esc['nombre']}",
        "gantt_prioridades.png",
        mostrar=args.mostrar,
    )

    if args.barrido_quantum:
        quantums = esc.get("quantums_prueba", [1, 2, 4, 8, 20])
        filas = []
        print("\n=== Sensibilidad al quantum ===")
        print("Q | Cambios | Espera prom | Retorno prom | Respuesta prom | Utilización")
        for q in quantums:
            sim_q = round_robin(procesos, q)
            met_q = calcular_metricas(procesos, sim_q, costo)
            fila = {
                "quantum": q,
                "cambios_contexto": met_q["cambios_contexto"],
                "espera_prom": met_q["promedios"]["espera"],
                "retorno_prom": met_q["promedios"]["retorno"],
                "respuesta_prom": met_q["promedios"]["respuesta"],
                "utilizacion_cpu": met_q["utilizacion_cpu"],
            }
            filas.append(fila)
            print(
                f"{q:1d} | {fila['cambios_contexto']:7d} | {fila['espera_prom']:11.2f} | "
                f"{fila['retorno_prom']:12.2f} | {fila['respuesta_prom']:14.2f} | "
                f"{fila['utilizacion_cpu']:10.1f}%"
            )
        graficar_sensibilidad_quantum(filas, "sensibilidad_quantum.png", mostrar=args.mostrar)


if __name__ == "__main__":
    main()