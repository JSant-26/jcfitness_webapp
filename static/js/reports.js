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

  // --- GRÁFICO DE DISTRIBUCIÓN DE GASTOS ---
  const expenseChartCanvas = document.getElementById(
    "expenseDistributionChart"
  );
  if (expenseChartCanvas) {
    try {
      const labels = parseChartData(expenseChartCanvas, "labels");
      const data = parseChartData(expenseChartCanvas, "data");
      new Chart(expenseChartCanvas, {
        type: "doughnut",
        data: {
          labels: labels,
          datasets: [
            {
              label: "Distribución de Gastos",
              data: data,
              backgroundColor: [
                "rgba(255, 99, 132, 0.7)",
                "rgba(54, 162, 235, 0.7)",
                "rgba(255, 206, 86, 0.7)",
                "rgba(75, 192, 192, 0.7)",
                "rgba(153, 102, 255, 0.7)",
                "rgba(255, 159, 64, 0.7)",
              ],
              hoverOffset: 4,
            },
          ],
        },
        options: { responsive: true, maintainAspectRatio: false },
      });
    } catch (e) {
      console.error(
        "Error al dibujar el gráfico de distribución de gastos:",
        e
      );
    }
  }

  // --- ¡NUEVO GRÁFICO DE DISTRIBUCIÓN DE MEMBRESÍAS! ---
  const membershipChartCanvas = document.getElementById(
    "membershipDistributionChart"
  );
  if (membershipChartCanvas) {
    try {
      const labels = parseChartData(membershipChartCanvas, "labels");
      const data = parseChartData(membershipChartCanvas, "data");
      new Chart(membershipChartCanvas, {
        type: "doughnut",
        data: {
          labels: labels,
          datasets: [
            {
              label: "Distribución de Membresías",
              data: data,
              backgroundColor: [
                "rgba(75, 192, 192, 0.7)",
                "rgba(255, 159, 64, 0.7)",
                "rgba(153, 102, 255, 0.7)",
                "rgba(255, 99, 132, 0.7)",
                "rgba(54, 162, 235, 0.7)",
                "rgba(255, 206, 86, 0.7)",
              ],
              hoverOffset: 4,
            },
          ],
        },
        options: { responsive: true, maintainAspectRatio: false },
      });
    } catch (e) {
      console.error(
        "Error al dibujar el gráfico de distribución de membresías:",
        e
      );
    }
  }
});
