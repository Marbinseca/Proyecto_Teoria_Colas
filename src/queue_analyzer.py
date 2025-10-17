import gradio as gr
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import math
import time

class QueueCalculator:
    def __init__(self):
        self.models = {
            "M/M/1": "Sistema con un servidor, llegadas Poisson y servicio exponencial",
            "M/M/c": "Sistema con múltiples servidores, llegadas Poisson y servicio exponencial",
            "M/M/1/K": "Sistema con capacidad finita y un servidor",
            "M/G/1": "Sistema con servicio de distribución general",
            "M/D/1": "Sistema con servicio determinístico"
        }
    
    def calculate_mm1(self, lambda_, mu):
        """Calculos de Cola - M/M/1"""
        if lambda_ >= mu:
            return {"error": "Sistema inestable: λ debe ser menor que μ"}
        
        rho = lambda_ / mu
        
        results = {
            'rho': rho,
            'P0': 1 - rho,
            'L': rho / (1 - rho),
            'Lq': rho**2 / (1 - rho),
            'W': 1 / (mu - lambda_),
            'Wq': rho / (mu - lambda_),
            'Pn': lambda n: (1 - rho) * (rho ** n)
        }
        return results
    
    def calculate_mmc(self, lambda_, mu, c):
        """Calculos de Cola - M/M/c"""
        rho = lambda_ / (c * mu)
        if rho >= 1:
            return {"error": "Sistema inestable: ρ debe ser menor que 1"}
        
        # Calculate P0
        sum_terms = sum([(c * rho) ** k / math.factorial(k) for k in range(c)])
        p0_denom = sum_terms + ((c * rho) ** c) / (math.factorial(c) * (1 - rho))
        P0 = 1 / p0_denom
        
        # Calculate Lq
        Lq = (P0 * (lambda_ / mu) ** c * rho) / (math.factorial(c) * (1 - rho) ** 2)
        
        results = {
            'rho': rho,
            'P0': P0,
            'L': Lq + (lambda_ / mu),
            'Lq': Lq,
            'W': (Lq + (lambda_ / mu)) / lambda_,
            'Wq': Lq / lambda_,
            'c': c
        }
        return results
    
    def calculate_mm1k(self, lambda_, mu, K):
        """Calculos de Cola - M/M/1/K"""
        rho = lambda_ / mu
        
        if rho == 1:
            P0 = 1 / (K + 1)
            L = K / 2
        else:
            P0 = (1 - rho) / (1 - rho ** (K + 1))
            L = rho * (1 - (K + 1) * rho ** K + K * rho ** (K + 1)) / ((1 - rho) * (1 - rho ** (K + 1)))
        
        lambda_eff = lambda_ * (1 - (rho ** K * (1 - rho)) / (1 - rho ** (K + 1)) if rho != 1 else lambda_ * (1 - 1/(K+1)))
        
        results = {
            'rho': rho,
            'P0': P0,
            'L': L,
            'Lq': max(0, L - (1 - P0)),
            'W': L / lambda_eff,
            'Wq': max(0, L - (1 - P0)) / lambda_eff,
            'PK': (rho ** K * (1 - rho)) / (1 - rho ** (K + 1)) if rho != 1 else 1/(K+1)
        }
        return results
    
    def calculate_mg1(self, lambda_, avg_service_time, service_variance):
        """Calculos de Cola - M/G/1  (formula de Pollaczek-Khinchine)"""
        mu = 1 / avg_service_time
        rho = lambda_ / mu
        
        if rho >= 1:
            return {"error": "Sistema inestable: ρ debe ser menor que 1"}
        
        # Formula Pollaczek-Khinchine
        Lq = (lambda_ ** 2 * service_variance + rho ** 2) / (2 * (1 - rho))
        
        results = {
            'rho': rho,
            'L': Lq + rho,
            'Lq': Lq,
            'W': (Lq + rho) / lambda_,
            'Wq': Lq / lambda_,
            'service_squared_coeff_var': service_variance / (avg_service_time ** 2)
        }
        return results
    
    def calculate_md1(self, lambda_, mu):
        """Calculos de Cola - M/D/1"""
        rho = lambda_ / mu
        
        if rho >= 1:
            return {"error": "Sistema inestable: ρ debe ser menor que 1"}
        
        # Para M/D/1, varianza = 0
        Lq = (rho ** 2) / (2 * (1 - rho))
        
        results = {
            'rho': rho,
            'L': Lq + rho,
            'Lq': Lq,
            'W': (Lq + rho) / lambda_,
            'Wq': Lq / lambda_
        }
        return results

