// static/js/reports.js

document.addEventListener("DOMContentLoaded", function () {
  /**
   * Función auxiliar para leer los datos de un atributo data-* y convertirlos
   * de un string de Python a un array de JavaScript válido.
   * Reemplaza las comillas simples por dobles.
   */
  function parseChartData(canvasElement, dataAttributeName) {
    const dataString = canvasElement.dataset[dataAttributeName];
    if (!dataString || dataString.length <= 2) {
      // Si no hay datos o es solo '[]'
      return [];
    }
    // Reemplaza las comillas simples por comillas dobles para que sea un JSON válido
    const validJsonString = dataString.replace(/'/g, '"');
    return JSON.parse(validJsonString);
  }

  // --- GRÁFICO DE TENDENCIA DE ASISTENCIAS ---
  const attendanceChartCanvas = document.getElementById("attendanceTrendChart");
  if (attendanceChartCanvas) {
    try {
      const labels = parseChartData(attendanceChartCanvas, "labels");
      const data = parseChartData(attendanceChartCanvas, "data");

      new Chart(attendanceChartCanvas, {
        type: "line",
        data: {
          labels: labels,
          datasets: [
            {
              label: "N° Asistencias",
              data: data,
              borderColor: "rgba(54, 162, 235, 1)",
              backgroundColor: "rgba(54, 162, 235, 0.2)",
              borderWidth: 2,
              fill: true,
              tension: 0.1,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } },
        },
      });
    } catch (e) {
      console.error("Error al dibujar el gráfico de asistencias:", e);
    }
  }

  // --- GRÁFICO DE INGRESOS MENSUALES ---
  const monthlyEarningsChartCanvas = document.getElementById(
    "monthlyEarningsChart"
  );
  if (monthlyEarningsChartCanvas) {
    try {
      const labels = parseChartData(monthlyEarningsChartCanvas, "labels");
      const data = parseChartData(monthlyEarningsChartCanvas, "data");

      new Chart(monthlyEarningsChartCanvas, {
        type: "bar",
        data: {
          labels: labels,
          datasets: [
            {
              label: "Ingresos ($)",
              data: data,
              backgroundColor: "rgba(54, 162, 235, 0.6)",
            },
          ],
        },
        options: { responsive: true, maintainAspectRatio: false },
      });
    } catch (e) {
      console.error(
        "Error al procesar datos para el gráfico de ingresos mensuales:",
        e
      );
    }
  }

  // --- GRÁFICO DE TENDENCIA FINANCIERA ---
  const financialTrendChartCanvas = document.getElementById(
    "financialTrendChart"
  );
  if (financialTrendChartCanvas) {
    try {
      const labels = parseChartData(financialTrendChartCanvas, "labels");
      const earningsData = parseChartData(
        financialTrendChartCanvas,
        "earnings"
      );
      const expensesData = parseChartData(
        financialTrendChartCanvas,
        "expenses"
      );

      new Chart(financialTrendChartCanvas, {
        type: "line",
        data: {
          labels: labels,
          datasets: [
            {
              label: "Ingresos ($)",
              data: earningsData,
              borderColor: "rgba(75, 192, 192, 1)",
              tension: 0.1,
              yAxisID: "y",
            },
            {
              label: "Gastos ($)",
              data: expensesData,
              borderColor: "rgba(255, 99, 132, 1)",
              tension: 0.1,
              yAxisID: "y1",
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: { type: "linear", display: true, position: "left" },
            y1: {
              type: "linear",
              display: true,
              position: "right",
              grid: { drawOnChartArea: false },
            },
          },
        },
      });
    } catch (e) {
      console.error(
        "Error al procesar datos para el gráfico de tendencia financiera:",
        e
      );
    }
  }
});
