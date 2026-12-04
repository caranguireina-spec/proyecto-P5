def calcular_metricas(procesos, resultado_sim, costo_cambio_contexto=0.0):
    """Calcula retorno, espera, respuesta, cambios de contexto y utilización de CPU."""
    primer_cpu = resultado_sim["primer_cpu"]
    fin = resultado_sim["fin"]
    cambios = resultado_sim["cambios_contexto"]
    gantt = resultado_sim["gantt"]

    por_proceso = {}
    for p in procesos:
        pid = p["pid"]
        retorno = fin[pid] - p["llegada"]
        espera = retorno - p["rafaga"]
        respuesta = primer_cpu[pid] - p["llegada"]
        por_proceso[pid] = {
            "fin": fin[pid],
            "retorno": retorno,
            "espera": espera,
            "respuesta": respuesta,
        }

    n = len(por_proceso)
    promedios = {
        "retorno": sum(m["retorno"] for m in por_proceso.values()) / n,
        "espera": sum(m["espera"] for m in por_proceso.values()) / n,
        "respuesta": sum(m["respuesta"] for m in por_proceso.values()) / n,
    }

    tiempo_util = sum(b - a for _, a, b in gantt)
    tiempo_cambios = cambios * float(costo_cambio_contexto)
    fin_ultimo = max(fin.values()) if fin else 0
    tiempo_total = max(float(fin_ultimo), float(tiempo_util) + tiempo_cambios)
    utilizacion_cpu = (tiempo_util / tiempo_total * 100.0) if tiempo_total > 0 else 0.0

    return {
        "por_proceso": por_proceso,
        "promedios": promedios,
        "cambios_contexto": cambios,
        "tiempo_util": tiempo_util,
        "tiempo_cambios": tiempo_cambios,
        "tiempo_total": tiempo_total,
        "utilizacion_cpu": utilizacion_cpu,
    }