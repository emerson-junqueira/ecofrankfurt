// Inicialização dos gráficos do dashboard utilizando Chart.js.
(function () {
  const chartDataElement = document.getElementById('chart-data');
  if (!chartDataElement) return;

  let chartData;
  try {
    chartData = JSON.parse(chartDataElement.textContent);
  } catch (error) {
    console.error('Falha ao carregar dados dos gráficos:', error);
    return;
  }

  const materiaisCanvas = document.getElementById('graficoMateriais');
  const mensalCanvas = document.getElementById('graficoMensal');

  if (materiaisCanvas) {
    new Chart(materiaisCanvas, {
      type: 'bar',
      data: {
        labels: chartData.materiais.labels,
        datasets: [
          {
            label: 'Total (kg)',
            data: chartData.materiais.values,
            backgroundColor: '#2e7d32',
            borderRadius: 8,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
        },
        scales: {
          y: {
            beginAtZero: true,
            title: { display: true, text: 'Peso em kg' },
          },
        },
      },
    });
  }

  if (mensalCanvas) {
    new Chart(mensalCanvas, {
      type: 'line',
      data: {
        labels: chartData.mensal.labels,
        datasets: [
          {
            label: 'Evolução mensal (kg)',
            data: chartData.mensal.values,
            borderColor: '#1b5e20',
            backgroundColor: 'rgba(46, 125, 50, 0.2)',
            fill: true,
            tension: 0.3,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            beginAtZero: true,
            title: { display: true, text: 'Peso em kg' },
          },
        },
      },
    });
  }
})();