def create_modern_dashboard(results, model_name):
    """Crear dashboard modernizado con Plotly"""
    if 'error' in results:
        fig = go.Figure()
        fig.add_annotation(
            text="🚨 " + results['error'],
            x=0.5, y=0.5, 
            showarrow=False, 
            font=dict(size=18, color="#dc2626"),
            bgcolor="#fef2f2",
            bordercolor="#dc2626"
        )
        fig.update_layout(
            title=dict(text="Error en el Análisis", font=dict(size=20, color="#dc2626")),
            xaxis=dict(showticklabels=False, showgrid=False),
            yaxis=dict(showticklabels=False, showgrid=False),
            plot_bgcolor='white',
            paper_bgcolor='white',
            height=400
        )
        return fig
    
    # Color de esquema moderno
    colors = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6']
    
    # Crear dashboard con subplots
    fig = make_subplots(
        rows=2, cols=2,
        specs=[
            [{"type": "indicator"}, {"type": "indicator"}],
            [{"type": "bar"}, {"type": "bar"}]
        ],
        subplot_titles=(
            'Utilización del Sistema', 'Clientes en el Sistema', 
            'Tiempos de Espera', 'Distribución de Clientes'
        )
    )
    
    # 1. Gauge de utilización
    utilization = results['rho'] * 100
    fig.add_trace(go.Indicator(
        mode="gauge+number+delta",
        value=utilization,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Utilización (%)", 'font': {'size': 14}},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1},
            'bar': {'color': colors[0]},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 70], 'color': '#dbeafe'},
                {'range': [70, 85], 'color': '#fef3c7'},
                {'range': [85, 100], 'color': '#fecaca'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ), row=1, col=1)
    
    # 2. Clientes en el sistema
    fig.add_trace(go.Indicator(
        mode="number+delta",
        value=results['L'],
        title={'text': "Clientes (L)", 'font': {'size': 14}},
        number={'font': {'size': 24, 'color': colors[1]}, 'suffix': ""},
        delta={'reference': 0, 'position': "bottom"}
    ), row=1, col=2)
    
    # 3. Tiempos de espera
    wait_times = [results['W'], results['Wq']]
    fig.add_trace(go.Bar(
        x=['En Sistema (W)', 'En Cola (Wq)'],
        y=wait_times,
        marker_color=[colors[2], colors[3]],
        text=[f'{val:.3f}' for val in wait_times],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Valor: %{y:.3f}<extra></extra>'
    ), row=2, col=1)
    
    # 4. Distribución de clientes
    customer_counts = [results['L'], results['Lq']]
    fig.add_trace(go.Bar(
        x=['En Sistema (L)', 'En Cola (Lq)'],
        y=customer_counts,
        marker_color=[colors[0], colors[1]],
        text=[f'{val:.3f}' for val in customer_counts],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Valor: %{y:.3f}<extra></extra>'
    ), row=2, col=2)
    
    # Actualizar layout
    fig.update_layout(
        height=600,
        title=dict(
            text=f"📊 Dashboard - {model_name}",
            font=dict(size=24, color='#1f2937'),
            x=0.5,
            xanchor='center'
        ),
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='#f8fafc',
        font=dict(family="Arial, sans-serif", size=12, color='#374151')
    )
    
    return fig

