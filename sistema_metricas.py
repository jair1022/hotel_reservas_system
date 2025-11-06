import os
from datetime import datetime

import pandas as pd
import matplotlib.pyplot as plt
from tabulate import tabulate
from colorama import Fore, Style, init as colorama_init

colorama_init(autoreset=True)

DATASET = "dataset_defectos.csv"


class MetricasTesting:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self._preparar_fecha()

    def _preparar_fecha(self):
        if "fecha" in self.df.columns:
            self.df["fecha"] = pd.to_datetime(self.df["fecha"], errors="coerce")

    def total_defectos(self):
        return len(self.df)

    def defectos_por_severidad(self):
        if "severidad" not in self.df.columns:
            print("⚠️  Columna 'severidad' no encontrada.")
            return {}
        return self.df["severidad"].value_counts().to_dict()

    def defectos_diarios(self):
        if "fecha" not in self.df.columns:
            print("⚠️  Columna 'fecha' no encontrada.")
            return {}
        return self.df.groupby(self.df["fecha"].dt.date)["id_defecto"].count().to_dict()

    def defectos_abiertos_cerrados(self):
        if "estado" not in self.df.columns:
            print("⚠️  Columna 'estado' no encontrada.")
            return {}
        return self.df["estado"].value_counts().to_dict()

    def tiempo_promedio_resolucion(self):
        if "tiempo_resolucion_horas" not in self.df.columns:
            print("⚠️  Columna 'tiempo_resolucion_horas' no encontrada.")
            return None
        return float(self.df["tiempo_resolucion_horas"].mean())

    def densidad_defectos(self, kloc: float = 10.0):
        # densidad = defectos / KLOC
        if kloc <= 0:
            return None
        return self.total_defectos() / kloc

    def tendencia_defectos(self):
        """
        Muy simple: comparamos defectos de los últimos 2 periodos de tiempo.
        """
        if "fecha" not in self.df.columns:
            return "desconocida"

        diarios = self.df.groupby(self.df["fecha"].dt.date)["id_defecto"].count().sort_index()
        if len(diarios) < 2:
            return "estable"

        ultimos = diarios.tail(2).values
        if ultimos[-1] > ultimos[-2]:
            return "al alza"
        elif ultimos[-1] < ultimos[-2]:
            return "a la baja"
        else:
            return "estable"

    def calcular_cobertura(self, tests_ejecutados: int, tests_totales: int):
        if tests_totales == 0:
            return 0.0
        return round((tests_ejecutados / tests_totales) * 100, 2)

    def criterios_salida(self, cobertura_min=80, max_defectos_abiertos=20):
        """
        Devuelve un dict con criterios simples de salida.
        """
        cobertura = self.calcular_cobertura( tests_ejecutados=50, tests_totales=60 )
        abiertos = 0
        if "estado" in self.df.columns:
            abiertos = int(self.df[self.df["estado"] == "Abierto"].shape[0])

        criterios = {
            "cobertura_suficiente": cobertura >= cobertura_min,
            "defectos_abiertos_controlados": abiertos <= max_defectos_abiertos,
        }
        criterios["decision_go_no_go"] = criterios["cobertura_suficiente"] and criterios["defectos_abiertos_controlados"]
        return criterios


def cargar_dataset():
    if not os.path.exists(DATASET):
        raise FileNotFoundError(f"No se encontró {DATASET} en el directorio actual.")

    df = pd.read_csv(DATASET)
    if "id_defecto" not in df.columns:
        # por si la columna se llama distinto, creamos un id básico
        df["id_defecto"] = range(1, len(df) + 1)
    return df


def generar_graficos(df, dia, carpeta="dashboards"):
    os.makedirs(carpeta, exist_ok=True)

    # gráfico 1: defectos por severidad
    if "severidad" in df.columns:
        plt.figure()
        df["severidad"].value_counts().plot(kind="bar")
        plt.title(f"Defectos por severidad - Día {dia}")
        plt.ylabel("Cantidad")
        plt.tight_layout()
        plt.savefig(os.path.join(carpeta, f"defectos_severidad_dia_{dia}.png"))
        plt.close()

    # gráfico 2: defectos diarios
    if "fecha" in df.columns:
        plt.figure()
        df_group = df.groupby(pd.to_datetime(df["fecha"], errors="coerce").dt.date)["id_defecto"].count()
        df_group.plot(kind="line", marker="o")
        plt.title(f"Tendencia de defectos - Día {dia}")
        plt.ylabel("Cantidad")
        plt.xlabel("Fecha")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(os.path.join(carpeta, f"tendencia_defectos_dia_{dia}.png"))
        plt.close()


