function updateClock() {
    const now = new Date();
    now.toLocaleDateString("pt-BR", { timeZone: "America/Fortaleza"});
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

    // Months
    const month = { month: "long" };
    const currentMonth = now.toLocaleDateString("pt-BR", month).slice(0, 3).toUpperCase();
    document.getElementById("month").textContent = currentMonth;
}

const API_URL = '/open-url';
const SHORTCUTS_API_URL = '/shortcuts';
const buttons = document.querySelectorAll('.favorites-websites button');

const requestJson = async (url, options = {}) => {
  const response = await fetch(url, options);
  const result = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(result?.detail || `Server error (${response.status})`);
  }
  return result;
};

const sendUrlToServer = async (targetUrl) => {
  try {
    await requestJson(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: targetUrl })
    });
  } catch (error) {
    alert(`Failed to open site on remote PC: ${error.message}`);
  }
};

const resetShortcut = (button) => {
  const innerDiv = button.querySelector('div');
  innerDiv.innerHTML = '<strong>+</strong>';
  delete button.dataset.url;
};

const normalizeUrl = (rawUrl) => {
  let formattedUrl = rawUrl.trim();
  if (!formattedUrl.startsWith('http://') && !formattedUrl.startsWith('https://')) {
    formattedUrl = 'https://' + formattedUrl;
  }

  try {
    new URL(formattedUrl);
    return formattedUrl;
  } catch (error) {
    alert('Invalid URL.');
    return null;
  }
};

const setShortcut = (button, rawUrl) => {
  const formattedUrl = normalizeUrl(rawUrl);
  if (!formattedUrl) return;

  const parsedUrl = new URL(formattedUrl);
  const domain = parsedUrl.hostname.replace(/^www\./, '');
  const innerDiv = button.querySelector('div');

  const img = document.createElement('img');
  img.alt = domain;

  let step = 0;
  const sources = [
    'https://duckduckgo.com' + domain + '.ico',
    'https://google.com' + domain + '&sz=64',
    parsedUrl.origin + '/favicon.ico'
  ];

  img.onerror = () => {
    step++;
    if (step < sources.length) {
      img.src = sources[step];
    } else {
      img.onerror = null;
      innerDiv.innerHTML = '<strong>' + domain.charAt(0).toUpperCase() + '</strong>';
    }
  };

  img.src = sources[0];

  innerDiv.innerHTML = '';
  innerDiv.appendChild(img);
  button.dataset.url = formattedUrl;
};

const saveShortcut = async (button, rawUrl) => {
  const formattedUrl = normalizeUrl(rawUrl);
  if (!formattedUrl) return;

  try {
    await requestJson(`${SHORTCUTS_API_URL}/${button.dataset.slot}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: formattedUrl })
    });
    setShortcut(button, formattedUrl);
  } catch (error) {
    alert(`Failed to save shortcut: ${error.message}`);
  }
};

const removeShortcut = async (button) => {
  try {
    await requestJson(`${SHORTCUTS_API_URL}/${button.dataset.slot}`, {
      method: 'DELETE'
    });
    resetShortcut(button);
  } catch (error) {
    alert(`Failed to remove shortcut: ${error.message}`);
  }
};

const loadShortcuts = async () => {
  try {
    const result = await requestJson(SHORTCUTS_API_URL);
    result.shortcuts.forEach(({ slot, url }) => {
      const button = document.querySelector(`[data-slot="${slot}"]`);
      if (button) setShortcut(button, url);
    });
  } catch (error) {
    alert(`Failed to load saved shortcuts: ${error.message}`);
  }
};

const handleEditOrRemove = async (button) => {
  const currentUrl = button.dataset.url;
  const userInput = prompt('Edit URL or leave empty to remove:', currentUrl);

  if (userInput === null) return;

  if (userInput.trim() === '') {
    await removeShortcut(button);
  } else {
    await saveShortcut(button, userInput);
  }
};

buttons.forEach((button) => {
  let pressTimer = null;
  let isLongPress = false;

  button.addEventListener('contextmenu', (event) => {
    event.preventDefault();
  });

  button.addEventListener('pointerdown', (event) => {
    if (event.button !== 0 && event.pointerType === 'mouse') return;

    isLongPress = false;
    pressTimer = setTimeout(() => {
      isLongPress = true;
      if (button.dataset.url) {
        if (navigator.vibrate) navigator.vibrate(40);
        handleEditOrRemove(button);
      }
    }, 600);
  });

  const cancelPress = () => {
    clearTimeout(pressTimer);
  };

  button.addEventListener('pointerup', cancelPress);
  button.addEventListener('pointerleave', cancelPress);
  button.addEventListener('pointercancel', cancelPress);

  button.addEventListener('click', async () => {
    if (isLongPress) {
      isLongPress = false;
      return;
    }

    const savedUrl = button.dataset.url;
    if (savedUrl) {
      if (navigator.vibrate) navigator.vibrate(25);
      sendUrlToServer(savedUrl);
      return;
    }

    const userInput = prompt('Enter the website URL:');
    if (userInput && userInput.trim() !== '') {
      await saveShortcut(button, userInput);
    }
  });
});

loadShortcuts();
updateClock();
setInterval(updateClock, 1000);
