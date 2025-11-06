# 🏨 Sistema de Reservas de Hotel Online – FESC

Este proyecto implementa una aplicación **Flask (Python)** para gestionar reservas de hotel,
acompañada de un **plan de pruebas completo bajo el estándar IEEE 829**
y un sistema automatizado de métricas y análisis de riesgos.

---

## 🚀 Funcionalidades principales

- 🔐 Registro y login de usuarios  
- 🔍 Búsqueda de habitaciones por fecha y tipo  
- 🛏️ Sistema de reservas con validación de disponibilidad  
- 💳 Simulación de pago (sin integración real)  
- 📊 Dashboard básico de métricas internas  

---

## 🧪 Testing y Métricas

- Framework de pruebas: **pytest**
- Cobertura esperada: **> 80 %**
- Dashboard de métricas: `sistema_metricas.py`  
  genera `dashboard_dia_[1-5].html`
- Análisis de riesgo RPN: `Matriz_Riesgo_RPN.xlsx` + `Grafico_RPN.png`

---

## 📁 Estructura

```text
app.py                    # Aplicación principal Flask
sistema_metricas.py        # Sistema de métricas y dashboards
generar_matriz_rpn.py      # Matriz de riesgos RPN
tests/                     # Pruebas automatizadas
Matriz_Riesgo_RPN.xlsx     # Análisis de riesgo
dashboard_dia_1.html ...   # Dashboards diarios
Plan_Pruebas_Hotel.pdf     # Plan IEEE 829
Presentacion_Release.pptx  # Presentación ejecutiva
