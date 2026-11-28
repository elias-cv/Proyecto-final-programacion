from matplotlib.figure import Figure


def grafico_arriendos_por_categoria(datos) -> Figure:
    altura = max(2.8, 1.5 + len(datos) * 0.25)
    fig = Figure(figsize=(5.4, altura), constrained_layout=True)
    ejes = fig.add_subplot(111)

    if not datos:
        ejes.text(0.5, 0.5, "Sin datos", ha="center", va="center")
        ejes.set_axis_off()
        return fig

    nombres = []
    for fila in datos:
        nombres.append(fila[0])

    totales = []
    for fila in datos:
        totales.append(fila[1])

    barras = ejes.barh(nombres[::-1], totales[::-1], color="#B0A94C")
    ejes.set_title("Arriendos por categoría")
    ejes.set_xlabel("Cantidad de arriendos")
    ejes.bar_label(barras, padding=3)
    ejes.margins(x=0.12)
    return fig


def grafico_equipos_mas_arrendados(datos) -> Figure:
    altura = max(2.8, 1.5 + len(datos) * 0.25)
    fig = Figure(figsize=(5.4, altura), constrained_layout=True)
    ejes = fig.add_subplot(111)

    if not datos:
        ejes.text(0.5, 0.5, "Sin datos", ha="center", va="center")
        ejes.set_axis_off()
        return fig

    nombres = []
    for fila in datos:
        nombres.append(fila[0])

    totales = []
    for fila in datos:
        totales.append(fila[1])

    barras = ejes.barh(nombres[::-1], totales[::-1], color="#564591")
    ejes.set_title("Equipos con más arriendos")
    ejes.set_xlabel("Cantidad de arriendos")
    ejes.bar_label(barras, padding=3)
    ejes.margins(x=0.12)
    return fig