def generar_dashboard_html(metricas: MetricasTesting, dia: int, carpeta="dashboards"):
    os.makedirs(carpeta, exist_ok=True)

    total = metricas.total_defectos()
    sev = metricas.defectos_por_severidad()
    abiertos_cerrados = metricas.defectos_abiertos_cerrados()
    tendencia = metricas.tendencia_defectos()
    densidad = metricas.densidad_defectos()
    tprom = metricas.tiempo_promedio_resolucion()
    criterios = metricas.criterios_salida()

    # semáforos
    color_cobertura = "verde" if criterios["cobertura_suficiente"] else "rojo"
    color_defectos = "verde" if criterios["defectos_abiertos_controlados"] else "rojo"
    decision = "GO" if criterios["decision_go_no_go"] else "NO-GO"

    html_path = os.path.join(carpeta, f"dashboard_dia_{dia}.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Dashboard Día {dia}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .semaforo-verde {{ color: green; font-weight: bold; }}
        .semaforo-rojo {{ color: red; font-weight: bold; }}
        .card {{ border: 1px solid #ccc; padding: 10px; margin-bottom: 10px; }}
    </style>
</head>
<body>
    <h1>Dashboard de Métricas - Día {dia}</h1>
    <div class="card">
        <h2>Resumen</h2>
        <p>Total de defectos: {total}</p>
        <p>Densidad de defectos (por 10 KLOC): {densidad:.2f}</p>
        <p>Tiempo promedio de resolución (horas): {tprom if tprom is not None else "N/D"}</p>
        <p>Tendencia de defectos: {tendencia}</p>
    </div>

    <div class="card">
        <h2>Severidad</h2>
        <pre>{sev}</pre>
        <img src="defectos_severidad_dia_{dia}.png" alt="Defectos por severidad Día {dia}" width="400">
    </div>

    <div class="card">
        <h2>Estado de defectos</h2>
        <pre>{abiertos_cerrados}</pre>
        <img src="tendencia_defectos_dia_{dia}.png" alt="Tendencia de defectos Día {dia}" width="400">
    </div>

    <div class="card">
        <h2>Criterios de salida</h2>
        <p>Cobertura suficiente: <span class="semaforo-{color_cobertura}">{criterios["cobertura_suficiente"]}</span></p>
        <p>Defectos abiertos controlados: <span class="semaforo-{color_defectos}">{criterios["defectos_abiertos_controlados"]}</span></p>
        <p>Decisión final: <strong>{decision}</strong></p>
    </div>
</body>
</html>
""")


def mostrar_resumen_consola(metricas: MetricasTesting, dia: int):
    print(f"\n===== DÍA {dia} - RESUMEN MÉTRICAS =====")
    total = metricas.total_defectos()
    sev = metricas.defectos_por_severidad()
    abiertos_cerrados = metricas.defectos_abiertos_cerrados()
    tendencia = metricas.tendencia_defectos()
    densidad = metricas.densidad_defectos()
    tprom = metricas.tiempo_promedio_resolucion()
    criterios = metricas.criterios_salida()

    tabla = [
        ["Total defectos", total],
        ["Densidad (por 10 KLOC)", f"{densidad:.2f}"],
        ["Tiempo promedio resolución (h)", tprom if tprom is not None else "N/D"],
        ["Tendencia", tendencia],
        ["Cobertura suficiente", criterios["cobertura_suficiente"]],
        ["Defectos abiertos controlados", criterios["defectos_abiertos_controlados"]],
        ["Decisión GO/NO-GO", "GO" if criterios["decision_go_no_go"] else "NO-GO"],
    ]
    print(tabulate(tabla, headers=["Indicador", "Valor"], tablefmt="github"))

    if criterios["decision_go_no_go"]:
        print(Fore.GREEN + "DECISIÓN: GO (liberación recomendada).")
    else:
        print(Fore.RED + "DECISIÓN: NO-GO (riesgo alto, revisar).")


def simular_5_dias():
    df = cargar_dataset()

    # Simulación sencilla: cada día tomamos un subset creciente
    # para emular descubrimiento progresivo de defectos.
    total = len(df)
    chunk = max(1, total // 5)

    for dia in range(1, 6):
        subset = df.iloc[: dia * chunk].copy()
        metricas = MetricasTesting(subset)
        generar_graficos(subset, dia)
        generar_dashboard_html(metricas, dia)
        mostrar_resumen_consola(metricas, dia)


if __name__ == "__main__":
    print("Simulando 5 días de ejecución de pruebas...")
    simular_5_dias()
    print("\nDashboards generados en carpeta 'dashboards' como dashboard_dia_[1-5].html")
