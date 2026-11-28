function updateClock() {
    const now = new Date();
    now.toLocaleDateString("pt-BR", { timeZone: "America/Fortaleza"})
    const hour = String(now.getHours()).padStart(2, "0");
    const minutes = String(now.getMinutes()).padStart(2, "0");
    document.getElementById("clock").textContent = `${hour}:${minutes}`;

    // Weekdays
    const weekday = { weekday: "long" };
    const currentWeekday = now.toLocaleDateString("pt-BR", weekday).toUpperCase();
    document.getElementById("weekday").textContent = currentWeekday;
    
    // Days
    const day = { day: "numeric" };
    const currentDay = now.toLocaleDateString("pt-BR", day);
    document.getElementById("day").textContent = currentDay;

    // Monts
    const month = { month: "long" };
    const currentMonth = now.toLocaleDateString("pt-BR", month).slice(0, 3).toUpperCase();
    document.getElementById("month").textContent = currentMonth;
}

updateClock();
setInterval(updateClock, 1000);
