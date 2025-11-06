import pandas as pd
import matplotlib.pyplot as plt

# ===============================
# 📘 DATOS BASE DE FUNCIONALIDADES
# ===============================
datos = [
    ["Registro de usuarios", 6, 3, 4, "Media"],
    ["Inicio de sesión (login)", 9, 4, 3, "Alta"],
    ["Validación de fechas de reserva", 7, 5, 3, "Alta"],
    ["Búsqueda de habitaciones disponibles", 6, 3, 3, "Media"],
    ["Validación de disponibilidad (evitar solapamiento)", 9, 4, 3, "Alta"],
    ["Creación de reservas", 8, 4, 2, "Alta"],
    ["Simulación de pago", 7, 2, 3, "Media"],
    ["Consulta de ‘Mis reservas’", 5, 2, 3, "Media"],
    ["Cierre de sesión (logout) y manejo de sesión", 6, 3, 2, "Media"],
    ["Dashboard de métricas (visualización)", 4, 3, 3, "Baja"],
]

# Crear DataFrame
df = pd.DataFrame(datos, columns=[
    "Funcionalidad", "Severidad (S)", "Ocurrencia (O)", "Detección (D)", "Nivel inicial"
])

# Calcular RPN
df["RPN"] = df["Severidad (S)"] * df["Ocurrencia (O)"] * df["Detección (D)"]

# Clasificar niveles según RPN
def clasificar_riesgo(rpn):
    if rpn >= 200:
        return "Alta"
    elif rpn >= 100:
        return "Media"
    else:
        return "Baja"

df["Nivel de riesgo"] = df["RPN"].apply(clasificar_riesgo)

# Guardar en Excel
nombre_archivo = "Matriz_Riesgo_RPN.xlsx"
df.to_excel(nombre_archivo, index=False)
print(f"✅ Archivo Excel generado: {nombre_archivo}")

# ===============================
# 📊 GRAFICO DE RPN POR FUNCIÓN
# ===============================

# Colores según nivel
colores = df["Nivel de riesgo"].map({
    "Alta": "red",
    "Media": "gold",
    "Baja": "limegreen"
})

plt.figure(figsize=(10, 6))
barras = plt.barh(df["Funcionalidad"], df["RPN"], color=colores)
plt.xlabel("RPN (Severidad × Ocurrencia × Detección)")
plt.title("Matriz de Riesgo RPN - Sistema de Reservas de Hotel")

# Etiquetas sobre las barras
for i, (rpn, nivel) in enumerate(zip(df["RPN"], df["Nivel de riesgo"])):
    plt.text(rpn + 2, i, f"{rpn} ({nivel})", va='center')

plt.gca().invert_yaxis()  # funcionalidad arriba
plt.tight_layout()
plt.savefig("Grafico_RPN.png", dpi=300)
plt.show()

print("✅ Gráfico generado: Grafico_RPN.png")
