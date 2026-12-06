const chartData = document.querySelector("#chart-data");

if (chartData && typeof Chart === "undefined") {
  document.querySelector("#charts").hidden = true;
  document.querySelector("#chart-error").hidden = false;
}

if (chartData && typeof Chart !== "undefined") {
  const { categories, daily } = JSON.parse(chartData.textContent);
  const currency = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });
  const toRupees = (amounts) => amounts.map((amount) => amount / 100);
  const tooltip = {
    callbacks: {
      label: (item) => `${item.label}: ${currency.format(item.raw)}`,
    },
  };

  new Chart(document.querySelector("#category-chart"), {
    type: "doughnut",
    data: {
      labels: Object.keys(categories),
      datasets: [{
        data: toRupees(Object.values(categories)),
        backgroundColor: ["#28624e", "#42a184", "#d89246", "#8b70cc", "#4689bb", "#cc657b", "#a4a244"],
      }],
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" }, tooltip },
    },
  });

  const dates = Object.keys(daily).sort();
  new Chart(document.querySelector("#daily-chart"), {
    type: "bar",
    data: {
      labels: dates.map((date) => date.slice(-2)),
      datasets: [{
        label: "Spending",
        data: toRupees(dates.map((date) => daily[date])),
        backgroundColor: "#42a184",
        borderRadius: 4,
      }],
    },
    options: {
      maintainAspectRatio: false,
      scales: {
        x: { title: { display: true, text: "Day of month" } },
        y: { beginAtZero: true, ticks: { callback: (value) => currency.format(value) } },
      },
      plugins: { legend: { display: false }, tooltip },
    },
  });
}

document.querySelectorAll(".delete").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (!window.confirm("Delete this expense?")) event.preventDefault();
  });
});
