/**
 * chart_module.js — Chart.js integration for the price chart
 */

const ChartModule = (() => {
  let chartInstance = null;

  const GRADIENT_COLORS = {
    line: "#00d4ff",
    fillTop: "rgba(0, 212, 255, 0.25)",
    fillBottom: "rgba(0, 212, 255, 0.0)",
    grid: "rgba(255, 255, 255, 0.04)",
    tick: "#5a6478",
  };

  function createGradient(ctx, chartArea) {
    const gradient = ctx.createLinearGradient(0, chartArea.top, 0, chartArea.bottom);
    gradient.addColorStop(0, GRADIENT_COLORS.fillTop);
    gradient.addColorStop(1, GRADIENT_COLORS.fillBottom);
    return gradient;
  }

  function formatDate(timestamp) {
    const d = new Date(timestamp * 1000);
    return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  }

  function formatDateTime(timestamp) {
    const d = new Date(timestamp * 1000);
    return d.toLocaleDateString("en-US", {
      month: "short", day: "numeric", year: "numeric",
      hour: "2-digit", minute: "2-digit",
    });
  }

  function init(canvasId, data) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const ctx = canvas.getContext("2d");

    if (chartInstance) {
      chartInstance.destroy();
    }

    const labels = (data.dates || []).map(formatDate);
    const prices = data.close || [];

    // Determine if overall trend is up or down
    const isUp = prices.length >= 2 && prices[prices.length - 1] >= prices[0];
    const lineColor = isUp ? "#10b981" : "#ef4444";
    const fillTopColor = isUp ? "rgba(16, 185, 129, 0.25)" : "rgba(239, 68, 68, 0.20)";

    chartInstance = new Chart(ctx, {
      type: "line",
      data: {
        labels: labels,
        datasets: [{
          label: "Price",
          data: prices,
          borderColor: lineColor,
          borderWidth: 2.5,
          pointRadius: 0,
          pointHoverRadius: 5,
          pointHoverBackgroundColor: lineColor,
          pointHoverBorderColor: "#fff",
          pointHoverBorderWidth: 2,
          fill: true,
          backgroundColor: function(context) {
            const chart = context.chart;
            const { ctx: c, chartArea } = chart;
            if (!chartArea) return fillTopColor;
            const gradient = c.createLinearGradient(0, chartArea.top, 0, chartArea.bottom);
            gradient.addColorStop(0, fillTopColor);
            gradient.addColorStop(1, "rgba(0,0,0,0)");
            return gradient;
          },
          tension: 0.4,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: {
          intersect: false,
          mode: "index",
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: "rgba(15, 22, 41, 0.95)",
            titleColor: "#e8ecf4",
            bodyColor: "#8892a6",
            borderColor: "rgba(0, 212, 255, 0.2)",
            borderWidth: 1,
            cornerRadius: 10,
            padding: 12,
            titleFont: { family: "'JetBrains Mono', monospace", size: 13, weight: "bold" },
            bodyFont: { family: "'Inter', sans-serif", size: 12 },
            displayColors: false,
            callbacks: {
              title: function(items) {
                const idx = items[0].dataIndex;
                return formatDateTime(data.dates[idx]);
              },
              label: function(item) {
                return `Price: $${item.parsed.y.toFixed(2)}`;
              },
            },
          },
        },
        scales: {
          x: {
            grid: { color: GRADIENT_COLORS.grid, drawBorder: false },
            ticks: {
              color: GRADIENT_COLORS.tick,
              font: { family: "'JetBrains Mono', monospace", size: 10 },
              maxTicksLimit: 10,
            },
          },
          y: {
            grid: { color: GRADIENT_COLORS.grid, drawBorder: false },
            ticks: {
              color: GRADIENT_COLORS.tick,
              font: { family: "'JetBrains Mono', monospace", size: 10 },
              callback: (v) => "$" + v.toLocaleString(),
            },
          },
        },
        animation: {
          duration: 1000,
          easing: "easeInOutQuart",
        },
      },
    });
  }

  function destroy() {
    if (chartInstance) {
      chartInstance.destroy();
      chartInstance = null;
    }
  }

  return { init, destroy };
})();
