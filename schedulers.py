def round_robin(procesos, quantum):
    """
    Simula planificación Round Robin apropiativa.
    Los procesos que llegan durante un quantum entran a la cola antes
    de reencolar al proceso que acaba de agotar su quantum.
    """
    pendientes = sorted(procesos, key=lambda p: (p["llegada"], p["pid"]))
    restante = {p["pid"]: p["rafaga"] for p in pendientes}
    primer_cpu = {}
    fin = {}
    gantt = []
    cola = []

    reloj = 0
    cambios = 0
    ultimo_pid = None
    idx = 0
    total = len(pendientes)

    def admitir_llegadas():
        nonlocal idx
        while idx < total and pendientes[idx]["llegada"] <= reloj:
            cola.append(pendientes[idx]["pid"])
            idx += 1

    admitir_llegadas()

    while len(fin) < total:
        if not cola:
            if idx < total:
                reloj = max(reloj, pendientes[idx]["llegada"])
                admitir_llegadas()
            else:
                reloj += 1
            continue

        pid = cola.pop(0)
        if pid not in primer_cpu:
            primer_cpu[pid] = reloj

        if ultimo_pid is not None and ultimo_pid != pid:
            cambios += 1

        duracion = min(quantum, restante[pid])
        inicio_tramo = reloj
        reloj += duracion
        fin_tramo = reloj
        restante[pid] -= duracion
        ultimo_pid = pid

        gantt.append((pid, inicio_tramo, fin_tramo))
        admitir_llegadas()

        if restante[pid] > 0:
            cola.append(pid)
        else:
            fin[pid] = reloj

    return {
        "gantt": gantt,
        "cambios_contexto": cambios,
        "primer_cpu": primer_cpu,
        "fin": fin,
    }


def prioridades_simular(procesos, apropiativo=True, aging=None):
    """
    Simula planificación por prioridades (menor número = mayor prioridad).
    Soporta modo apropiativo o no apropiativo y mecanismo de aging.
    """
    aging = aging or {"activo": False, "cada": 5, "sube": 1}
    aging_activo = bool(aging.get("activo", False))
    cada = max(1, int(aging.get("cada", 5)))
    sube = max(0, int(aging.get("sube", 1)))

    pendientes = sorted(procesos, key=lambda p: (p["llegada"], p["pid"]))
    restante = {p["pid"]: p["rafaga"] for p in pendientes}
    prio_actual = {p["pid"]: p["prioridad"] for p in pendientes}
    espera_acumulada = {p["pid"]: 0 for p in pendientes}
    primer_cpu = {}
    fin = {}

    listos = []
    gantt = []
    reloj = 0
    cambios = 0
    ultimo_pid = None
    actual_pid = None
    tramo_inicio = None
    idx = 0
    total = len(pendientes)

    def cerrar_tramo(instante_fin):
        nonlocal actual_pid, tramo_inicio
        if actual_pid is not None and tramo_inicio is not None and instante_fin > tramo_inicio:
            gantt.append((actual_pid, tramo_inicio, instante_fin))
        actual_pid = None
        tramo_inicio = None

    while len(fin) < total:
        while idx < total and pendientes[idx]["llegada"] <= reloj:
            pid_llegada = pendientes[idx]["pid"]
            if pid_llegada not in listos and pid_llegada != actual_pid and pid_llegada not in fin:
                listos.append(pid_llegada)
            idx += 1

        if not listos and actual_pid is None:
            if idx < total:
                reloj = max(reloj, pendientes[idx]["llegada"])
            else:
                reloj += 1
            continue

        # Elegir candidato según modo apropiativo o no apropiativo
        if actual_pid is not None and not apropiativo:
            elegido = actual_pid
        else:
            candidatos = list(listos)
            if actual_pid is not None and actual_pid not in candidatos:
                candidatos.append(actual_pid)
            elegido = min(candidatos, key=lambda pid: (prio_actual[pid], pid))

        if elegido != actual_pid:
            pid_saliente = actual_pid
            cerrar_tramo(reloj)

            # Si el proceso saliente aún no terminó, vuelve a la cola de listos
            if (
                pid_saliente is not None
                and pid_saliente not in fin
                and restante[pid_saliente] > 0
                and pid_saliente not in listos
            ):
                listos.append(pid_saliente)

            if ultimo_pid is not None and ultimo_pid != elegido:
                cambios += 1

            actual_pid = elegido
            tramo_inicio = reloj
            if elegido in listos:
                listos.remove(elegido)
            if elegido not in primer_cpu:
                primer_cpu[elegido] = reloj

        # Ejecutar 1 unidad de tiempo
        reloj += 1
        restante[actual_pid] -= 1
        ultimo_pid = actual_pid

        # Actualizar espera y aging en procesos que esperan en cola de listos
        for pid_espera in listos:
            espera_acumulada[pid_espera] += 1
            if aging_activo and espera_acumulada[pid_espera] % cada == 0:
                prio_actual[pid_espera] = max(0, prio_actual[pid_espera] - sube)

        if restante[actual_pid] == 0:
            fin[actual_pid] = reloj
            cerrar_tramo(reloj)

    return {
        "gantt": gantt,
        "cambios_contexto": cambios,
        "primer_cpu": primer_cpu,
        "fin": fin,
    }