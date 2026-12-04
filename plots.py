import matplotlib.pyplot as plt


def graficar_gantt(gantt, procesos, titulo, archivo_salida=None, mostrar=False):
    """Dibuja un diagrama de Gantt con barras horizontales por proceso."""
    pids = [p["pid"] for p in procesos]
    y_pos = {pid: idx * 10 for idx, pid in enumerate(reversed(pids))}

    fig, ax = plt.subplots(figsize=(8, 4))
    for pid, inicio, fin in gantt:
        ax.broken_barh([(inicio, fin - inicio)], (y_pos[pid] - 3, 6))
        ax.text(
            (inicio + fin) / 2,
            y_pos[pid],
            f"{inicio}-{fin}",
            ha="center",
            va="center",
            fontsize=8,
            color="white",
        )

    ax.set_yticks([y_pos[pid] for pid in pids])
    ax.set_yticklabels(pids)
    ax.set_xlabel("Tiempo (ms)")
    ax.set_ylabel("Proceso")
    ax.set_title(titulo)
    ax.grid(axis="x", linestyle="--", alpha=0.5)
    plt.tight_layout()

    if archivo_salida:
        plt.savefig(archivo_salida, dpi=150)
    if mostrar:
        plt.show()
    plt.close(fig)


def graficar_sensibilidad_quantum(filas, archivo_salida=None, mostrar=False):
    """Grafica cambios de contexto y tiempos promedio frente al tamaño de quantum."""
    quantums = [str(f["quantum"]) for f in filas]
    cambios = [f["cambios_contexto"] for f in filas]
    espera = [f["espera_prom"] for f in filas]
    respuesta = [f["respuesta_prom"] for f in filas]

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(quantums, espera, marker="o", label="Espera promedio")
    ax.plot(quantums, respuesta, marker="s", label="Respuesta promedio")
    ax.plot(quantums, cambios, marker="^", label="Cambios de contexto")
    ax.set_xlabel("Quantum")
    ax.set_ylabel("Valor")
    ax.set_title("Sensibilidad de Round Robin al quantum")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()

    if archivo_salida:
        plt.savefig(archivo_salida, dpi=150)
    if mostrar:
        plt.show()
    plt.close(fig)