def generate_interpretation(results, model_name, calc_time):
    """Generar interpretación de resultos"""
    if 'error' in results:
        return f"""
        <div style="background: #fef2f2; color: #dc2626; padding: 1rem; border-radius: 8px; border-left: 4px solid #dc2626;">
            <h4 style="margin: 0 0 0.5rem 0;">❌ Error en el Análisis</h4>
            <p style="margin: 0;">{results['error']}</p>
        </div>
        """
    
    utilization = results['rho'] * 100
    
    # Determinar estado del sistema
    if utilization < 60:
        status = "🟢 ÓPTIMO"
        status_color = "#10b981"
        recommendation = "El sistema tiene capacidad suficiente para manejar la carga actual."
    elif utilization < 80:
        status = "🟡 MODERADO"
        status_color = "#f59e0b"
        recommendation = "El sistema está bien dimensionado. Monitoree el crecimiento de la demanda."
    elif utilization < 90:
        status = "🟠 ALTO"
        status_color = "#f97316"
        recommendation = "Considere aumentar la capacidad del sistema para evitar congestión."
    else:
        status = "🔴 CRÍTICO"
        status_color = "#dc2626"
        recommendation = "Se requiere acción inmediata para expandir la capacidad del sistema."
    
    return f"""
    <div style="background: white; padding: 1.5rem; border-radius: 12px; border: 1px solid #e2e8f0; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1.5rem;">
            <div style="background: #f0f9ff; padding: 1rem; border-radius: 8px; border-left: 4px solid #3b82f6;">
                <h4 style="margin: 0 0 0.5rem 0; color: #1e40af;">Estado del Sistema</h4>
                <p style="margin: 0; font-size: 1.2rem; color: {status_color}; font-weight: bold;">{status}</p>
                <p style="margin: 0.25rem 0 0 0; color: #64748b; font-size: 0.9rem;">Utilización: {utilization:.1f}%</p>
            </div>
            <div style="background: #f0fdf4; padding: 1rem; border-radius: 8px; border-left: 4px solid #10b981;">
                <h4 style="margin: 0 0 0.5rem 0; color: #047857;">Rendimiento</h4>
                <p style="margin: 0; font-size: 1.1rem; color: #059669; font-weight: bold;">{results['L']:.1f} clientes promedio</p>
                <p style="margin: 0.25rem 0 0 0; color: #64748b; font-size: 0.9rem;">Tiempo cálculo: {calc_time:.3f}s</p>
            </div>
        </div>
        
        <div style="background: #f8fafc; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <h4 style="margin: 0 0 0.5rem 0; color: #374151;">📈 Métricas Clave</h4>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem;">
                <div>
                    <strong>Clientes en sistema (L):</strong> {results['L']:.3f}
                </div>
                <div>
                    <strong>Clientes en cola (Lq):</strong> {results['Lq']:.3f}
                </div>
                <div>
                    <strong>Tiempo en sistema (W):</strong> {results['W']:.3f}
                </div>
                <div>
                    <strong>Tiempo en cola (Wq):</strong> {results['Wq']:.3f}
                </div>
                <div>
                    <strong>Prob. sistema vacío (P₀):</strong> {results['P0']:.3f}
                </div>
                <div>
                    <strong>Utilización (ρ):</strong> {results['rho']:.3f}
                </div>
            </div>
        </div>
        
        <div style="background: #fffbeb; padding: 1rem; border-radius: 8px; border-left: 4px solid #f59e0b;">
            <h4 style="margin: 0 0 0.5rem 0; color: #92400e;">💡 Recomendación</h4>
            <p style="margin: 0; color: #92400e;">{recommendation}</p>
        </div>
    </div>
    """

def create_queue_analysis_app():
    """Create el main de la applicacion con interfaz moderna"""
    calculator = QueueCalculator()
    
    # Tema personalizado
    custom_theme = gr.themes.Soft(
        primary_hue="blue",
        secondary_hue="slate"
    ).set(
        button_primary_background_fill="linear-gradient(90deg, #3b82f6, #1d4ed8)",
        button_primary_background_fill_hover="linear-gradient(90deg, #2563eb, #1e40af)",
        button_primary_text_color="white",
        block_background_fill="#f8fafc",
        block_border_width="1px",
        block_border_color="#e2e8f0",
    )
    
    with gr.Blocks(theme=custom_theme, title="Analizador Avanzado de Teoría de Colas") as app:
        
        # Header
        gr.HTML("""
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #3b82f6, #1d4ed8); border-radius: 12px; margin-bottom: 2rem;">
            <h1 style="color: white; margin: 0; font-size: 2.5rem; font-weight: 700;">📊 ANALIZADOR DE COLAS</h1>
            <p style="color: #dbeafe; margin: 0.5rem 0 0 0; font-size: 1.1rem;">
                Herramienta profesional para análisis de sistemas de colas
            </p>
        </div>
        """)
        
        with gr.Row(equal_height=False):
            # Panel de control
            with gr.Column(scale=1, min_width=400):
                with gr.Group():
                    gr.Markdown("### ⚙️ Configuración del Modelo")
                    
                    model = gr.Dropdown(
                        choices=list(calculator.models.keys()),
                        value="M/M/1",
                        label="Selecciona el Modelo",
                        info="Elige el tipo de sistema a analizar"
                    )
                    
                    gr.Markdown("---")
                    gr.Markdown("### 📈 Parámetros de Entrada")
                    
                    lambda_input = gr.Number(
                        value=4.0,
                        label="λ - Tasa de Llegadas",
                        info="Clientes por unidad de tiempo",
                        minimum=0.1,
                        step=0.1
                    )
                    
                    mu_input = gr.Number(
                        value=5.0,
                        label="μ - Tasa de Servicio", 
                        info="Clientes atendidos por unidad de tiempo",
                        minimum=0.1,
                        step=0.1
                    )
                    
                    c_input = gr.Number(
                        value=2,
                        label="c - Número de Servidores",
                        info="Cantidad de servidores paralelos",
                        minimum=1,
                        precision=0,
                        visible=False
                    )
                    
                    K_input = gr.Number(
                        value=10,
                        label="K - Capacidad Máxima",
                        info="Número máximo de clientes en el sistema",
                        minimum=1,
                        precision=0,
                        visible=False
                    )
                    
                    service_time_input = gr.Number(
                        value=0.2,
                        label="E[S] - Tiempo Promedio de Servicio",
                        info="Tiempo promedio de servicio por cliente",
                        minimum=0.01,
                        step=0.01,
                        visible=False
                    )
                    
                    variance_input = gr.Number(
                        value=0.01,
                        label="Var[S] - Varianza del Tiempo de Servicio",
                        info="Varianza del tiempo de servicio",
                        minimum=0,
                        step=0.01,
                        visible=False
                    )
                
                calculate_btn = gr.Button(
                    "🚀 Calcular Métricas",
                    size="lg",
                    variant="primary"
                )
            
            # Resultados en el Panel
            with gr.Column(scale=2):
                with gr.Tabs():
                    with gr.TabItem("📊 Dashboard"):
                        plot = gr.Plot(label="Dashboard de Métricas")
                    
                    with gr.TabItem("📋 Resultados"):
                        results_json = gr.JSON(label="Resultados Numéricos")
                    
                    with gr.TabItem("💡 Análisis"):
                        interpretation = gr.HTML(label="Interpretación de Resultados")
        
        def update_inputs(model_name):
            """Actualizar la visibilidad de entrada según el modelo seleccionado"""
            visibility = {
                "M/M/1": [True, True, False, False, False, False],
                "M/M/c": [True, True, True, False, False, False],
                "M/M/1/K": [True, True, False, True, False, False],
                "M/G/1": [True, False, False, False, True, True],
                "M/D/1": [True, True, False, False, False, False]
            }
            return [gr.update(visible=v) for v in visibility[model_name]]
        
        def calculate_metrics(model_name, lambda_val, mu_val, c_val, K_val, service_time, variance):
            """Calcular métricas y generar resultados"""
            start_time = time.time()
            
            try:
                if model_name == "M/M/1":
                    results = calculator.calculate_mm1(lambda_val, mu_val)
                elif model_name == "M/M/c":
                    results = calculator.calculate_mmc(lambda_val, mu_val, c_val)
                elif model_name == "M/M/1/K":
                    results = calculator.calculate_mm1k(lambda_val, mu_val, K_val)
                elif model_name == "M/G/1":
                    results = calculator.calculate_mg1(lambda_val, service_time, variance)
                elif model_name == "M/D/1":
                    results = calculator.calculate_md1(lambda_val, mu_val)
                else:
                    results = {"error": "Modelo no implementado"}
                
                calc_time = time.time() - start_time
                
                # Generar resultados
                fig = create_modern_dashboard(results, model_name)
                interpretation_html = generate_interpretation(results, model_name, calc_time)
                
                return fig, results, interpretation_html
                
            except Exception as e:
                error_msg = {"error": f"Error en el cálculo: {str(e)}"}
                error_fig = create_modern_dashboard(error_msg, model_name)
                error_html = generate_interpretation(error_msg, model_name, 0)
                return error_fig, error_msg, error_html
        
        # Controladores de eventos
        model.change(
            update_inputs,
            inputs=[model],
            outputs=[lambda_input, mu_input, c_input, K_input, service_time_input, variance_input]
        )
        
        calculate_btn.click(
            calculate_metrics,
            inputs=[model, lambda_input, mu_input, c_input, K_input, service_time_input, variance_input],
            outputs=[plot, results_json, interpretation]
        )
        
        # CSS personalizado
        app.css = """
        .gradio-container {
            max-width: 1400px !important;
        }
        """
    
    return app

if __name__ == "__main__":
    print("🚀 Iniciando Analizador Avanzado de Teoría de Colas...")
    print("🌐 La aplicación estará disponible en: http://localhost:7860")
    
    app = create_queue_analysis_app()
    app.launch(
        server_name="localhost",
        server_port=7860,
        share=False
    )